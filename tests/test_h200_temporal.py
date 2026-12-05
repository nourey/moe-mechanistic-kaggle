import copy
import hashlib
import json
import tempfile
import unittest
from pathlib import Path

from h200_research.contract import digest, read
from h200_research.temporal_deployment import render_temporal
from h200_research.temporal_evidence import compare_arms, index_requests, restore_case, seal_store, verify_store
from h200_research.temporal_workload import route_calendar, select_corpus, temporal_calendar


class FakeTokenizer:
    def apply_chat_template(self, messages, *, tokenize, add_generation_prompt, return_dict):
        assert tokenize and add_generation_prompt and not return_dict
        assert len(messages) == 1 and messages[0]["role"] == "user"
        return [7, *map(ord, messages[0]["content"]), 9]


def config():
    base = read(Path(__file__).resolve().parents[1] / "deploy/openshift/h200/config.example.json")
    base["temporal"] = {"state_claim": None, "store_id": None, "cpu_tier_bytes_per_rank": None}
    return base


class TemporalTests(unittest.TestCase):
    def test_phase_manifests_separate_two_and_four_gpus_with_same_state_pvc(self):
        cfg = config()
        cfg["temporal"] = {"state_claim": "test-fixture-store", "store_id": "fixture", "cpu_tier_bytes_per_rank": 1234}
        for phase, groups in (("producer", ("p",)), ("consumers", ("d1", "d2"))):
            rows, receipt = render_temporal(cfg, phase, candidate=True)
            self.assertEqual(receipt["gpu_count"], 2 * len(groups))
            self.assertEqual({r["kind"] for r in rows}, {"Service", "StatefulSet"})
            for group, sts in zip(groups, [r for r in rows if r["kind"] == "StatefulSet"], strict=True):
                spec = sts["spec"]["template"]["spec"]
                self.assertEqual(len(spec["containers"]), 1)
                self.assertEqual(spec["containers"][0]["resources"]["requests"]["nvidia.com/gpu"], 2)
                args = spec["containers"][0]["args"]
                transfer = json.loads(args[args.index("--kv-transfer-config") + 1])
                self.assertEqual(transfer["kv_connector"], "OffloadingConnector" if group == "p" else "StrictOffloadingConnector")
                self.assertEqual(transfer["kv_connector_extra_config"]["secondary_tiers"][0]["root_dir"], "/persistent/fixture")
                self.assertEqual("--enable-dbo" in args, group != "p")
                self.assertIn("--enable-eplb", args)
                self.assertIn("--async-scheduling", args)
                self.assertIn("deep_gemm", args)
            with self.assertRaisesRegex(ValueError, "unresolved temporal inputs"):
                render_temporal(cfg, phase)

    def test_frozen_unique_calendars_and_rank_preserving_resident_d2(self):
        rows = [{"prompt_id": str(i), "messages": [{"role": "user", "content": f"question {i}?"},
                                                  {"role": "assistant", "content": "excluded"}]} for i in range(28)]
        def select(candidates):
            return select_corpus(candidates, FakeTokenizer(), "f" * 40, discovery=16, validation=4,
                                 qualification=4, seed=1525, scan=32, context=1024)
        corpus = select(rows)
        self.assertEqual(corpus, select(rows))
        self.assertEqual(len({tuple(r["prompt_ids"]) for r in corpus["rows"]}), 24)
        trace = temporal_calendar(corpus, "discovery", [2, 4, 2], 1, drain=2, max_requests=20)
        self.assertEqual(len(trace["arrivals"]), 8)
        self.assertEqual(trace["periods"][-1]["offered_rps"], 0)
        with self.assertRaisesRegex(ValueError, "would reuse"):
            temporal_calendar(corpus, "discovery", [17], 1, drain=1, max_requests=50)
        refs = {"corpus_sha256": digest(corpus), "rows": {r["id"]: {"rank": r["rank"], "y1": 5, "tokens": [5, 999]}
                                                        for r in corpus["rows"]}}
        ranks = {"d1": ["http://local:8210", "http://local:8211"], "d2": ["http://local:8220", "http://local:8221"]}
        related = {}
        for control in (True, False):
            related[control] = route_calendar(trace, corpus, refs, ranks, activate_after=10**9, control=control)
        for i, work in enumerate(trace["arrivals"]):
            rid = work["request_id"]
            _, payload, bound = related[False][rid]
            self.assertEqual(payload, related[True][rid][1])
            self.assertEqual(payload["prompt"], work["prompt_ids"] + [5])
            self.assertEqual(payload["max_tokens"], 255)
            self.assertFalse(payload["ignore_eos"])
            if i < 2:
                self.assertEqual(bound["group"], "d1")
            self.assertEqual(related[True][rid][2]["group"], "d1")
        self.assertEqual({b["rank"] for _, _, b in related[False].values() if b["group"] == "d2"}, {0, 1})

    def test_failed_restore_join_cannot_pass_on_matching_output_alone(self):
        receipt = {"prompt_length": 3, "keys": {"one": {"path": "a", "group": 0}}}
        key = {"hex": "one", "path": "a"}
        def event(kind, t, **kw):
            return {"event": kind, "monotonic_ns": t, "request": "r", **kw}
        rows = [event("temporal_acceptance", 10, dp_rank=0, group="d1", cache_salt="i", prompt_tokens=4),
                event("fs_completed", 20, direction="load", success=True, bytes=128, keys=[key]),
                event("strict_lookup", 24, decision="accept", floor=3, rank=0, local_tokens=0,
                      native_external_tokens=3, native_async_load=True),
                event("gpu_job_completed", 30, direction="load", keys=[key]),
                event("temporal_grant", 40, position=3, count=1, submission_id="s"),
                event("temporal_first_worker_input", 50, position=3, count=1, dp_rank=0,
                      input_token=47, submission_id="s", gdn={"layer": {"decode_tokens": 1, "prefill_tokens": 0}}),
                {"event": "output_applied", "monotonic_ns": 60, "submission_id": "s"}]
        self.assertEqual(restore_case(receipt, index_requests(rows), "i", "d1", 0, 47, isolated=True)["status"], "PASS")
        corrupt = copy.deepcopy(rows)
        corrupt[4]["position"] = 2
        with self.assertRaisesRegex(ValueError, "original prompt work"):
            restore_case(receipt, index_requests(corrupt), "i", "d1", 0, 47, isolated=True)
        with self.assertRaisesRegex(ValueError, "filesystem-to-GPU"):
            restore_case(receipt, index_requests(rows[:3] + rows[4:]), "i", "d1", 0, 47, isolated=True)
        with self.assertRaisesRegex(ValueError, "output-application"):
            restore_case(receipt, index_requests(rows[:-1]), "i", "d1", 0, 47, isolated=True)

    def test_matched_comparison_rejects_another_calendar(self):
        shared = {"decode_only_valid": True, "trace_sha256": "same",
                  "run": {"activation_offset_ns": 10, "checkpoint": {"config_sha256": "one", "inputs": {"store": "s"}}},
                  "periods": [{"name": "post", "delivered_new_tokens_per_second": 2, "completions_per_second": 1}]}
        control, treatment = copy.deepcopy(shared), copy.deepcopy(shared)
        control["run"]["arm"], treatment["run"]["arm"] = "control", "treatment"
        control["restorations"], treatment["restorations"] = {"r": {"group": "d1"}}, {"r": {"group": "d2"}}
        treatment["periods"][0]["delivered_new_tokens_per_second"] = 4
        self.assertEqual(compare_arms(control, treatment)["period_deltas"][0]["output_tokens_per_second_delta"], 2)
        treatment["trace_sha256"] = "different"
        with self.assertRaisesRegex(ValueError, "same state, configuration, calendar"):
            compare_arms(control, treatment)

    def test_state_snapshot_rejects_same_length_content_drift(self):
        data = b"native"
        file_receipt = {"path": "block.bin", "bytes": len(data), "sha256": hashlib.sha256(data).hexdigest()}
        store = {"status": "VERIFIED_EXACT_PROMPT_END", "files": {"block.bin": file_receipt}}
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "block.bin"
            path.write_bytes(data)
            self.assertEqual(verify_store(store, directory)["verified_files"], 1)
            path.write_bytes(b"mutate")
            with self.assertRaisesRegex(ValueError, "sealed state file changed"):
                verify_store(store, directory)

    def test_store_seal_preserves_all_prefix_files_and_checks_pending_jobs(self):
        layout = [{"group": 0, "kind": "FullAttentionSpec"}, {"group": 1, "kind": "MambaSpec"}]
        corpus = {"rows": [{"id": "i", "rank": 0, "prompt_ids": [1, 2, 3]}]}
        cfg = config()
        refs = {"config_sha256": digest(cfg), "corpus_sha256": digest(corpus),
                "rows": {"i": {"rank": 0, "y1": 7, "tokens": [7, 8]}}}
        events = [{"event": "temporal_layout", "group": "p", "dp_rank": rank,
                   "groups": layout, "hash_tokens": 1} for rank in (0, 1)]
        keys = [{"hex": name, "path": name, "group": group, "boundary": boundary}
                for name, group, boundary in (("prefix", 0, 2), ("fa", 0, 3), ("gdn", 1, 3))]
        store_job = {"request": "r", "observer_instance": "p0", "job_identity": "0:1", "direction": "store"}
        events += [{"event": "temporal_acceptance", "cache_salt": "i", "request": "r", "group": "p",
                    "dp_rank": 0, "prompt_tokens": 3},
                   {"event": "temporal_grant", "request": "r", "position": 0, "count": 3, "submission_id": "s"},
                   {"event": "output_applied", "submission_id": "s"},
                   {"event": "fs_submitted", **store_job},
                   {"event": "fs_completed", **store_job, "success": True, "bytes": 3, "keys": keys}]
        with tempfile.TemporaryDirectory() as directory:
            for key in keys:
                (Path(directory) / key["path"]).write_bytes(b"K")
            receipt = seal_store(cfg, corpus, refs, events, directory)
            self.assertEqual(set(receipt["files"]), {"prefix", "fa", "gdn"})
            self.assertEqual(set(receipt["rows"]["i"]["keys"]), {"fa", "gdn"})
            with self.assertRaisesRegex(ValueError, "stores incomplete"):
                seal_store(cfg, corpus, refs, events[:-1], directory)


if __name__ == "__main__":
    unittest.main()
