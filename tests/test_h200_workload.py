"""CPU-only contracts for H200 workload, replay, analysis, and operations helpers."""
from __future__ import annotations

import asyncio
import copy
import json
import sys
import tempfile
import types
import unittest
import zipfile
from pathlib import Path
from unittest.mock import patch

from h200_research.analysis import qualification, summarize
from h200_research.contract import MODEL, MODEL_REVISION, digest
from h200_research.operations import cleanup_plan, collect, package
from h200_research.replay import completion_url, replay, sse_objects
from h200_research.workload import freeze, validate


def corpus():
    return {
        "schema": "moe-corpus-v1", "model": MODEL, "tokenizer_revision": MODEL_REVISION,
        "rows": [
            {"id": "a", "mode": "E0-A", "family": "fixed", "prompt_ids": [1, 2], "max_tokens": 4},
            {"id": "b", "mode": "E0-A", "family": "fixed", "prompt_ids": [3, 4], "max_tokens": 4},
            {"id": "c", "mode": "E0-B", "family": "mixed", "prompt_ids": [5], "max_tokens": 3},
        ],
    }


def approved_slo():
    return {"schema": "moe-slo-v1", "approved": True,
            "denominator": "all_planned_offers", "ttft_seconds": 1.0,
            "mean_tpot_seconds": 0.5}


class WorkloadContractTests(unittest.TestCase):
    def test_frozen_calendar_is_deterministic_sealed_and_open_loop(self):
        first = freeze(corpus(), "E0-A", [2, 4], 1, max_requests=10, seed=9)
        second = freeze(corpus(), "E0-A", [2, 4], 1, max_requests=10, seed=9)

        self.assertEqual(first, second)
        self.assertEqual(first["periods"], [
            {"name": "plateau-0", "start_offset_ns": 0, "end_offset_ns": 1_000_000_000, "offered_rps": 2},
            {"name": "plateau-1", "start_offset_ns": 1_000_000_000, "end_offset_ns": 2_000_000_000, "offered_rps": 4},
        ])
        self.assertEqual([row["offset_ns"] for row in first["arrivals"]],
                         [0, 500_000_000, 1_000_000_000, 1_250_000_000, 1_500_000_000, 1_750_000_000])
        self.assertEqual(first["rate_interpretation"],
                         "operational offered rates; not saturation thresholds or a scaling signal")
        self.assertEqual(validate(first), first)

    def test_reordered_trace_is_rejected_even_if_resealed(self):
        trace = freeze(corpus(), "E0-A", [3], 1, max_requests=10)
        changed = copy.deepcopy(trace)
        changed["arrivals"][0], changed["arrivals"][1] = changed["arrivals"][1], changed["arrivals"][0]
        changed["sha256"] = digest({key: value for key, value in changed.items() if key != "sha256"})
        with self.assertRaisesRegex(ValueError, "reordered offers"):
            validate(changed)

    def test_invalid_equal_length_protocol_and_safety_population_are_rejected(self):
        uneven = corpus()
        uneven["rows"][1]["prompt_ids"] = [3, 4, 5]
        with self.assertRaisesRegex(ValueError, "equal prompt length"):
            freeze(uneven, "E0-A", [1], 1, max_requests=10)
        with self.assertRaisesRegex(ValueError, "safety budget"):
            freeze(corpus(), "E0-A", [4], 1, max_requests=3)


class ReplayContractTests(unittest.TestCase):
    def test_completion_url_accepts_only_plain_private_endpoint(self):
        self.assertEqual(completion_url("https://gateway.invalid/v1"),
                         "https://gateway.invalid/v1/completions")
        self.assertEqual(completion_url("http://gateway.invalid/"),
                         "http://gateway.invalid/v1/completions")
        for endpoint in ("https://user:pass@gateway.invalid", "https://gateway.invalid/?token=x",
                         "https://gateway.invalid/#fragment"):
            with self.subTest(endpoint=endpoint):
                with self.assertRaisesRegex(ValueError, "invalid private endpoint"):
                    completion_url(endpoint)

    def test_sse_parser_preserves_multiline_events_and_done(self):
        lines = [
            'data: {"id":"r1",',
            'data: "choices":[{"text":"x"}]}',
            "",
            "data: [DONE]",
            "",
        ]
        self.assertEqual(list(sse_objects(lines)), [
            {"id": "r1", "choices": [{"text": "x"}]}, None,
        ])

    def test_replay_uses_fixed_offers_with_a_local_streaming_fake(self):
        class Response:
            status_code = 200

            async def __aenter__(self):
                return self

            async def __aexit__(self, *unused):
                return False

            def raise_for_status(self):
                return None

            async def aiter_lines(self):
                for line in (
                    'data: {"id":"server-r1","choices":[{"text":"x","token_ids":[7]}]}', "",
                    'data: {"id":"server-r1","choices":[{"text":"y","token_ids":[8],"finish_reason":"stop"}],"usage":{"completion_tokens":2}}', "",
                    "data: [DONE]", "",
                ):
                    yield line

        class Client:
            def __init__(self):
                self.calls = []

            def stream(self, method, url, *, json, headers):
                self.calls.append((method, url, json, headers))
                return Response()

        trace = freeze(corpus(), "E0-A", [1], 0.001, max_requests=2)
        config = {"site": {"gateway_endpoint": "http://gateway.invalid"},
                  "safety": {"followup_seconds": 1, "max_inflight": 1,
                             "request_timeout_seconds": 1}}
        client = Client()
        with tempfile.TemporaryDirectory() as temporary:
            # replay imports httpx even when the caller supplies a local client.
            with patch.dict(sys.modules, {"httpx": types.ModuleType("httpx")}):
                events = asyncio.run(replay(config, trace, Path(temporary) / "run", client=client))
            receipt = json.loads((Path(temporary) / "run" / "CLIENT_RECEIPT.json").read_text())
        self.assertEqual(len(client.calls), 1)
        method, url, request, headers = client.calls[0]
        self.assertEqual((method, url), ("POST", "http://gateway.invalid/v1/completions"))
        self.assertEqual(request["request_id"], trace["arrivals"][0]["request_id"])
        self.assertEqual(headers["X-Request-Id"], request["request_id"])
        self.assertEqual(receipt["planned"], 1)
        self.assertEqual([row["status"] for row in events if row["event"] == "terminal"], ["NORMAL"])


class AnalysisContractTests(unittest.TestCase):
    def test_all_planned_denominator_retains_missing_and_coalesced_timing_unknown(self):
        trace = freeze(corpus(), "E0-A", [3], 1, max_requests=4)
        first, second, third = trace["arrivals"]
        events = [
            {"event": "submitted", "request_id": first["request_id"], "planned_ns": 0, "monotonic_ns": 100},
            {"event": "output_chunk", "request_id": first["request_id"], "monotonic_ns": 200, "token_ids": [1]},
            {"event": "output_chunk", "request_id": first["request_id"], "monotonic_ns": 300, "token_ids": [2]},
            {"event": "terminal", "request_id": first["request_id"], "monotonic_ns": 350,
             "status": "NORMAL", "usage": {"completion_tokens": 2}},
            {"event": "submitted", "request_id": second["request_id"], "planned_ns": 0, "monotonic_ns": 100},
            {"event": "output_chunk", "request_id": second["request_id"], "monotonic_ns": 200, "token_ids": [5, 6]},
            {"event": "terminal", "request_id": second["request_id"], "monotonic_ns": 300,
             "status": "NORMAL", "usage": {"completion_tokens": 2}},
            {"event": "planned_offer", "request_id": third["request_id"], "monotonic_ns": 100},
        ]
        result = summarize(trace, events, approved_slo())
        rows = {row["request_id"]: row for row in result["requests"]}

        self.assertEqual(result["planned"], 3)
        self.assertEqual(result["goodput"]["denominator"], 3)
        self.assertEqual(result["missing"], [third["request_id"]])
        self.assertEqual(result["accounting"], "FAIL")
        self.assertTrue(rows[first["request_id"]]["slo_pass"])
        self.assertEqual(rows[second["request_id"]]["token_timing"], "UNKNOWN_COALESCED_OR_ABSENT_IDS")
        self.assertIsNone(rows[second["request_id"]]["slo_pass"])
        self.assertEqual(result["goodput"]["unknown_slo_outcomes"], 1)

    def test_duplicate_and_orphan_terminals_fail_accounting(self):
        trace = freeze(corpus(), "E0-A", [1], 1, max_requests=2)
        rid = trace["arrivals"][0]["request_id"]
        events = [
            {"event": "terminal", "request_id": rid, "status": "ERROR"},
            {"event": "terminal", "request_id": rid, "status": "ERROR"},
            {"event": "terminal", "request_id": "foreign", "status": "ERROR"},
        ]
        result = summarize(trace, events, approved_slo())
        self.assertEqual(result["duplicates"], [rid])
        self.assertEqual(result["orphans"], ["foreign"])
        self.assertEqual(result["accounting"], "FAIL")

    def test_qualification_never_promotes_http_like_prechecks_to_full_pass(self):
        workers = [
            {"event": "worker_initialized", "group": group, "dp_rank": rank,
             "gpu_uuid": f"GPU-{group}-{rank}", "gpu_name": "NVIDIA H200", "ep_world_size": 2}
            for group in ("p", "d1") for rank in (0, 1)
        ]
        probes = [{"request_id": f"synthetic-{p}-{d}", "prefill_rank": p, "decode_group": "d1", "decode_rank": d,
                   "http_status": [200, 200], "decode_response": {"usage": {"completion_tokens": 1}}}
                  for p in (0, 1) for d in (0, 1)]
        result = qualification({"stage": 1}, probes, workers,
                               [{"status": "IMPORT_PROBE_PASS"}] * 2)
        self.assertEqual(result["status"], "PARTIAL")
        for name in ("request_correlated_completed_read", "actual_ep_kernel_dependency",
                     "hybrid_state_continuation", "gateway_sidecar_path",
                     "graph_dbo_routing_attribution"):
            self.assertIsNone(result["checks"][name])
            self.assertIn(name, result["missing"])
        duplicated = [probes[0]] * 4
        self.assertEqual(qualification({"stage": 1}, duplicated, workers,
                         [{"status": "IMPORT_PROBE_PASS"}] * 2)["status"], "BLOCKED")


class OperationsContractTests(unittest.TestCase):
    def setUp(self):
        self.config = {"namespace": "research-ns", "run_id": "review-run"}
        self.object = {"apiVersion": "apps/v1", "kind": "StatefulSet", "metadata": {
            "name": "review-run-p", "namespace": "research-ns", "uid": "uid-1",
            "labels": {"research.llm-d.ai/run": "review-run"},
        }}

    def test_cleanup_plan_is_namespaced_run_owned_and_uid_preconditioned(self):
        plan = cleanup_plan(self.config, [self.object])
        self.assertEqual(plan[0]["url"], "/apis/apps/v1/namespaces/research-ns/statefulsets/review-run-p")
        self.assertEqual(plan[0]["body"]["preconditions"], {"uid": "uid-1"})
        self.assertEqual(plan[0]["body"]["propagationPolicy"], "Foreground")

    def test_cleanup_refuses_foreign_namespace_run_or_missing_uid(self):
        cases = (
            ("namespace", lambda obj: obj["metadata"].update(namespace="other-ns")),
            ("run", lambda obj: obj["metadata"]["labels"].update({"research.llm-d.ai/run": "other-run"})),
            ("uid", lambda obj: obj["metadata"].pop("uid")),
        )
        for name, mutate in cases:
            with self.subTest(name=name):
                obj = copy.deepcopy(self.object)
                mutate(obj)
                with self.assertRaises(ValueError):
                    cleanup_plan(self.config, [obj])

    def test_collection_rejects_foreign_pods_before_log_or_copy_actions(self):
        calls = []

        def execute(argv, **unused):
            calls.append(argv)
            return json.dumps({"items": [{"metadata": {"name": "other", "uid": "u",
                "namespace": "research-ns", "labels": {"research.llm-d.ai/run": "wrong"}},
                "spec": {"containers": []}}]})

        with tempfile.TemporaryDirectory() as temporary:
            with self.assertRaisesRegex(ValueError, "foreign pod"):
                collect(self.config, Path(temporary) / "collection", execute=execute)
        self.assertEqual(len(calls), 1)

    def test_collection_requires_same_pod_incarnation_after_artifact_reads(self):
        pod = {"metadata": {"name": "review-run-p-0", "uid": "old", "namespace": "research-ns",
               "labels": {"research.llm-d.ai/run": "review-run", "research.llm-d.ai/group": "p"}},
               "spec": {"containers": [{"name": "vllm"}]}, "status": {}}
        calls = []

        def execute(argv, **unused):
            calls.append(argv)
            if argv[:4] == ["oc", "get", "pods", "-n"]:
                return json.dumps({"items": [pod]})
            if argv[:3] == ["oc", "get", "pod"]:
                changed = copy.deepcopy(pod)
                changed["metadata"]["uid"] = "new"
                return json.dumps(changed)
            return "log output"

        with tempfile.TemporaryDirectory() as temporary:
            with self.assertRaisesRegex(ValueError, "incarnation changed"):
                collect(self.config, Path(temporary) / "collection", execute=execute)
        self.assertTrue(any(call[:2] == ["oc", "logs"] for call in calls))

    def test_package_blocks_credential_and_weight_paths_but_archives_safe_evidence(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary) / "safe"
            root.mkdir()
            (root / "receipt.json").write_text('{"status":"PARTIAL"}\n')
            archive = Path(package(root))
            with zipfile.ZipFile(archive) as contents:
                self.assertIn("receipt.json", contents.namelist())
                self.assertIn("SHA256_MANIFEST.json", contents.namelist())

        for name in ("credentials.json", "model.pt"):
            with self.subTest(name=name), tempfile.TemporaryDirectory() as temporary:
                root = Path(temporary) / "unsafe"
                root.mkdir()
                (root / name).write_text("not a payload")
                with self.assertRaises(ValueError):
                    package(root)


if __name__ == "__main__":
    unittest.main()
