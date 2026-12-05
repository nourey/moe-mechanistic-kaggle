import copy
import hashlib
import os
import subprocess
import tempfile
import unittest
from pathlib import Path

from next_persistence.contract import VLLM_REVISION, check_case, plan, read
from next_persistence.run import gpu_rows, store_inventory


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
