"""Separate overlays for the one-node, temporal filesystem experiment."""
import copy
import json
from pathlib import Path

from .contract import DNS, GROUP_LABEL, digest, require, validate_config, write
from .deployment import render


def render_temporal(config, phase, *, candidate=False, handoff=None):
    require(config["stage"] == 1 and phase in ("producer", "consumers"),
            "temporal deployment uses the one-node H200 template")
    base = validate_config(config)
    temporal = config["temporal"]
    require(not config["network"].get("network_attachments") and not config["network"].get("rdma_resource"),
            "this overlay uses single-node GPU fabric and local namespace networking")
    state_id = temporal.get("store_id")
    if state_id is not None:
        require(isinstance(state_id, str) and DNS.fullmatch(state_id), "invalid store_id")
    claim = temporal.get("state_claim")
    if claim is not None:
        require(isinstance(claim, str) and DNS.fullmatch(claim) and claim != config["storage"]["model_claim"],
                "a separate, writable state PVC is required")
    tier_bytes = temporal.get("cpu_tier_bytes_per_rank")
    if tier_bytes is not None:
        require(type(tier_bytes) is int and tier_bytes > 0, "positive per-rank CPU tier limit required")
    ignored = {"images.sidecar", "images.epp", "images.benchmark", "site.gateway_class",
               "site.gateway_endpoint", "site.transport_qualification", "build.ucx_build_id"}
    missing = [field for field in base["missing"] if field not in ignored]
    missing.extend("temporal." + field for field in ("state_claim", "store_id", "cpu_tier_bytes_per_rank")
                   if not temporal.get(field))
    if phase == "consumers" and not (handoff and handoff.get("schema") == "moe-temporal-handoff-v1"
                                    and handoff.get("config_sha256") == digest(config)
                                    and handoff.get("status") == "REVIEWED_RELEASE"):
        missing.append("reviewed producer store and physical GPU release handoff")
    require(candidate or not missing, "unresolved temporal inputs: " + ", ".join(missing))
    objects, _ = render(config, candidate=True)
    templates = {(o["kind"], o["metadata"]["labels"][GROUP_LABEL]): o for o in objects
                 if o["kind"] in ("StatefulSet", "Service") and GROUP_LABEL in o["metadata"]["labels"]}
    store = f"/persistent/{state_id or 'REQUIRED_STORE_ID'}"
    groups = ("p",) if phase == "producer" else ("d1", "d2")
    result = []
    for group in groups:
        source = "p" if group == "p" else "d1"
        sts = copy.deepcopy(templates["StatefulSet", source])
        svc = copy.deepcopy(templates["Service", source])
        name = f"{config['run_id']}-{group}"
        for obj in (sts, svc):
            obj["metadata"]["name"] = name
            obj["metadata"]["labels"][GROUP_LABEL] = group
            obj["metadata"]["labels"].pop("research.llm-d.ai/e0-discovery", None)
        sts["spec"]["serviceName"] = name
        sts["spec"]["selector"]["matchLabels"][GROUP_LABEL] = group
        svc["spec"]["selector"][GROUP_LABEL] = group
        tpl = sts["spec"]["template"]
        tpl["metadata"]["labels"][GROUP_LABEL] = group
        tpl["metadata"]["labels"].pop("research.llm-d.ai/e0-discovery", None)
        pod = tpl["spec"]
        pod.pop("schedulingGates", None)
        if missing:
            pod["schedulingGates"] = [{"name": "research.llm-d.ai/unresolved-inputs"}]
        server = pod["containers"][0]
        pod["containers"] = [server]
        transfer = {"kv_connector": "OffloadingConnector" if group == "p" else "StrictOffloadingConnector",
                    "kv_role": "kv_both", "kv_load_failure_policy": "fail",
                    "kv_connector_extra_config": {"spec_name": "TieringOffloadingSpec",
                        "cpu_bytes_to_use": tier_bytes, "blocks_per_chunk": 1, "offload_prompt_only": True,
                        "secondary_tiers": [{"type": "fs", "root_dir": store}]}}
        if group != "p":
            transfer["kv_connector_module_path"] = "next_persistence.strict_connector"
        args = server["args"]
        args[args.index("--kv-transfer-config") + 1] = json.dumps(transfer)
        args[args.index("--scheduler-cls") + 1] = "h200_research.temporal_native.TemporalScheduler"
        args[args.index("--worker-cls") + 1] = "h200_research.temporal_native.TemporalWorker"
        args.extend(["--prefix-match-unit", "1", "--mamba-cache-mode", "align",
                     "--enable-request-id-headers"])
        updates = {"MOE_RESEARCH_GROUP": group, "VLLM_USE_V2_MODEL_RUNNER": "0",
                   "PYTHONHASHSEED": "1525", "NEXT_PERSISTENCE_STAGE": "/evidence",
                   "NEXT_PERSISTENCE_VARIANT": "C", "NEXT_PERSISTENCE_STORE": store}
        server["env"] = [e for e in server["env"] if e["name"] not in updates
                         and not e["name"].startswith("VLLM_NIXL_")]
        server["env"].extend({"name": k, "value": v} for k, v in updates.items())
        server["volumeMounts"].append({"name": "state", "mountPath": "/persistent"})
        pod["volumes"].append({"name": "state", "persistentVolumeClaim": {"claimName": claim or "required-state-claim"}})
        for rank, port in enumerate(server["ports"]):
            svc["spec"]["ports"][rank].update(port=port["containerPort"], targetPort=port["containerPort"])
        result.extend((sts, svc))
    return result, {"status": "NON_DEPLOYABLE" if missing else "REVIEWABLE", "missing": missing,
                    "phase": phase, "groups": groups, "gpu_count": 2 * len(groups),
                    "config_sha256": digest(config), "physical_qualification": "NOT_EXECUTED"}


def write_temporal_overlay(config, phase, output, *, candidate=False, handoff=None):
    items, receipt = render_temporal(config, phase, candidate=candidate, handoff=handoff)
    root = Path(output)
    root.mkdir(parents=True, exist_ok=False)
    write(root / "stack.json", {"apiVersion": "v1", "kind": "List", "items": items})
    (root / "kustomization.yaml").write_text(
        "apiVersion: kustomize.config.k8s.io/v1beta1\nkind: Kustomization\nresources:\n  - stack.json\n")
    write(root / "RENDER_RECEIPT.json", receipt)
    return receipt
