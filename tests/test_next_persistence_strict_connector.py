"""Exercise the connector boundary without launching the vLLM runtime."""
import importlib.util
import json
import os
import sys
import tempfile
import unittest
from enum import Enum
from pathlib import Path
from types import ModuleType, SimpleNamespace
from unittest.mock import patch

from next_persistence.contract import RESTORE_FLOOR


Lookup = Enum("Lookup", "HIT_PENDING RETRY MISS HIT")
TAIL_KEY = b"tail" + (1).to_bytes(4, "big")


class NativeConnectorFixture:
    def __init__(self, vllm_config, role, kv_cache_config):
        manager = SimpleNamespace(lookup=lambda key, context: context.request.lookup)
        self.connector_scheduler = SimpleNamespace(manager=manager) if role == "scheduler" else None

    def get_num_new_matched_tokens(self, request, local):
        context = SimpleNamespace(req_id=request.request_id, request=request,
                                  get_offload_key_position=lambda key: request.boundary)
        self.connector_scheduler.manager.lookup(TAIL_KEY, context)
        return request.native_match

    def request_finished_all_groups(self, request, block_ids):
        return False, None


def load_connector_fixture():
    native = ModuleType("vllm.distributed.kv_transfer.kv_connector.v1.offloading_connector")
    native.OffloadingConnector = NativeConnectorFixture
    base = ModuleType("vllm.v1.kv_offload.base")
    base.get_offload_group_idx = lambda key: int.from_bytes(key[-4:], "big")
    path = Path(__file__).resolve().parents[1] / "next_persistence/strict_connector.py"
    spec = importlib.util.spec_from_file_location("next_persistence._strict_test", path)
    module = importlib.util.module_from_spec(spec)
    with patch.dict(sys.modules, {native.__name__: native, base.__name__: base, module.__name__: module}):
        spec.loader.exec_module(module)
    return module.StrictOffloadingConnector


class StrictConnectorTests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.trace = Path(directory.name) / "strict-rank-1.jsonl"
        connector = load_connector_fixture()
        with patch.dict(os.environ, {"NEXT_PERSISTENCE_STAGE": directory.name}):
            self.connector = connector(SimpleNamespace(parallel_config=SimpleNamespace(data_parallel_rank=1)),
                                       "scheduler", None)

    def request(self, request_id="strict", *, strict=True):
        return SimpleNamespace(request_id=request_id, num_prompt_tokens=18, boundary=17,
                               kv_transfer_params={RESTORE_FLOOR: 17} if strict else None,
                               lookup=Lookup.RETRY, native_match=(8, True))

    def test_waits_through_native_pending_then_accepts_full_match(self):
        req = self.request()
        self.assertEqual(self.connector.get_num_new_matched_tokens(req, 0), (None, False))
        self.assertEqual(self.connector.get_num_new_matched_tokens(req, 0), (None, False))
        req.lookup = Lookup.HIT_PENDING
        self.assertEqual(self.connector.get_num_new_matched_tokens(req, 0), (None, False))
        req.lookup, req.native_match = Lookup.HIT, (17, True)
        self.assertEqual(self.connector.get_num_new_matched_tokens(req, 0), (17, True))
        rows = [json.loads(line) for line in self.trace.read_text().splitlines()]
        self.assertEqual([row["attempt"] for row in rows], [1, 3, 4])
        self.assertEqual([row["decision"] for row in rows], ["defer_below_floor", "defer_below_floor", "accept"])
        self.assertEqual([row["key_changes"][0]["result"] for row in rows], ["RETRY", "HIT_PENDING", "HIT"])
        self.assertTrue(all(row["key_changes"][0]["boundary"] == 17 and row["rank"] == 1 for row in rows))

    def test_miss_defers_only_the_opt_in_request_until_outer_cleanup(self):
        strict = self.request()
        strict.lookup, strict.native_match = Lookup.MISS, (0, False)
        ordinary = self.request("ordinary", strict=False)
        self.assertEqual(self.connector.get_num_new_matched_tokens(strict, 0), (None, False))
        self.assertEqual(self.connector.get_num_new_matched_tokens(ordinary, 0), (8, True))
        self.assertEqual(self.connector.request_finished_all_groups(strict, ([], [])), (False, None))
        self.assertEqual(self.connector._traces, {})
        row, = map(json.loads, self.trace.read_text().splitlines())
        self.assertEqual((row["request"], row["decision"], row["key_changes"][0]["result"]),
                         ("strict", "defer_below_floor", "MISS"))

    def test_native_deferral_and_local_hit_count_are_preserved(self):
        req = self.request()
        req.native_match = (None, False)
        self.assertEqual(self.connector.get_num_new_matched_tokens(req, 4), (None, False))
        req.lookup, req.native_match = Lookup.HIT, (13, True)
        self.assertEqual(self.connector.get_num_new_matched_tokens(req, 4), (13, True))


if __name__ == "__main__":
    unittest.main()
