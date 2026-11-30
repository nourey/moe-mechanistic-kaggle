"""Synthetic receipts validate rejection rules, not physical GPU execution."""
import copy
import contextlib
import datetime
import io
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import AsyncMock, patch

from h200_research.capture_contract import descriptor, token_rows
from h200_research.contract import digest
from h200_research.native_qualification import analyze_frame, analyze_bundle


def frame(sequence=1):
    meta = descriptor("core-observer:1", token_rows(["native-request"], [1], [8], [8]), [(0,1)],
                      sample_rows=1, sequence=sequence, mode="FULL")
    meta["execution_path"] = [{"kind":"CUDA_GRAPH_REPLAY", "graph_identity":10, "graph_generation":1}]
    meta["descriptor_sha256"] = digest({k:v for k,v in meta.items() if k != "descriptor_sha256"})
    return {"descriptor":meta, "source":{"observer_instance":"synthetic-worker"},
            "completion":"CALLER_COMPUTE_STREAM_PREFIX_AND_OBSERVATION_COPY_COMPLETE",
            "bound_layer_ids":[0], "visits":[[[1,1,1,0]]], "route_generations":[[[sequence,sequence]]],
            "snapshots":[{"logical":[[[0]]], "physical":[[[1]]], "positions":[8],
                          "layers":{"0":{"logical_to_physical":[[1]], "replicas":[1],
                                           "local_expert_map":[-1,0]}}}]}


class NativeEvidenceChecks(unittest.TestCase):
    def test_map_correspondence_is_partial_not_full_physical_acceptance(self):
        result = analyze_frame(frame())
        self.assertEqual(result["status"], "OBSERVED_MAP_CORRESPONDENCE")
        self.assertIn("UNVERIFIED", result["full_physical_qualification"])

    def test_same_routing_in_later_graph_replay_is_legitimate_with_fresh_stamp(self):
        self.assertEqual(analyze_frame(frame(2))["frame_sequence"], 2)

    def test_stale_graph_buffer_fails_even_if_descriptor_is_current(self):
        stale = frame(2); stale["route_generations"] = [[[1,1]]]
        with self.assertRaisesRegex(ValueError,"stale cached"):
            analyze_frame(stale)

    def test_wrong_placement_fails(self):
        value=frame();value["snapshots"][0]["physical"]=[[[0]]]
        with self.assertRaisesRegex(ValueError,"wrong/stale"):
            analyze_frame(value)

    def test_missing_layer_write_is_not_zero_work(self):
        value=frame();value["visits"][0][0][0]=0
        with self.assertRaisesRegex(ValueError,"missing/repeated"):
            analyze_frame(value)

    def test_capture_is_never_promoted_to_request_execution(self):
        value=frame();value["descriptor"]["execution_path"][0]["kind"]="CUDA_GRAPH_CAPTURE"
        meta=value["descriptor"];meta["descriptor_sha256"]=digest({k:v for k,v in meta.items() if k!="descriptor_sha256"})
        self.assertEqual(analyze_frame(value)["status"],"CAPTURE_ONLY_NOT_REQUEST_EXECUTION")

    def test_empty_layers_missing_ubatch_and_incomplete_copy_fail(self):
        for mutate in (lambda f:f.update(bound_layer_ids=[]), lambda f:f.update(snapshots=[]),
                       lambda f:f.update(completion="HOST_RETURN")):
            value=frame();mutate(value)
            with self.assertRaises(ValueError):analyze_frame(value)

    def test_cpu_frontier_difference_is_retained_for_async_reconciliation(self):
        value=frame();value["snapshots"][0]["positions"]=[7]
        result=analyze_frame(value)
        self.assertEqual(result["frontier_differences"][0]["actual_position"],7)

    def test_wrong_request_owner_invalidates_even_when_aggregate_grants_match(self):
        events=[{"event":"scheduler_output","submission_id":"core-observer:1","grants":{"native-request":1}},
                {"event":"worker_batch","submission_id":"core-observer:1", "token_row_ranges":[
                    {"request_id":"different-owner","start_row":0,"end_row":1}]}]
        result=analyze_bundle([frame()],events)
        self.assertEqual(result["status"],"INVALID")
        self.assertTrue(any("owner" in r["reason"] for r in result["failures"]))

    def test_absent_application_remains_explicitly_unverified(self):
        result=analyze_bundle([frame()],[])
        self.assertEqual(result["status"],"PARTIAL")
        self.assertFalse(result["request_submission_joins"]["core-observer:1"]["application_present"])


class QualificationCommandTests(unittest.TestCase):
    def fixture(self, root):
        from tests.test_h200_contract import complete_config
        from tests.test_h200_workload import corpus
        from h200_research.workload import freeze
        config = complete_config()
        trace = freeze(corpus(), "E0-A", [1], 1, max_requests=2)
        auth = {"approved": True, "scopes": ["native-observation-qualification"],
                "run_id": config["run_id"], "config_sha256": digest(config),
                "expires_utc": (datetime.datetime.now(datetime.timezone.utc) + datetime.timedelta(minutes=5)).isoformat()}
        for name, value in (("config", config), ("trace", trace), ("auth", auth)):
            (root / (name + ".json")).write_text(json.dumps(value))
        args = ["qualify-observation", "--config", str(root / "config.json"), "--trace", str(root / "trace.json"),
                "--authorization", str(root / "auth.json"), "--output", str(root / "out")]
        return config, trace, auth, args

    def test_scope_is_explicit_and_cannot_silently_release_e0_discovery(self):
        from h200_research.cli import main
        with tempfile.TemporaryDirectory() as path:
            root = Path(path); config, trace, auth, args = self.fixture(root)
            with patch("h200_research.replay.replay", new_callable=AsyncMock, return_value=[]) as replay:
                with contextlib.redirect_stdout(io.StringIO()) as output:
                    main(args)
                self.assertEqual(replay.await_count, 1)
                self.assertIn("NOT_E0_DISCOVERY", output.getvalue())
                args[0] = "replay"
                with self.assertRaisesRegex(ValueError, "authorization"):
                    main(args + ["--qualification", str(root / "missing.json")])
                self.assertEqual(replay.await_count, 1)

    def test_missing_authority_scope_is_rejected_before_network_work(self):
        from h200_research.cli import main
        with tempfile.TemporaryDirectory() as path:
            root = Path(path); _, _, auth, args = self.fixture(root)
            auth["scopes"] = ["E0"]
            (root / "auth.json").write_text(json.dumps(auth))
            with patch("h200_research.replay.replay", new_callable=AsyncMock) as replay:
                with self.assertRaisesRegex(ValueError, "authorization"):
                    main(args)
                replay.assert_not_called()

    def test_long_trace_is_rejected_even_when_validly_sealed_and_authorized(self):
        from h200_research.cli import main
        from h200_research.workload import freeze
        from tests.test_h200_workload import corpus
        with tempfile.TemporaryDirectory() as path:
            root = Path(path); _, _, _, args = self.fixture(root)
            trace = freeze(corpus(), "E0-A", [0.001], 121, max_requests=2)
            (root / "trace.json").write_text(json.dumps(trace))
            with patch("h200_research.replay.replay", new_callable=AsyncMock) as replay:
                with self.assertRaisesRegex(ValueError, "qualification-only"):
                    main(args)
                replay.assert_not_called()


if __name__ == "__main__":unittest.main()
