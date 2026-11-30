"""Native-boundary CPU fixtures, not vLLM model/GPU qualification."""
import asyncio
import json
import tempfile
import types
import unittest
from pathlib import Path
from unittest.mock import patch

from h200_research.endpoint import ObservationEndpoint
from h200_research.native_mixins import SchedulerObservationMixin, WorkerObservationMixin


class SchedulerBoundaryTests(unittest.TestCase):
    def test_allocation_refusal_and_free_preserve_native_objects(self):
        with tempfile.TemporaryDirectory() as root, patch.dict("os.environ", {"MOE_RESEARCH_OUTPUT": root}):
            req = types.SimpleNamespace(request_id="native-child-1", status=None)
            allocation = object()
            blocks = {req.request_id: ([3, 7],)}
            calls = []
            class Base:
                def __init__(self):
                    self.parallel_config = types.SimpleNamespace(data_parallel_rank=1)
                    self.scheduler_config = types.SimpleNamespace(async_scheduling=True, max_num_seqs=4, max_num_batched_tokens=512)
                    def allocate(request, count, **kw):
                        calls.append((request, count, kw))
                        return None if count > 10 else allocation
                    def free(request):
                        blocks.pop(request.request_id)
                        return "native-result"
                    self.kv_cache_manager = types.SimpleNamespace(allocate_slots=allocate, free=free,
                        get_block_ids=lambda rid: blocks.get(rid, ([],)),
                        kv_cache_config=types.SimpleNamespace(kv_cache_groups=[types.SimpleNamespace(
                            layer_names=["model.layers.1"], kv_cache_spec=types.SimpleNamespace(
                                block_size=16, shapes=((2, 3),), dtypes=("float32",)),
                            enable_kv_transfer=True, host_resident=False)]))
            class Observed(SchedulerObservationMixin, Base):
                pass
            scheduler = Observed()
            self.assertIs(scheduler.kv_cache_manager.allocate_slots(req, 2, num_external_computed_tokens=32), allocation)
            self.assertIsNone(scheduler.kv_cache_manager.allocate_slots(req, 20))
            self.assertEqual(scheduler.kv_cache_manager.free(req), "native-result")
            self.assertIs(calls[0][0], req)
            receipt = scheduler._research_sink.close()
            events = [json.loads(x) for x in Path(receipt["file"]).read_text().splitlines()]
            self.assertEqual([e["accepted"] for e in events if e["event"] == "allocation_return"], [True, False])
            self.assertEqual(next(e for e in events if e["event"] == "request_release")["after_blocks"], [[]])
            layout = next(e for e in events if e["event"] == "native_cache_group_layout")["cache_groups"][0]
            self.assertEqual(layout["cache_group_index"], 0)
            self.assertEqual(layout["state_shapes"], [[2, 3]])
            inputs = next(e for e in events if e["event"] == "allocation_return")["allocation_inputs"]
            self.assertEqual(inputs["num_external_computed_tokens"], 32)
            self.assertIsNone(inputs["num_lookahead_tokens"])

    def test_actual_input_batch_order_overrides_grant_dict_order(self):
        seen = []
        sentinel = object()
        class Counts:
            def tolist(self):
                return [2, 3]
        runner = types.SimpleNamespace(input_batch=types.SimpleNamespace(req_ids=["second", "first"]))
        runner._prepare_inputs = lambda *a, **kw: sentinel
        worker = WorkerObservationMixin()
        worker.model_runner = runner
        worker._research_current_signature = "schedule-1"
        worker._research_sink = types.SimpleNamespace(emit=lambda event, **fields: seen.append((event, fields)))
        worker._install_batch_hook()
        self.assertIs(runner._prepare_inputs(object(), Counts()), sentinel)
        self.assertEqual(seen[0][1]["token_row_ranges"], [
            {"request_id": "second", "start_row": 0, "end_row": 2},
            {"request_id": "first", "start_row": 2, "end_row": 5}])
        self.assertIn("no claim", seen[0][1]["semantics"])


try:
    from fastapi import FastAPI
    from fastapi.testclient import TestClient
except ImportError:
    FastAPI = None


@unittest.skipIf(FastAPI is None, "isolated render/test environment supplies FastAPI/httpx")
class EndpointTests(unittest.TestCase):
    def setUp(self):
        self.plugin = ObservationEndpoint()
        self.calls = []
        async def rpc(method, **kwargs):
            self.calls.append((method, kwargs))
            return [{"closed": False, "dropped": 0}]
        self.engine = types.SimpleNamespace(collective_rpc=rpc)
        with patch.dict("os.environ", {"MOE_RESEARCH_CONTROL_TOKEN": "non-secret-test-credential"}):
            asyncio.run(self.plugin.init_state(self.engine, None, None))
        self.app = FastAPI()
        self.plugin.attach_router(self.app)
        self.client = TestClient(self.app)
        self.headers = {"Authorization": "Bearer non-secret-test-credential"}

    def test_unauthorized_and_arbitrary_rpc_body_are_denied(self):
        path = "/research/observations/flush"
        self.assertEqual(self.client.post(path).status_code, 403)
        self.assertEqual(self.client.post(path, headers=self.headers, json={"method": "execute"}).status_code, 400)
        self.assertEqual(self.calls, [])

    def test_only_fixed_nonclosing_snapshot_rpc_is_called(self):
        response = self.client.post("/research/observations/flush", headers=self.headers, json={})
        self.assertEqual(response.status_code, 200)
        self.assertEqual(self.calls, [("research_flush", {"timeout": 30})])
        self.assertFalse(response.json()["workers"][0]["closed"])

    def test_disconnected_engine_returns_bounded_unavailability(self):
        async def failed(*a, **kw):
            raise RuntimeError("do-not-expose-internals")
        self.plugin.engine_client = types.SimpleNamespace(collective_rpc=failed)
        response = self.client.post("/research/observations/flush", headers=self.headers)
        self.assertEqual(response.status_code, 503)
        self.assertNotIn("do-not-expose", response.text)

    def test_missing_credential_fails_initialization(self):
        with patch.dict("os.environ", {}, clear=True), self.assertRaisesRegex(ValueError, "credential"):
            asyncio.run(ObservationEndpoint().init_state(self.engine, None, None))


if __name__ == "__main__":
    unittest.main()
