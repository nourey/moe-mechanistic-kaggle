import copy
import hashlib
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import AsyncMock, Mock, call, patch

from next_persistence import run as runner
from next_persistence.contract import VLLM_REVISION, analyze, check_case, frozen_plan, plan, read, write
from next_persistence.run import gpu_rows, store_inventory
from next_persistence.worker import worker_identities


class PersistenceEvidenceTests(unittest.TestCase):
    def fixture(self):
        layout = {"hash_tokens": 32, "mamba_mode": "align", "groups": [
            {"group": 0, "kind": "FullAttentionSpec", "block": 128},
            {"group": 1, "kind": "MambaSpec", "block": 128, "shapes": [[8, 3], [1, 128, 128]],
             "dtypes": ["fp16","fp32"]}]}
        expected = plan({0:layout,1:layout}, 4096)["dp0-aligned"]
        n = len(expected["tokens"])
        keys = [{"group": i, "hex": f"key{i}", "path": f"state/g{i}.bin"} for i in (0,1)]
        files = {k["path"]: {"bytes": 1024, "sha256": "f" * 64} for k in keys}
        events, output = {}, {}
        for phase in ("reference","producer","restore","empty"):
            rid = phase + "-internal"
            output[phase] = {"native_id": rid, "rank_hint": 0, "finish_reason": "length",
                             "tokens": [42] * (1 if phase=="producer" else 8), "logprobs": [-.5] * 8}
            def row(event, **kw):
                return {"event":event,"request":rid,"rank":0, "monotonic_ns":kw.pop("ns", 10), **kw}
            events[phase] = [row("accepted",prompt_tokens=n),row("match",external_tokens=n-1 if phase=="restore" else 0),
                             row("grant",ns=100),row("applied",ns=150,prompt_work=1 if phase=="restore" else n)]
            if phase in ("producer","restore"):
                direction = "store" if phase=="producer" else "load"
                events[phase].append(row("fs_completed",ns=25,keys=keys,direction=direction,job_identity=phase+":1",
                                     success=True,bytes=2048,transfer_seconds=.02,observed_elapsed_ns=25))
            if phase=="restore":
                events[phase].append(row("gpu_job_completed",ns=50,keys=keys,direction="load"))
        return expected,layout,output,events,files

    def test_deterministic_corpus_distinguishes_aligned_and_unaligned_and_dp_rank(self):
        _,layout,*_=self.fixture()
        cases = plan({0:layout,1:layout}, 4096)
        self.assertEqual(cases, plan({0:layout,1:layout},4096))
        self.assertEqual([p["rank"] for p in cases.values()], [0,0,1,1])
        self.assertEqual([len(p["tokens"]) for p in cases.values()], [129,161,129,161])
        self.assertEqual(len({p["tokens"][0] for p in cases.values()}),4)
        with self.assertRaisesRegex(ValueError,"different cache"):
            plan({0:layout,1:{**layout,"hash_tokens":64}},4096)

    def test_equal_hash_and_block_sizes_keep_checkpoint_inside_prefill(self):
        _, layout, *_ = self.fixture()
        block = 544  # Measured hybrid cache block size on T4.
        layout["hash_tokens"] = block
        for group in layout["groups"]:
            group["block"] = block
        cases = plan({0: layout, 1: layout}, 4096)
        for rank in (0, 1):
            aligned = cases[f"dp{rank}-aligned"]
            unaligned = cases[f"dp{rank}-unaligned"]
            self.assertEqual((len(aligned["tokens"]), aligned["max_tail"]), (545, 1))
            self.assertEqual((len(unaligned["tokens"]), unaligned["max_tail"]), (1087, 543))
            self.assertEqual(len(unaligned["tokens"]) // block * block, unaligned["boundary"])

    def test_new_variants_use_the_exact_baseline_corpus(self):
        cases = frozen_plan(150000, max_length=8192)
        self.assertEqual([len(case["tokens"]) for case in cases.values()], [545, 1087, 545, 1087])
        with self.assertRaisesRegex(ValueError, "unsupported"):
            frozen_plan(150000, max_length=1024)

    def continuation_fixture(self, variant):
        expected, layout, outputs, events, files = self.fixture()
        n = len(expected["tokens"])
        reuse = variant in ("B", "C")
        hit = n if variant == "C" else n - 1
        outputs["reference"]["tokens"][0] = 41
        outputs["producer"]["tokens"] = [41, 42]
        events["producer"].append({**events["producer"][3], "grant": 1, "frontier_before_grant": n})
        for phase in events:
            resumed = reuse and phase in ("restore", "empty")
            if phase in ("restore", "empty"):
                if resumed:
                    outputs[phase]["reused_y1"] = 41
                    outputs[phase]["tokens"] = outputs[phase]["tokens"][1:]
                    outputs[phase]["logprobs"] = outputs[phase]["logprobs"][1:]
                    events[phase][0]["prompt_tokens"] = n + 1
                else:
                    outputs[phase]["tokens"][0] = 41
            start = hit if phase == "restore" else 0
            count = n + int(resumed) - start
            events[phase][3].update(frontier_before_grant=start, grant=count)
            if phase == "restore":
                events[phase][1]["external_tokens"] = hit
                events[phase][2].update(frontier_before_grant=start, grant=count,
                                        scheduler_is_prefill_chunk=False, new_worker_request=True,
                                        scheduler_output_history_length=0)
                events[phase].append(dict(event="worker_input", request="restore-internal",
                                          rank=0, position=start, query_tokens=count, monotonic_ns=120,
                                          first_input_token=41, last_input_token=41,
                                          gdn={"gdn": {"prefill_tokens": 0, "decode_tokens": count}}))
        for key in events["producer"][4]["keys"]:
            events["producer"].append(dict(event="partial_store", request="producer-internal",
                                           key=key["hex"], group=key["group"], boundary=n))
        return expected, layout, outputs, events, files

    def test_continuation_matrix_separates_prompt_work_from_y1(self):
        for variant, replay in (("control", 1), ("A", 1), ("B", 1), ("C", 0)):
            with self.subTest(variant=variant):
                result = check_case("aligned", *self.continuation_fixture(variant), variant=variant)
                self.assertEqual(result["prompt_work"]["restore"], replay)
                self.assertFalse(result["native_request_continuation"])
                self.assertEqual(result["reused_y1"], 41 if variant in ("B", "C") else None)

    def test_zero_recompute_rejects_forged_boundary_or_wrong_worker_token(self):
        for mutate, error in (
            (lambda events: events["producer"][-1].update(boundary=128), "exact prompt-end state"),
            (lambda events: events["restore"][-1].update(last_input_token=777), "producer token"),
            (lambda events: events["restore"][1].update(external_tokens=128), "native hit"),
        ):
            expected, layout, outcomes, events, files = self.continuation_fixture("C")
            mutate(events)
            with self.assertRaisesRegex(ValueError, error):
                check_case("aligned", expected, layout, outcomes, events, files, variant="C")

    def test_archive_analysis_uses_selected_variant(self):
        expected, layout, outcomes, events, files = self.continuation_fixture("C")
        case = "dp0-aligned"
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            write(root / "store-after-producer.json", files)
            for phase, rows in events.items():
                (root / phase).mkdir()
                for record in rows:
                    stream_name = "worker-rank-0.jsonl" if record["event"] == "worker_input" else "rank-0.jsonl"
                    with (root / phase / stream_name).open("a") as stream:
                        stream.write(json.dumps(record) + "\n")
            result = analyze(root, {case: expected}, layout,
                             {phase: {case: row} for phase, row in outcomes.items()}, cases=[case], variant="C")
            self.assertEqual(result[case]["status"], "PASS", result)
            self.assertEqual(result[case]["variant"], "C")

    def test_strict_qualification_requires_lookup_acceptance_and_decode_work(self):
        expected, layout, outcomes, events, files = self.continuation_fixture("C")
        def call_check():
            return check_case("aligned", expected, layout, outcomes, events, files,
                              variant="C", strict_restore=True)

        with self.assertRaisesRegex(ValueError, "strict lookup acceptance"):
            call_check()
        events["restore"].append(dict(event="strict_lookup", request="restore-internal", rank=0,
                                      floor=129, decision="accept", local_tokens=0, native_external_tokens=129,
                                      native_async_load=True, monotonic_ns=35))
        with self.assertRaisesRegex(ValueError, "GDN decode execution"):
            call_check()
        events["restore"].append({**events["restore"][-2], "position": 130, "monotonic_ns": 160})
        self.assertEqual(call_check()["subsequent_gdn_decode_steps"], 1)

    def test_restore_has_file_to_gpu_chain_and_byte_jobs_are_counted_once(self):
        value = check_case("aligned", *self.fixture())
        self.assertEqual(value["external_tokens"],128)
        self.assertEqual(value["loaded_groups"],[0,1])
        self.assertEqual(value["fs_job_bytes"],2048)

    def test_positive_outputs_cannot_mask_missing_state_recompute_or_wrong_owner(self):
        mutations = (
            lambda ev: ev["restore"].pop(), # no GPU completion, even though decoded text matched
            lambda ev: ev["restore"][-1].update(keys=ev["restore"][-1]["keys"][:1]),
            lambda ev: ev["restore"][3].update(prompt_work=129),
            lambda ev: ev["restore"][0].update(rank=1),
            lambda ev: ev["restore"][-1].update(monotonic_ns=101),
            lambda ev: ev["restore"][-2].update(bytes=0),
            lambda ev: ev["empty"][1].update(external_tokens=128),
        )
        for mutate in mutations:
            with self.subTest(mutation=mutate.__code__.co_firstlineno):
                f = copy.deepcopy(self.fixture())
                mutate(f[3])
                with self.assertRaises(ValueError):
                    check_case("aligned", *f)

    def test_hybrid_checkpoint_file_hashes_observe_changed_contents(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp)/"group1.bin"
            path.write_bytes(b"verified state")
            before = store_inventory(Path(tmp))
            path.write_bytes(b"changed state!")
            after = store_inventory(Path(tmp))
            self.assertEqual(before[path.name]["bytes"], after[path.name]["bytes"])
            self.assertNotEqual(before[path.name]["sha256"],after[path.name]["sha256"])

    def test_inventory_preserves_actual_sm_and_driver(self):
        row = gpu_rows({"exit":0,"stdout":"GPU-x, Tesla T4, 7.5, 15360, 0, 580.178.04"})["GPU-x"]
        self.assertEqual(row["used_mib"],0)
        self.assertEqual(row["sm"],"7.5")

    def test_pip_required_only_when_installing(self):
        no_pip = {"exit": 1, "stdout": "", "stderr": "No module named pip"}
        gpus = {"exit": 0, "stdout": "\n".join(
            f"GPU-{rank}, Tesla T4, 7.5, 15360, 0, 580.178.04" for rank in range(2))}
        linux = SimpleNamespace(platform="linux", executable=sys.executable,
                                version_info=(3, 13), version="3.13")
        paths = Mock()
        paths.return_value.exists.return_value = True
        paths.return_value.is_dir.return_value = True
        paths.return_value.read_text.return_value = "MemAvailable: 29360128 kB\n"
        with tempfile.TemporaryDirectory() as temp, patch.multiple(
            runner, sys=linux, Path=paths, inventory=Mock(return_value=gpus),
            capture=Mock(return_value=no_pip), process_gpus=Mock(return_value={"exit": 0, "stdout": ""}),
        ), patch.object(runner.platform, "machine", return_value="x86_64"), patch.object(
            runner.shutil, "disk_usage", return_value=SimpleNamespace(free=20 * runner.GIB),
        ):
            evidence = Path(temp)
            self.assertEqual(len(runner.preflight(evidence, evidence, install=False)), 2)
            self.assertEqual(read(evidence / "environment.json")["pip"], no_pip)
            with self.assertRaisesRegex(ValueError, "base pip unavailable"):
                runner.preflight(evidence, evidence, install=True)

    def test_explicit_phase_timeout_is_applied_and_recorded(self):
        timeout = subprocess.TimeoutExpired("worker", 900)
        process = Mock(pid=1525)
        process.wait.side_effect = [timeout, -15]
        process.poll.side_effect = [None, -15, -15]
        with tempfile.TemporaryDirectory() as temp, patch.object(
            runner.subprocess, "Popen", return_value=process,
        ), patch.object(runner, "session_members", return_value={}), patch.object(
            runner, "check_released", return_value={"released": True},
        ), patch.object(runner.os, "killpg") as kill:
            evidence = Path(temp)
            with self.assertRaises(subprocess.TimeoutExpired):
                runner.launch(sys.executable, "reference", {}, evidence, {}, {}, timeout_seconds=900)
            kill.assert_called_once_with(process.pid, runner.signal.SIGTERM)
            self.assertEqual(process.wait.call_args_list, [call(timeout=900), call(timeout=5)])
            self.assertEqual(read(evidence / "reference/process.json")["timeout_seconds"], 900)
            self.assertTrue(read(evidence / "reference/teardown.json")["released"])


class WorkerIdentityTests(unittest.IsolatedAsyncioTestCase):
    async def test_queries_each_core_even_if_discovered_in_reverse_order(self):
        targets = [b"\x00\x00", b"\x01\x00"]
        utility = AsyncMock(side_effect=[[{"rank": 0}], [{"rank": 1}]])
        core = SimpleNamespace(core_engines=targets[::-1], _call_utility_async=utility)
        self.assertEqual(await worker_identities(core), [{"rank": 0}, {"rank": 1}])
        self.assertEqual([call.kwargs["engine"] for call in utility.await_args_list], targets)
        self.assertTrue(all(call.args == ("collective_rpc", "persistence_identity", 30, (), None)
                            for call in utility.await_args_list))

    async def test_rejects_wrong_or_missing_worker_receipt(self):
        for reply in ([], [{"rank": 0}], [{"rank": 1}, {"rank": 1}]):
            with self.subTest(reply=reply):
                core = SimpleNamespace(core_engines=[b"\x00\x00", b"\x01\x00"],
                                       _call_utility_async=AsyncMock(side_effect=[[{"rank": 0}], reply]))
                with self.assertRaisesRegex(ValueError, "DP EngineCore 1"):
                    await worker_identities(core)


@unittest.skipUnless(os.environ.get("VLLM_SOURCE_DIR"), "set VLLM_SOURCE_DIR to verify pinned native sources")
class SourceManifestTests(unittest.TestCase):
    def test_each_witness_byte_receipt_matches_pinned_native_git_blobs(self):
        root=Path(__file__).resolve().parents[1]
        manifest=read(root/"next_persistence/native_sources.json")
        self.assertEqual(manifest["revision"],VLLM_REVISION)
        self.assertGreaterEqual(len(manifest["files"]),16)
        for rel,digest in manifest["files"].items():
            native=subprocess.check_output(["git","show",VLLM_REVISION+":"+rel], cwd=os.environ["VLLM_SOURCE_DIR"])
            self.assertEqual(hashlib.sha256(native).hexdigest(),digest,rel)
            compile(native,rel,"exec")


if __name__ == "__main__":
    unittest.main()
