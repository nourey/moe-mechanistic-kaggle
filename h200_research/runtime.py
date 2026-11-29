"""In-image qualification probe; never called by render/static commands."""
import importlib
import importlib.metadata
import json
import platform
import subprocess
from pathlib import Path

from .contract import VERSIONS, write


def probe(output):
    result = {"schema": "moe-runtime-probe-v1", "platform": platform.platform(),
              "machine": platform.machine(), "packages": {}, "checks": {}, "errors": []}
    for name in ("vllm", "torch", "triton", "nixl", "nixl-cu13", "nixl-cu12", "nvidia-nccl-cu13"):
        try:
            result["packages"][name] = importlib.metadata.version(name)
        except importlib.metadata.PackageNotFoundError:
            result["packages"][name] = None
    for name in ("torch", "vllm", "deep_ep", "deep_gemm", "nixl"):
        try:
            module = importlib.import_module(name)
            result["checks"][name + "_import"] = True
            if name == "deep_ep":
                result["checks"]["legacy_deep_ep_Buffer"] = hasattr(module, "Buffer")
        except Exception as error:
            result["checks"][name + "_import"] = False
            result["errors"].append({"component": name, "type": type(error).__name__, "message": str(error)})
    try:
        import torch
        result["torch_cuda"] = torch.version.cuda
        result["nccl"] = list(torch.cuda.nccl.version())
        result["cuda_available"] = torch.cuda.is_available()
    except Exception as error:
        result["errors"].append({"component": "cuda", "type": type(error).__name__, "message": str(error)})
    for name, cmd in {
        "nvidia-smi": ["nvidia-smi", "--query-gpu=uuid,name,memory.total,pci.bus_id,driver_version,mig.mode.current", "--format=csv,noheader,nounits"],
        "gpu_topology": ["nvidia-smi", "topo", "-m"], "ucx": ["ucx_info", "-v"],
        "cuda_compiler": ["nvcc", "--version"],
    }.items():
        try:
            completed = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
            result[name] = {"command": cmd, "exit_code": completed.returncode,
                            "stdout": completed.stdout, "stderr": completed.stderr}
        except (OSError, subprocess.TimeoutExpired) as error:
            result[name] = {"status": "UNAVAILABLE", "error": str(error)}
    result["checks"]["vllm_version"] = result["packages"]["vllm"] == VERSIONS["vllm"]
    result["checks"]["torch_version"] = (result["packages"]["torch"] or "").split("+")[0] == VERSIONS["torch"]
    nixl_version = next((result["packages"][k] for k in ("nixl", "nixl-cu13", "nixl-cu12") if result["packages"][k]), None)
    result["checks"]["nixl_version"] = nixl_version == VERSIONS["nixl"]
    result["checks"]["cuda_devices_available"] = result.get("cuda_available") is True
    result["status"] = "IMPORT_PROBE_PASS" if all(result["checks"].values()) and not result["errors"] else "BLOCKED"
    result["limitations"] = ["Imports are not kernel/EP/NIXL/model-serving qualification",
        "Exact UCX build/SBOM and image digest must be supplied independently",
        "No online dependency installation or fallback was attempted"]
    write(output, result)
    return result
