"""Validate the installed binary path, then materialize the small model once."""
import hashlib
import importlib
import importlib.metadata
import sys
import urllib.request
from pathlib import Path

from .contract import MODEL, MODEL_REVISION, VLLM_REVISION, read, require, write


def digest(path):
    with path.open("rb") as file:
        return hashlib.file_digest(file, "sha256").hexdigest()


def prepare(work, out, reduced):
    import torch
    import vllm

    require(vllm.__version__ == "0.31.0" and torch.__version__.split("+")[0] == "2.13.0"
            and torch.version.cuda == "13.0", "wheel/torch/CUDA runtime differs from pinned release")
    require(torch.cuda.device_count() == 2 and "sm_75" in torch.cuda.get_arch_list(),
            "installed torch lacks two visible SM75 GPUs")
    expected = read(Path(__file__).with_name("native_sources.json"))
    require(expected["revision"] == VLLM_REVISION, "native source manifest pin drift")
    package_root = Path(vllm.__file__).resolve().parent.parent
    actual = {name: digest(package_root / name) for name in expected["files"]}
    write(out / "installed-native-sources.json", {"expected_revision": VLLM_REVISION, "actual": actual,
                                                 "matches": actual == expected["files"]})
    require(actual == expected["files"], "installed native KV/EP/model Python sources differ from pinned revision")
    extensions = {}
    for module in ("vllm._C_stable_libtorch", "vllm._moe_C_stable_libtorch",
                   "vllm.third_party.flash_linear_attention.ops",
                   "vllm.v1.kv_offload.tiering.fs.manager"):
        loaded = importlib.import_module(module)
        if loaded.__file__:
            extensions[module] = {"file": loaded.__file__, "sha256": digest(Path(loaded.__file__))}
    checks = []
    for rank in range(2):
        device = torch.device("cuda", rank)
        require(torch.cuda.get_device_capability(device) == (7,5), "visible device differs from T4 inventory")
        with torch.cuda.device(device):
            x = torch.ones((4, 128), device=device, dtype=torch.float16)
            y = torch.empty((4,64), device=device, dtype=torch.float16)
            torch.ops._C.silu_and_mul(y, x)
            torch.cuda.synchronize(device)
            require(bool(torch.isfinite(y).all()), "native SM75 FP16 extension output is nonfinite")
        checks.append({"visible_index": rank, "gpu_uuid": str(torch.cuda.get_device_properties(device).uuid),
                       "operator": "_C.silu_and_mul", "dtype": str(y.dtype)})
    write(out / "runtime.json", {"vllm":vllm.__version__, "torch":torch.__version__, "cuda":torch.version.cuda,
                                  "extensions":extensions, "smoke":checks,
                                  "packages":sorted((d.metadata["Name"], d.version) for d in importlib.metadata.distributions())})
    metadata = read(out / "upstream-metadata.json")
    config = metadata["tiny_config"]
    model = work / "model"
    model.mkdir()
    if reduced:
        # Widen the tiny GEMM hidden dimension and keep two state kinds, sparse
        # routed plus shared experts, the exact Next class and native head dims.
        from transformers import AutoConfig, AutoModelForCausalLM
        torch.set_num_threads(2)
        torch.manual_seed(1525)
        torch.use_deterministic_algorithms(True)
        config.update(hidden_size=256, intermediate_size=256, moe_intermediate_size=128,
                      shared_expert_intermediate_size=128, head_dim=64, num_attention_heads=4,
                      num_key_value_heads=2, linear_num_key_heads=4, linear_num_value_heads=8,
                      vocab_size=4096, bos_token_id=1, eos_token_id=2, dtype="float16")
        architecture = dict(config)
        architecture.pop("model_type")
        hf = AutoConfig.for_model("qwen3_next", **architecture)
        engine = AutoModelForCausalLM.from_config(hf, trust_remote_code=False).half()
        engine.save_pretrained(model, safe_serialization=True)
    else:
        write(model / "config.json", config)
        spec = metadata["model_files"]["model.safetensors"]
        url = f"https://huggingface.co/{MODEL}/resolve/{MODEL_REVISION}/model.safetensors"
        count = 0
        with urllib.request.urlopen(url, timeout=40) as response, (model/"model.safetensors").open("xb") as handle:
            while data := response.read(1024*1024):
                count += len(data)
                require(count <= spec["size"], "weight download exceeds pinned metadata size")
                handle.write(data)
        require(count == spec["size"] and digest(model/"model.safetensors") == spec["lfs"]["sha256"],
                "tiny checkpoint differs from upstream identity")
    write(out/"model-identity.json", {"source": MODEL, "source_revision": MODEL_REVISION,
           "kind": "DETERMINISTIC_REDUCED" if reduced else "HUB_REVISION", "seed": 1525 if reduced else None,
           "files": {p.name: {"bytes":p.stat().st_size,"sha256":digest(p)} for p in model.iterdir() if p.is_file()},
           "config": read(model/"config.json")})


if __name__ == "__main__":
    prepare(Path(sys.argv[1]), Path(sys.argv[2]), "--reduced" in sys.argv[3:])
