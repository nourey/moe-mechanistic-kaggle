"""CPU negative controls for native lifecycle observation boundaries.

No test imports torch or vLLM; the few runtime APIs are replaced with narrow
fakes so these tests only establish host-side wrapper semantics.
"""
from __future__ import annotations

import sys
import types
import unittest
from types import SimpleNamespace
from unittest.mock import patch

from h200_research.native_lifecycle import (
    NativeLifecycle,
    install_scheduler_transfers,
    wrap_callbacks,
)


class _Sink:
    def __init__(self):
        self.instance = "observer-instance"
        self.events = []

    def emit(self, event, **fields):
        self.events.append({"event": event, **fields})


class _Worker:
    def __init__(self):
        self._research_sink = _Sink()
        self.parallel_config = SimpleNamespace(data_parallel_rank=3)
        self._research_ep_rank = 2


class _QueryOnlyEvent:
    def __init__(self, ready=False):
        self.ready = ready
        self.queries = self.synchronizes = 0

    def query(self):
        self.queries += 1
        return self.ready

    def synchronize(self):
        self.synchronizes += 1
        raise AssertionError("observer must not impose a native barrier")


class _DeferredMap:
    def __init__(self, event):
        self.event = event
        self.cpu_calls = self.tolist_calls = 0

    def cpu(self):
        self.cpu_calls += 1
        if not self.event.ready:
            raise AssertionError("map copied to CPU before event completion")
        return self

    def tolist(self):
        self.tolist_calls += 1
        return [4, 1, 0]


class CallbackTransparencyTests(unittest.TestCase):
    def test_tuple_callbacks_keep_original_owner_and_late_executing_ubatch(self):
        emissions, calls = [], []
        owner = {"submission_id": "submit-1", "ubatch": 0, "operation": 9}
        active_ubatch = {"value": 0}

        def dependency(value, *, scale=1):
            calls.append((value, scale))
            return {"exact": value * scale}

        wrapped = wrap_callbacks((dependency, "non-callable"), owner, lambda event, **fields: emissions.append({"event": event, **fields}),
                                 lambda: active_ubatch["value"])
        self.assertIsInstance(wrapped, tuple)
        self.assertIs(wrapped[0].__wrapped__, dependency)
        self.assertEqual(wrapped[1], "non-callable")
        self.assertEqual(calls, [])
        self.assertEqual(emissions, [])

        active_ubatch["value"] = 1
        self.assertEqual(wrapped[0](3, scale=4), {"exact": 12})
        self.assertEqual(calls, [(3, 4)])
        self.assertEqual(len(emissions), 2)
        self.assertEqual([row["owner"] for row in emissions], [owner, owner])
        self.assertEqual([row["executing_ubatch"] for row in emissions], [1, 1])
        self.assertEqual([row["boundary"] for row in emissions], [
            "HOST_CALLBACK_ENTER_NOT_GPU_DONE", "HOST_CALLBACK_RETURN_NOT_GPU_DONE",
        ])

    def test_single_callback_preserves_exact_return_without_early_invocation(self):
        emissions, calls = [], []
        marker = object()

        def dependency(*args, **kwargs):
            calls.append((args, kwargs))
            return marker

        wrapped = wrap_callbacks(dependency, {"ubatch": 7}, lambda event, **fields: emissions.append({"event": event, **fields}), lambda: 8)
        self.assertEqual(calls, [])
        self.assertIs(wrapped("x", flag=True), marker)
        self.assertEqual(calls, [(('x',), {"flag": True})])
        self.assertEqual([row["callback"] for row in emissions], [0, 0])


class NixlLifecycleTests(unittest.TestCase):
    def test_telemetry_source_ids_and_handle_generation_replay_deduplication(self):
        lifecycle = NativeLifecycle(_Worker())
        lifecycle.nixl_engine = "local-engine-namespace"
        telemetry = SimpleNamespace(totalBytes=1024, descCount=3, xferDuration=17, postDuration=5)

        lifecycle.nixl_read_posted("local-request", "remote-request", "remote-engine-namespace",
                                   "same-numeric-handle", True, ["kv", "gdn"])
        lifecycle.nixl_handle_state("local-request", "same-numeric-handle", "DONE", telemetry)
        lifecycle.nixl_handle_state("local-request", "same-numeric-handle", "DONE", telemetry)
        lifecycle.nixl_read_posted("local-request", "remote-request", "remote-engine-namespace",
                                   "same-numeric-handle", False, ["kv"])
        lifecycle.nixl_handle_state("local-request", "same-numeric-handle", "DONE", telemetry)

        posted = [row for row in lifecycle.sink.events if row["event"] == "nixl_read_posted"]
        states = [row for row in lifecycle.sink.events if row["event"] == "nixl_handle_state"]
        self.assertEqual([row["handle_generation"] for row in posted], [1, 2])
        self.assertEqual(posted[0]["request_id"], "local-request")
        self.assertEqual(posted[0]["remote_request_id"], "remote-request")
        self.assertEqual(posted[0]["remote_engine"], "remote-engine-namespace")
        self.assertEqual([row["engine"] for row in states], ["local-engine-namespace"] * 2)
        self.assertEqual([row["handle_generation"] for row in states], [1, 2])
        self.assertEqual(states[0]["telemetry"], {
            "bytes": 1024, "descriptors": 3, "transfer_microseconds": 17, "post_microseconds": 5,
        })

    def test_installed_completion_preserves_failed_receipts_outside_success_candidates(self):
        lifecycle = NativeLifecycle(_Worker())
        result = SimpleNamespace(finished_recving=["ok", "failed"], failed_recving=["failed"],
                                 finished_sending=["sent"])

        class Native:
            engine_id = "nixl://engine-a"

            def get_transfer_results(self):
                return result

            def _log_failure(self, *args, **kwargs):
                return (args, kwargs)

        native = Native()
        connector = SimpleNamespace(connector_worker=native)
        modules = {name: types.ModuleType(name) for name in (
            "vllm", "vllm.distributed", "vllm.distributed.kv_transfer",
            "vllm.distributed.kv_transfer.kv_transfer_state",
        )}
        modules["vllm.distributed.kv_transfer.kv_transfer_state"].has_kv_transfer_group = lambda: True
        modules["vllm.distributed.kv_transfer.kv_transfer_state"].get_kv_transfer_group = lambda: connector
        with patch.dict(sys.modules, modules):
            lifecycle.install_nixl()

        self.assertIs(native.get_transfer_results(), result)
        publication, = [row for row in lifecycle.sink.events
                        if row["event"] == "nixl_completion_publication"]
        self.assertEqual(publication["engine"], "nixl://engine-a")
        self.assertEqual(publication["finished_receiving"], ["failed", "ok"])
        self.assertEqual(publication["failed_receiving"], ["failed"])
        self.assertEqual(publication["success_candidates"], ["ok"])


class EPLBDrainTests(unittest.TestCase):
    def test_repeated_budget_rejection_keeps_error_receipt_bounded(self):
        def rejected(_):
            raise ValueError("diagnostic tensor budget exhausted")
        lifecycle = NativeLifecycle(_Worker(), SimpleNamespace(stage_snapshot=rejected))
        for _ in range(100):
            lifecycle.eplb_commit_enqueued(SimpleNamespace(physical_to_logical_map=[1]), None, "commit")
        self.assertEqual(lifecycle.pending_maps, [])
        self.assertEqual(lifecycle.errors, ["ValueError"] * 16)

    def test_pending_map_is_query_only_and_never_copied_before_event_completion(self):
        lifecycle = NativeLifecycle(_Worker())
        event = _QueryOnlyEvent(False)
        value = _DeferredMap(event)
        lifecycle.pending_maps.append({"sequence": 1, "layer": 4, "boundary": "commit",
                                       "host": {"map": value}, "event": event, "published": False})

        self.assertEqual(lifecycle.drain_ready()["pending_maps"], 1)
        self.assertEqual((event.queries, event.synchronizes, value.cpu_calls), (1, 0, 0))
        self.assertFalse(any(row["event"] == "eplb_commit_completed" for row in lifecycle.sink.events))

        event.ready = True
        self.assertEqual(lifecycle.drain_ready()["pending_maps"], 0)
        self.assertEqual((event.queries, event.synchronizes, value.cpu_calls, value.tolist_calls), (2, 0, 0, 1))
        completed, = [row for row in lifecycle.sink.events if row["event"] == "eplb_commit_completed"]
        self.assertEqual(completed["physical_to_logical"], [4, 1, 0])


class SchedulerTransferTests(unittest.TestCase):
    def test_publication_and_consumption_are_distinct_with_before_after_and_failed_context(self):
        sink = _Sink()

        class Manager:
            def get_block_ids(self, request_id):
                return ["block-" + request_id]

        class Scheduler:
            _research_sink = sink
            kv_cache_manager = Manager()
            failed_recving_kv_req_ids = {"failed-request"}

            def _update_from_kv_xfer_finished(self, value):
                self.publication_input = value
                return "publication-return"

            def _update_waiting_for_remote_kv(self, request):
                self.consumed_request = request.request_id
                request.status = SimpleNamespace(name="RUNNING")
                return "consumption-return"

        scheduler = Scheduler()
        install_scheduler_transfers(scheduler)
        results = SimpleNamespace(finished_recving=["ok", "failed-request"],
                                  finished_sending=["sent"], failed_recving=["failed-request"])
        request = SimpleNamespace(request_id="failed-request", status=SimpleNamespace(name="WAITING"),
                                  num_computed_tokens=3, num_in_flight_tokens=1,
                                  num_output_tokens=0, num_prompt_tokens=8)

        self.assertEqual(scheduler._update_from_kv_xfer_finished(results), "publication-return")
        self.assertEqual(scheduler._update_waiting_for_remote_kv(request), "consumption-return")
        publication, consumed = sink.events
        self.assertEqual(publication["event"], "scheduler_kv_publication_consumed")
        self.assertEqual(publication["failed_receiving"], ["failed-request"])
        self.assertEqual(consumed["event"], "scheduler_remote_kv_ready_consumed")
        self.assertTrue(consumed["failed"])
        self.assertEqual(consumed["before"]["status"], "WAITING")
        self.assertEqual(consumed["after"]["status"], "RUNNING")
        self.assertEqual(consumed["before"]["cache_group_block_ids"], ["block-failed-request"])


if __name__ == "__main__":
    unittest.main()
