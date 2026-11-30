"""Operator orchestration tests. No cluster, model, HTTP or GPU calls."""
import datetime as dt
import json
import tempfile
import unittest
import zipfile
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

from h200_research import operator as op
from h200_research import operator_archive as archive
from h200_research.contract import LABEL, digest, read, write
from h200_research.deployment import write_overlay
from h200_research.operations import package
from tests.test_h200_contract import complete_config
from tests.test_h200_workload import corpus

SOURCE = "a" * 40


class OperatorTests(unittest.TestCase):
    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()
        self.addCleanup(self.directory.cleanup)
        self.root = Path(self.directory.name) / "evidence"
        self.root.mkdir()
        self.config = complete_config()
        self.expires = (op.utc() + dt.timedelta(hours=2)).isoformat()
        self.config["operator"] = {
            **op.template()["operator"], "oc_context": "test", "api_server": "https://api.example.invalid",
            "allocation_expires_utc": self.expires, "allocation_id": "fake", "phase_timeout_seconds": 600,
            "rollout_timeout_seconds": 120, "metrics_interval_seconds": 1, "drain_seconds": 1,
        }
        write(self.root / "site.json", self.config)
        write(self.root / "slo.json", self.config["operator"]["slo"])
        write(self.root / "corpus.json", corpus())
        write(self.root / "RUN.json", {"git_commit": SOURCE, "config_sha256": digest(self.config),
              "ownership": "owner", "inputs": op.files(self.root)})
        write(self.root / "STATE.json", {"phases": {}, "attempts": 0})
        self.approval = self.root.parent / "approval.json"
        self.qualified = None
        self.addCleanup(patch.stopall)
        self.source = patch.object(op, "provenance", return_value=SOURCE).start()
        self.bind_patch = patch.object(op.Session, "bind_context")
        self.bind = self.bind_patch.start()

    def args(self, phase, *, trace=None, full=False, approve=True):
        gate = {"approved": approve, "expires_utc": self.expires, "reviewer": "CPU fixture",
                "checkpoint": op.checkpoint(self.root, phase, trace)}
        if full:
            gate.update(qualification="FULL_PASS", mechanisms={k: "raw-proof.json" for k in op.PHYSICAL_CHECKS})
        if phase in ("e0-a", "e0-b"):
            gate["workload_review"] = "fixture pilot rationale and observation scope"
        write(self.approval, gate)
        return SimpleNamespace(workspace=self.root, phase=phase, trace=trace, approval=self.approval)

    def set_phase(self, phase, status="COMPLETE"):
        state = read(self.root / "STATE.json")
        state["phases"][phase] = {"attempt": "fake-" + phase, "status": status}
        write(self.root / "STATE.json", state)
        folder = self.root / "attempts" / ("fake-" + phase)
        folder.mkdir(parents=True, exist_ok=True)
        return folder

    def q_fixture(self, valid=True):
        self.set_phase("deploy")
        self.qualified = self.set_phase("qualify")
        write(self.qualified / "raw-proof.json", {"scope": "synthetic"})
        write(self.qualified / "PHYSICAL_REPORT.json", {"status": "PARTIAL", "config_sha256": digest(self.config),
              "checks": {"exact_rank_membership": valid, "distinct_full_h200": True,
                         "runtime_import_probes": True, "forced_pair_receipts": True,
                         "gpu_inventory_matches_worker": True}})

    def test_unapproved_wrong_context_and_seal_never_reach_cluster(self):
        with self.assertRaisesRegex(ValueError, "approval"):
            op.execute(self.args("preflight", approve=False))
        approved = self.args("preflight")
        write(self.root / "corpus.json", {})
        with self.assertRaisesRegex(ValueError, "sealed input changed"):
            op.execute(approved)
        self.bind.assert_not_called()

    def test_live_state_must_advance_and_interrupted_traffic_is_not_replayed(self):
        with self.assertRaisesRegex(ValueError, "prerequisite"):
            op.execute(self.args("qualify"))
        self.set_phase("deploy")
        self.set_phase("qualify", "IN_PROGRESS")
        with self.assertRaisesRegex(ValueError, "already attempted"):
            op.execute(self.args("qualify"))
        self.bind.assert_not_called()
        out = self.root.parent / "partial.zip"
        package(self.root, archive=out)
        receipt = archive.verify(out, str(out) + ".sha256")
        self.assertGreater(receipt["files"], 4)

    def test_wrong_server_refuses_before_remote_action(self):
        self.bind_patch.stop()
        session = op.Session(self.root, self.root / "work", self.config, read(self.root / "RUN.json"))
        with patch.object(session, "command", return_value={"stdout":"https://other.invalid"}) as command:
            with self.assertRaisesRegex(ValueError, "does not match"):
                session.bind_context()
            self.assertEqual(command.call_count, 1)
            self.assertEqual(command.call_args.args[0][:2], ["config", "view"])

    def test_stale_full_pass_or_failed_structural_probe_blocks_discovery(self):
        self.q_fixture(valid=False)
        with self.assertRaisesRegex(ValueError, "structural physical"):
            op.execute(self.args("discover", full=True))
        self.q_fixture()
        args = self.args("discover", full=True)
        write(self.qualified / "raw-proof.json", {"changed": True})
        with self.assertRaisesRegex(ValueError, "mismatched approval"):
            op.execute(args)
        self.bind.assert_not_called()

    def test_exact_frozen_calendar_is_bound_to_review(self):
        trace = op.calendar(self.config, corpus(), "e0-a", "E0-A", [1, 2], 2)
        trace["arrivals"][0]["prompt_ids"][0] += 1
        trace["sha256"] = digest({k: v for k, v in trace.items() if k != "sha256"})
        file = self.root.parent / "trace.json"
        write(file, trace)
        with self.assertRaisesRegex(ValueError, "exact frozen"):
            op.checkpoint(self.root, "e0-a", file)

    def test_authorized_stages_resume_with_fresh_approval(self):
        self.q_fixture()
        op.write(self.root / "calendars/discover.json", op.calendar(self.config, corpus(), "discover", "pilot", [1], 2))
        with patch.object(op.Session, "before_traffic", return_value=({}, {})), \
             patch.object(op.Session, "episode", return_value={"planned": 2}) as episode, \
             patch.object(op.Session, "finish_evidence"):
            for phase in ("discover", "e0-a", "e0-b"):
                trace = None
                if phase != "discover":
                    trace = self.root.parent / (phase + ".json")
                    write(trace, op.calendar(self.config, corpus(), phase, phase.upper(), [1], 2))
                self.assertEqual(op.execute(self.args(phase, full=True, trace=trace))["status"], "COMPLETE")
            self.assertEqual(episode.call_count, 3)
            with self.assertRaisesRegex(ValueError, "already attempted"):
                op.execute(self.args("discover", full=True))
            self.assertEqual(episode.call_count, 3)

    def test_failed_workload_still_collects_and_records_original_error(self):
        self.q_fixture()
        write(self.root / "calendars/discover.json", op.calendar(self.config, corpus(), "discover", "pilot", [1], 2))
        with patch.object(op.Session, "before_traffic", return_value=({}, {})), \
             patch.object(op.Session, "episode", side_effect=RuntimeError("lost inference")), \
             patch.object(op.Session, "finish_evidence", side_effect=RuntimeError("lost collection")):
            with self.assertRaisesRegex(RuntimeError, "lost inference"):
                op.execute(self.args("discover", full=True))
        state = read(self.root / "STATE.json")["phases"]["discover"]
        self.assertEqual(state["status"], "FAILED")
        attempt = self.root / "attempts" / state["attempt"]
        self.assertEqual(read(attempt / "COLLECTION_ERROR.json")["error"], "lost collection")
        self.assertEqual(read(attempt / "ERROR.json")["reason"], "lost inference")

    def test_cleanup_rejects_replacement_and_uses_uid_precondition(self):
        session = op.Session(self.root, self.root / "work", self.config, read(self.root / "RUN.json"))
        node = self.config["namespace"]
        wanted = {"kind": "StatefulSet", "apiVersion": "apps/v1", "metadata": {"name": "pod",
                  "namespace": node, "labels": {LABEL: self.config["run_id"]},
                  "annotations": {"research.llm-d.ai/operator-owner": "owner"}}}
        write(self.root / "OBJECTS.json", {"test": {"object": wanted, "uid": "old"}})
        other = {**wanted, "metadata": {**wanted["metadata"], "uid": "new"}}
        with patch.object(session, "get", return_value=other), patch.object(session, "command") as command:
            with self.assertRaisesRegex(ValueError, "cleanup not confirmed"):
                session.cleanup()
            command.assert_not_called()
        other["metadata"]["uid"] = "old"
        with patch.object(session, "get", return_value=other), \
             patch.object(session, "command", return_value={"stdout": ""}) as command:
            self.assertEqual(session.cleanup()["status"], "ALL_RECORDED_OBJECTS_ABSENT")
            delete, verify = command.call_args_list
            self.assertEqual(delete.args[0], ["delete", "--raw", f"/apis/apps/v1/namespaces/{node}/statefulsets/pod", "-f", "-"])
            self.assertEqual(json.loads(delete.kwargs["data"])["preconditions"], {"uid": "old"})
            self.assertEqual(verify.args[0][0], "get")

    def test_archive_detects_tampered_members_and_traversal_before_extract(self):
        out = self.root.parent / "result with space.zip"
        package(self.root, archive=out)
        extracted = self.root.parent / "unpacked"
        self.assertEqual(archive.verify(out, str(out) + ".sha256", extracted)["status"], "INTEGRITY_PASS")
        self.assertEqual(archive.analyze(extracted, self.root.parent / "analysis.json")["episodes"], {})
        with zipfile.ZipFile(out, "a") as z:
            z.writestr("../escaped.txt", "no")
        checksum = out.with_name(out.name + ".sha256")
        checksum.write_text(archive.sha256(out) + "  " + out.name + "\n")
        dest = self.root.parent / "rejected"
        with self.assertRaisesRegex(ValueError, "unsafe"):
            archive.verify(out, checksum, dest)
        self.assertFalse(dest.exists())

    def test_gpu_inventory_checks_driver_mig_and_cross_pod_uuid(self):
        def runtime(first, second, driver="580.178.04", mig="Disabled"):
            return {"nvidia-smi": {"exit_code": 0, "stdout": "".join(
                f"GPU-{idx}, NVIDIA H200, 142000, bus-{idx}, {driver}, {mig}\n" for idx in (first, second))}}
        self.assertEqual(len(op.gpu_inventory([runtime(0, 1), runtime(2, 3)], "580.126.20")), 4)
        for second, reason in ((runtime(1, 3), "distinct"), (runtime(2, 3, mig="Enabled"), "MIG"),
                               (runtime(2, 3, driver="570.12.00"), "driver")):
            with self.assertRaisesRegex(ValueError, reason):
                op.gpu_inventory([runtime(0, 1), second], "580.126.20")

    def test_preflight_validates_owned_manifest_and_never_creates_live_resource(self):
        write_overlay(self.config, self.root / "overlay")
        session = op.Session(self.root, self.root / "work", self.config, read(self.root / "RUN.json"))
        seen = []
        def fake(args, *, data=None):
            seen.append(args)
            if args[:2] == ["auth", "can-i"]:
                return {"stdout": "yes"}
            if args[:2] == ["get", "pvc"]:
                return {"stdout": json.dumps({"status": {"phase": "Bound"}})}
            if args[:2] == ["get", "node"]:
                return {"stdout": json.dumps({"status": {"conditions": [{"type": "Ready", "status": "True"}],
                        "allocatable": {"nvidia.com/gpu": "4"}}, "spec": {}})}
            if args[:2] == ["get", "gatewayclass"]:
                return {"stdout": json.dumps({"status": {"conditions": [{"type": "Accepted", "status": "True"}]}})}
            if args[0] == "create":
                self.assertIn("--dry-run=server", args)
                obj = json.loads(data)
                if obj["kind"] == "Pod":
                    self.assertEqual(obj["metadata"]["labels"]["research.llm-d.ai/operator-owner"], "owner")
            return {"stdout": ""}
        with patch.object(session, "command", side_effect=fake), patch.dict("os.environ",
                {"MOE_RESEARCH_CONTROL_TOKEN": "fixture"}):
            self.assertEqual(session.preflight()["status"], "PREFLIGHT_PASS")
        self.assertTrue(any(x[0] == "create" for x in seen))

    def test_model_verify_rejects_changed_staged_bytes(self):
        model = self.root.parent / "model"
        model.mkdir()
        shard = model / "fixture.safetensors"
        shard.write_bytes(b"fake")
        write(model / "MODEL_MANIFEST.json", {"repo": self.config["model"]["repo"],
            "revision": self.config["model"]["revision"],
            "files": [{"name": shard.name, "sha256": archive.sha256(shard), "bytes": 4}]})
        self.assertEqual(op.verify_model(model)["status"], "MODEL_FILES_MATCH")
        shard.write_bytes(b"fail")
        with self.assertRaisesRegex(ValueError, "model file mismatch"):
            op.verify_model(model)


if __name__ == "__main__":
    unittest.main()
