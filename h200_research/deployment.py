"""Offline-only Kubernetes generation. No cluster mutation functions."""
from __future__ import annotations

import copy
import json
from pathlib import Path

from .contract import GROUP_LABEL, LABEL, digest, groups, serving_args, validate_config, write


def render(config, *, candidate=False):
    check = validate_config(config, deployable=not candidate)
    run, ns = config["run_id"], config["namespace"]
    objects = []
    def metadata(name, extra=None):
        return {"name": name, "namespace": ns, "labels": {LABEL: run, **(extra or {})}}
    security = {"runAsNonRoot": True, "allowPrivilegeEscalation": False,
                "capabilities": {"drop": ["ALL"], "add": ["IPC_LOCK"]},
                "seccompProfile": {"type": "RuntimeDefault"}}
    for group in groups(config["stage"]):
        name = f"{run}-{group}"
        labels = {LABEL: run, GROUP_LABEL: group, "llm-d.ai/role": "prefill" if group == "p" else "decode"}
        # D2 is intentionally not a member of the static E0 pool; no E1 selector-edit command exists.
        labels["research.llm-d.ai/e0-discovery"] = "true" if group != "d2" else "false"
        resources = {"nvidia.com/gpu": 2, "cpu": config["resources"]["cpu"] or "1",
                     "memory": config["resources"]["memory"] or "1Gi",
                     "ephemeral-storage": config["resources"]["ephemeral_storage"] or "1Gi"}
        if config["network"].get("rdma_resource"):
            resources[config["network"]["rdma_resource"]] = 1
        env = [{"name": k, "value": str(v)} for k, v in {
            "HOME": "/scratch/home", "HF_HOME": "/scratch/hf", "HF_HUB_OFFLINE": "1",
            "TRITON_CACHE_DIR": "/scratch/triton", "TORCHINDUCTOR_CACHE_DIR": "/scratch/inductor",
            "CUDA_CACHE_PATH": "/scratch/cuda", "VLLM_SSM_CONV_STATE_LAYOUT": "DS",
            "VLLM_USE_DEEP_GEMM": "1", "MOE_RESEARCH_GROUP": group,
            "MOE_RESEARCH_RUN": run, "MOE_RESEARCH_CONFIG_SHA256": digest(config),
            "MOE_RESEARCH_OUTPUT": "/evidence", "MOE_RESEARCH_MODE": config["observer"]["mode"],
            "MOE_RESEARCH_MAX_EVENTS": config["observer"]["max_events"],
            "MOE_RESEARCH_SAMPLE_EVERY": config["observer"]["sample_every_steps"],
            "VLLM_PLUGINS": "h200_observation",
        }.items()]
        if group != "p":
            env.append({"name": "VLLM_USE_V2_MODEL_RUNNER", "value": "0"})
        env += [{"name": "MOE_RESEARCH_POD_UID", "valueFrom": {"fieldRef": {"fieldPath": "metadata.uid"}}},
                {"name": "MOE_RESEARCH_POD_NAME", "valueFrom": {"fieldRef": {"fieldPath": "metadata.name"}}},
                {"name": "VLLM_NIXL_SIDE_CHANNEL_HOST", "valueFrom": {"fieldRef": {"fieldPath": "status.podIP"}}},
                {"name": "MOE_RESEARCH_CONTROL_TOKEN", "valueFrom": {"secretKeyRef": {
                    "name": config["site"].get("observation_secret") or "required-observation-secret", "key": "token"}}}]
        env.append({"name": "MOE_RESEARCH_NATIVE_CAPTURE", "value": json.dumps(
            config["observer"].get("native_capture", {"enabled": False}), sort_keys=True)})
        if config["build"].get("native_patch_sha256"):
            env.append({"name": "MOE_RESEARCH_NATIVE_PATCH_SHA256", "value": config["build"]["native_patch_sha256"]})
        mounts = [{"name": "model", "mountPath": "/models", "readOnly": True},
                  {"name": "scratch", "mountPath": "/scratch"},
                  {"name": "evidence", "mountPath": "/evidence"},
                  {"name": "shm", "mountPath": "/dev/shm"}]
        vllm = {"name": "vllm", "image": config["images"].get("research") or "REQUIRED_RESEARCH_IMAGE_DIGEST",
                "command": ["vllm"], "args": serving_args(config, group), "env": env,
                "resources": {"requests": resources, "limits": copy.deepcopy(resources)},
                "securityContext": security, "volumeMounts": mounts,
                "ports": [{"name": "engine0", "containerPort": 8000 if group == "p" else 8200},
                          {"name": "engine1", "containerPort": 8001 if group == "p" else 8201}],
                "startupProbe": {"httpGet": {"path": "/health", "port": 8000 if group == "p" else 8200},
                                 "periodSeconds": 10, "failureThreshold": 180},
                "readinessProbe": {"httpGet": {"path": "/health", "port": 8000 if group == "p" else 8200},
                                   "periodSeconds": 10}}
        containers = [vllm]
        if group != "p":
            containers.append({"name": "routing-proxy", "image": config["images"].get("sidecar") or "REQUIRED_SIDECAR_IMAGE_DIGEST",
                "args": ["--port=8000", "--model-server-port=8200", "--data-parallel-size=2",
                         "--kv-connector=nixlv2", "--prefill-max-retries=0"],
                "securityContext": {**security, "capabilities": {"drop": ["ALL"]}},
                "ports": [{"name": "rank0", "containerPort": 8000}, {"name": "rank1", "containerPort": 8001}],
                "resources": {"requests": {"cpu": "100m", "memory": "128Mi"},
                              "limits": {"cpu": "1", "memory": "512Mi"}}})
        node = config["nodes"].get("secondary" if group == "d2" else "primary")
        pod = {"serviceAccountName": config["site"].get("service_account") or "required-service-account",
               "hostNetwork": False, "hostPID": False, "hostIPC": False,
               "nodeSelector": {"kubernetes.io/hostname": node or "REQUIRED_H200_NODE"},
               "terminationGracePeriodSeconds": 120, "containers": containers,
               "volumes": [{"name": "model", "persistentVolumeClaim": {"claimName": config["storage"].get("model_claim") or "required-model-claim"}},
                           {"name": "scratch", "emptyDir": {}}, {"name": "evidence", "emptyDir": {}},
                           {"name": "shm", "emptyDir": {"medium": "Memory", "sizeLimit": config["resources"].get("shm") or "1Gi"}}]}
        if check["missing"]:
            pod["schedulingGates"] = [{"name": "research.llm-d.ai/unresolved-inputs"}]
        annotations = {"research.llm-d.ai/config-sha256": digest(config),
                       "research.llm-d.ai/qualification": "NOT_EXECUTED"}
        if config["network"].get("network_attachments"):
            annotations["k8s.v1.cni.cncf.io/networks"] = json.dumps(config["network"]["network_attachments"])
        objects.append({"apiVersion": "apps/v1", "kind": "StatefulSet", "metadata": metadata(name, labels),
            "spec": {"replicas": 1, "serviceName": name, "selector": {"matchLabels": {LABEL: run, GROUP_LABEL: group}},
                     "updateStrategy": {"type": "OnDelete"},
                     "template": {"metadata": {"labels": labels, "annotations": annotations}, "spec": pod}}})
        objects.append({"apiVersion": "v1", "kind": "Service", "metadata": metadata(name, labels),
            "spec": {"clusterIP": "None", "selector": {LABEL: run, GROUP_LABEL: group},
                     "ports": [{"name": "rank0", "port": 8000, "targetPort": 8000},
                               {"name": "rank1", "port": 8001, "targetPort": 8001}]}})
    objects.append({"apiVersion": "v1", "kind": "ConfigMap", "metadata": metadata(run + "-contract"),
                    "data": {"config.json": json.dumps(config, indent=2), "render-status.json": json.dumps(check)}})
    # Reuse the guide's ordinary P/D path for stage 1; this is NOT the prior
    # six-member eligibility authority. No D2 admission path is installed here.
    profile = {"apiVersion": "llm-d.ai/v1", "kind": "EndpointPickerConfig",
        "plugins": [{"type": "disagg-headers-handler"}, {"type": "always-disagg-pd-decider"},
                    {"type": "disagg-profile-handler", "parameters": {"stageOrder": "decode-first",
                         "profiles": {"prefill": "prefill", "decode": "decode"},
                         "deciders": {"prefill": "always-disagg-pd-decider"}}},
                    {"type": "prefill-filter"}, {"type": "decode-filter"},
                    {"type": "queue-scorer"}, {"type": "max-score-picker"}],
        "schedulingProfiles": [{"name": role, "plugins": [
            {"pluginRef": role + "-filter"}, {"pluginRef": "queue-scorer", "weight": 1},
            {"pluginRef": "max-score-picker"}]} for role in ("prefill", "decode")]}
    for declaration in profile["plugins"]:
        declaration["name"] = declaration["type"]
    objects.append({"apiVersion": "v1", "kind": "ConfigMap", "metadata": metadata(run + "-epp-config"),
                    "data": {"endpoint-picker.json": json.dumps(profile, indent=2)}})
    epp_labels = {LABEL: run, "research.llm-d.ai/component": "epp"}
    epp_pod = {"serviceAccountName": config["site"].get("service_account") or "required-service-account",
        "containers": [{"name": "epp", "image": config["images"].get("epp") or "REQUIRED_EPP_IMAGE_DIGEST",
            "args": ["--pool-name=" + run, "--pool-namespace=" + ns,
                     "--pool-group=inference.networking.k8s.io", "--config-file=/etc/epp/endpoint-picker.json"],
            "ports": [{"name": "ext-proc", "containerPort": 9002}],
            "securityContext": {**security, "capabilities": {"drop": ["ALL"]}},
            "resources": {"requests": {"cpu": "1", "memory": "512Mi"}, "limits": {"cpu": "2", "memory": "2Gi"}},
            "volumeMounts": [{"name": "config", "mountPath": "/etc/epp", "readOnly": True}]}],
        "volumes": [{"name": "config", "configMap": {"name": run + "-epp-config"}}]}
    if check["missing"]:
        epp_pod["schedulingGates"] = [{"name": "research.llm-d.ai/unresolved-inputs"}]
    objects.extend([
        {"apiVersion": "apps/v1", "kind": "Deployment", "metadata": metadata(run + "-epp", epp_labels),
         "spec": {"replicas": 1, "strategy": {"type": "Recreate"},
                  "selector": {"matchLabels": epp_labels}, "template": {"metadata": {"labels": epp_labels}, "spec": epp_pod}}},
        {"apiVersion": "v1", "kind": "Service", "metadata": metadata(run + "-epp"),
         "spec": {"selector": epp_labels, "ports": [{"name": "ext-proc", "port": 9002, "targetPort": 9002,
                                                       "appProtocol": "kubernetes.io/h2c"}]}},
        {"apiVersion": "inference.networking.k8s.io/v1", "kind": "InferencePool", "metadata": metadata(run),
         "spec": {"selector": {"matchLabels": {LABEL: run, "research.llm-d.ai/e0-discovery": "true"}},
                  "targetPorts": [{"number": 8000}, {"number": 8001}],
                  "endpointPickerRef": {"name": run + "-epp", "kind": "Service", "port": {"number": 9002}, "failureMode": "FailClose"}}},
        {"apiVersion": "gateway.networking.k8s.io/v1", "kind": "Gateway", "metadata": metadata(run),
         "spec": {"gatewayClassName": config["site"].get("gateway_class") or "required-gateway-class",
                  "listeners": [{"name": "http", "protocol": "HTTP", "port": 80}]}},
        {"apiVersion": "gateway.networking.k8s.io/v1", "kind": "HTTPRoute", "metadata": metadata(run),
         "spec": {"parentRefs": [{"name": run, "sectionName": "http"}], "rules": [{
             "matches": [{"path": {"type": "PathPrefix", "value": "/v1"}}],
             "backendRefs": [{"group": "inference.networking.k8s.io", "kind": "InferencePool", "name": run}]}]}},
    ])
    if config["site"].get("pod_monitor") is True:
        objects.append({"apiVersion": "monitoring.coreos.com/v1", "kind": "PodMonitor", "metadata": metadata(run),
            "spec": {"selector": {"matchLabels": {LABEL: run}, "matchExpressions": [{"key": GROUP_LABEL, "operator": "Exists"}]},
                     "podMetricsEndpoints": [{"port": "engine0", "path": "/metrics", "interval": "15s"},
                                             {"port": "engine1", "path": "/metrics", "interval": "15s"}]}})
    return objects, check


def write_overlay(config, output, *, candidate=False):
    objects, check = render(config, candidate=candidate)
    output = Path(output)
    output.mkdir(parents=True, exist_ok=True)
    # JSON is a YAML subset; Kustomize and kubectl consume the exact same resources.
    write(output / "stack.json", {"apiVersion": "v1", "kind": "List", "items": objects})
    (output / "kustomization.yaml").write_text("apiVersion: kustomize.config.k8s.io/v1beta1\nkind: Kustomization\nresources:\n  - stack.json\n")
    write(output / "RENDER_RECEIPT.json", check)
    return check
