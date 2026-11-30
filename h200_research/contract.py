"""Pure contracts; no torch, vLLM, cluster or model imports."""
from __future__ import annotations

import copy
import hashlib
import json
import math
import re
from pathlib import Path

VLLM_REVISION = "db9527a46873454610df6dbedf79a36d6bf1a7f6"
MODEL = "Qwen/Qwen3-Next-80B-A3B-Instruct-FP8"
MODEL_REVISION = "c5f5f263bdd5cc134092897864e8905d8fe7b928"
BASE_IMAGE = "vllm/vllm-openai@sha256:a4a4c0437bf7240089da5f08aa370c4aee17ae5290f7a3b468825ee26c4c3a6b"
SOURCE_PINS = {
    "vllm": VLLM_REVISION,
    "llm_d": "4722fa3984dd4ec5cdb264adc16afbd6194d549b",
    "benchmark": "dce3622d3af357ce528eebd5ae575c999cb8146b",
    "router": "3ee50d490cd99a5c7c1046b2171f4602e4c133b2",
    "deep_ep": "d4f41e4e93602a15e95f55f6ee8df8f1aaa0e4bb",
    "deep_gemm": "e1f418c2a4f20818221f6b0e578b4c2f634d4c3f",
    "nixl": "778edd1d1a50936b12c264879e12ef465e629002",
}
VERSIONS = {"vllm": "0.31.0", "torch": "2.13.0", "cuda_toolkit": "13.0.3",
            "nccl": "2.30.7", "nvshmem": "3.3.24", "nixl": "1.4.1"}
LABEL = "research.llm-d.ai/run"
GROUP_LABEL = "research.llm-d.ai/group"
DIGEST = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._:/-]*@sha256:[0-9a-f]{64}$")
DNS = re.compile(r"^[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?$")


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()


def digest(value):
    return hashlib.sha256(canonical(value)).hexdigest()


def read(path):
    return json.loads(Path(path).read_text())


def write(path, value):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    temp = path.with_suffix(path.suffix + ".tmp")
    temp.write_text(json.dumps(value, indent=2, allow_nan=False) + "\n")
    temp.replace(path)


def require(condition, message):
    if not condition:
        raise ValueError(message)


def groups(stage):
    require(stage in (1, 2), "stage must be 1 or 2")
    return ("p", "d1") if stage == 1 else ("p", "d1", "d2")


def validate_config(config, *, deployable=False):
    """Missing site/image inputs are reported; structural drift always fails."""
    require(config.get("schema") == "moe-h200-v1", "unknown configuration schema")
    require(DNS.fullmatch(config["run_id"]), "run_id must be a DNS label")
    require(DNS.fullmatch(config["namespace"]), "namespace must be a DNS label")
    selected = groups(config["stage"])
    require(config["model"] == {"repo": MODEL, "revision": MODEL_REVISION,
                                "precision": "fp8", "path": "/models/next-fp8"},
            "primary model/precision changed; BF16 needs a separate protocol")
    require(config["sources"] == SOURCE_PINS, "source pin drift")
    r = config["runtime"]
    require(r["tp"] == r["pp"] == 1 and r["dp"] == 2, "require TP1 PP1 DP2/EP2")
    for key in ("prefix_caching", "chunked_prefill", "async_scheduling", "eplb", "dbo_decode"):
        require(r[key] is True, f"natural reference requires {key}; do not disable for observation")
    require(r["redundant_experts"] == 0, "redundant expert budget is not qualified")
    require(r["moe_backend"] == "deep_gemm" and r["speculative"] is None,
            "unexpected kernel/speculation regime")
    require(0 < r["gpu_memory_utilization"] < 1, "invalid memory fraction")
    require(r["max_model_len"] > 0, "explicit bounded context required")
    require(config["observer"]["mode"] in ("reference", "diagnostic"), "invalid observer mode")
    require(config["observer"]["max_events"] > 0, "bounded observation required")
    capture = config["observer"].get("native_capture", {"enabled": False})
    require(isinstance(capture, dict) and isinstance(capture.get("enabled"), bool), "explicit native capture opt-in required")
    if capture["enabled"]:
        for name in ("sample_rows", "max_frames", "max_buffer_bytes", "start_forward"):
            require(isinstance(capture.get(name), int) and not isinstance(capture[name], bool) and capture[name] > 0,
                    "invalid bounded native capture " + name)
    require(config["safety"]["max_inflight"] > 0 and config["safety"]["max_requests"] > 0,
            "bounded client population required")
    require(config["safety"]["request_timeout_seconds"] > 0, "request timeout required")
    require(config["network"]["host_network"] is False and config["network"]["host_ipc"] is False,
            "host network/IPC are not authorized")
    require(config["gpu"]["resource"] == "nvidia.com/gpu" and config["gpu"]["mig"] is False,
            "full NVIDIA GPUs without MIG required")
    require(config["storage"]["model_mount_read_only"] is True, "serving model volume must be readonly")
    missing = []
    if config["namespace"].startswith("required-"):
        missing.append("namespace")
    for key in ("research", "sidecar", "epp", "benchmark"):
        value = config["images"].get(key)
        if not isinstance(value, str) or not DIGEST.fullmatch(value):
            missing.append("images." + key)
    for key in ("primary",) + (("secondary",) if config["stage"] == 2 else ()):
        if not config["nodes"].get(key):
            missing.append("nodes." + key)
    if config["stage"] == 2 and config["nodes"].get("primary") and config["nodes"].get("secondary"):
        require(config["nodes"]["primary"] != config["nodes"]["secondary"],
                "four-GPU nodes require a second node for stage 2")
    for key in ("model_claim", "model_manifest_sha256"):
        if not config["storage"].get(key):
            missing.append("storage." + key)
    if config["storage"].get("model_manifest_sha256"):
        require(re.fullmatch(r"[0-9a-f]{64}", config["storage"]["model_manifest_sha256"]),
                "invalid model manifest hash")
    if config["stage"] == 2 and config["storage"].get("access_mode") != "ReadWriteMany":
        missing.append("storage.access_mode=ReadWriteMany (or separately reviewed per-node storage)")
    for key in ("service_account", "scc_name", "gateway_class", "gateway_endpoint",
                "profiling_policy", "transport_qualification", "observation_secret"):
        if not config["site"].get(key):
            missing.append("site." + key)
    for key in ("cpu", "memory", "shm", "ephemeral_storage"):
        if not config["resources"].get(key):
            missing.append("resources." + key)
    for key in ("ucx_build_id", "image_build_receipt_sha256"):
        if not config["build"].get(key):
            missing.append("build." + key)
    if capture["enabled"] and not config["build"].get("native_patch_sha256"):
        missing.append("build.native_patch_sha256")
    if config["build"].get("native_patch_sha256"):
        require(re.fullmatch(r"[0-9a-f]{64}", config["build"]["native_patch_sha256"]),
                "invalid native patch hash")
    require(config["network"]["ucx_tls"] is None,
            "UCX_TLS is not guessed; qualify backend selection before overriding")
    if config["network"].get("rdma_resource"):
        require("/" in config["network"]["rdma_resource"], "RDMA extended resource must be qualified")
    if deployable:
        require(not missing, "unresolved inputs: " + ", ".join(missing))
    return {"status": "REVIEWABLE" if not missing else "NON_DEPLOYABLE",
            "missing": missing, "config_sha256": digest(config),
            "groups": list(selected), "requested_gpus": len(selected) * 2,
            "nodes_required": 1 if config["stage"] == 1 else 2,
            "node_granular_reservation_gpus": 4 if config["stage"] == 1 else 8,
            "physical_qualification": "NOT_EXECUTED"}


def serving_args(config, group):
    require(group in groups(config["stage"]), "unknown group")
    r = config["runtime"]
    p = group == "p"
    port = 8000 if p else 8200
    args = ["serve", config["model"]["path"], "--served-model-name", MODEL,
            "--port", str(port), "--data-parallel-multi-port-external-lb",
            "--data-parallel-supervisor-port", str(port + 8),
            "--tensor-parallel-size", "1", "--pipeline-parallel-size", "1",
            "--data-parallel-size", "2", "--data-parallel-size-local", "2",
            "--data-parallel-address", "127.0.0.1", "--data-parallel-rpc-port", "5555",
            "--enable-expert-parallel", "--moe-backend", "deep_gemm",
            "--all2all-backend", "deepep_high_throughput" if p else "deepep_low_latency",
            "--dtype", "bfloat16", "--max-model-len", str(r["max_model_len"]),
            "--gpu-memory-utilization", str(r["gpu_memory_utilization"]),
            "--enable-prefix-caching", "--enable-chunked-prefill", "--async-scheduling",
            "--enable-eplb", "--scheduler-cls", "h200_research.native.ObserverAsyncScheduler",
            "--worker-cls", "h200_research.native.ObserverWorker",
            "--kv-transfer-config", json.dumps({"kv_connector": "NixlConnector",
              "kv_role": "kv_producer" if p else "kv_consumer", "kv_load_failure_policy": "fail"})]
    if not p:
        args.append("--enable-dbo")
    for field, flag in (("max_num_seqs", "--max-num-seqs"),
                        ("max_num_batched_tokens", "--max-num-batched-tokens")):
        if r.get(field) is not None:
            require(isinstance(r[field], int) and r[field] > 0, "invalid scheduler bound")
            args.extend((flag, str(r[field])))
    return args


def validate_slo(slo):
    require(slo.get("schema") == "moe-slo-v1", "invalid SLO schema")
    require(slo.get("approved") in (True, False), "SLO approval must be explicit")
    require(slo.get("denominator") == "all_planned_offers", "unapproved denominator")
    for name in ("ttft_seconds", "mean_tpot_seconds"):
        value = slo.get(name)
        require(value is None or isinstance(value, (int, float)) and not isinstance(value, bool)
                and math.isfinite(value) and value > 0, "invalid SLO threshold")
    if slo["approved"]:
        require(all(slo.get(k) is not None for k in ("ttft_seconds", "mean_tpot_seconds")),
                "approved SLO must freeze both thresholds")
    return copy.deepcopy(slo)
