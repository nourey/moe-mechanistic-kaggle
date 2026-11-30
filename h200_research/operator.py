"""Four-H200 operator workflow over the existing overlay, probes and replay."""
import argparse
import asyncio
import contextlib
import datetime as dt
import json
import os
import re
import shutil
import subprocess
import time
from pathlib import Path
from urllib.parse import urlsplit

from . import operator_archive
from .analysis import qualification, read_jsonl, summarize
from .contract import LABEL, digest, read, require, validate_config, validate_slo, write
from .deployment import write_overlay
from .metrics import sample
from .native_qualification import analyze_bundle
from .operations import cleanup_plan, collect, package
from .replay import completion_url, rank_pair_probe, replay
from .workload import freeze, validate

ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / "deploy/openshift/h200"
LIVE = ("preflight", "deploy", "qualify", "discover", "e0-a", "e0-b", "collect", "cleanup")
GPU_PHASES = ("deploy", "qualify", "discover", "e0-a", "e0-b")
PHYSICAL_CHECKS = (
    "request_correlated_completed_read", "actual_ep_kernel_dependency",
    "hybrid_state_continuation", "gateway_sidecar_path",
    "graph_dbo_routing_attribution", "eplb_and_shared_branch_coverage",
    "observer_perturbation_and_accounting",
)


def gpu_inventory(runtimes, minimum_driver):
    rows = []
    for runtime in runtimes:
        probe = runtime.get("nvidia-smi", {})
        require(probe.get("exit_code") == 0, "GPU inventory unavailable")
        inventory = [line.split(",") for line in probe["stdout"].splitlines() if line.strip()]
        require(len(inventory) == 2, "expected two visible GPUs in each serving Pod")
        for fields in inventory:
            uuid, name, memory, bus, driver, mig = (v.strip() for v in fields)
            require(uuid.startswith("GPU-") and "H200" in name and int(memory) > 0
                    and mig.lower().strip("[]") in ("disabled", "n/a", "not supported"),
                    "unexpected GPU SKU, UUID, memory or MIG mode")
            require(tuple(map(int, driver.split("."))) >= tuple(map(int, minimum_driver.split("."))),
                    "NVIDIA driver below pinned native runtime floor")
            rows.append({"uuid": uuid, "name": name, "memory_mib": int(memory),
                         "pci_bus_id": bus, "driver": driver, "mig": mig})
    require(len(rows) == len({r["uuid"] for r in rows}) == 4, "four distinct physical GPUs required")
    return rows


def utc():
    return dt.datetime.now(dt.timezone.utc)


def future(value, seconds=0):
    end = dt.datetime.fromisoformat(value.replace("Z", "+00:00"))
    require(end.tzinfo is not None and end > utc() + dt.timedelta(seconds=seconds),
            "approval or allocation expires before the bounded operation")


def files(root):
    return {p.relative_to(root).as_posix(): operator_archive.sha256(p)
            for p in sorted(root.rglob("*")) if p.is_file()}


def template():
    config = read(ASSETS / "config.example.json")
    config["build"]["native_patch_sha256"] = read(ASSETS / "image/patches/manifest.json")["patch_sha256"]
    config["safety"] = {name: None for name in config["safety"]}
    config["operator"] = {
        "oc_context": None, "api_server": None, "allocation_id": None, "allocation_expires_utc": None,
        "rollout_timeout_seconds": None, "metrics_interval_seconds": None, "drain_seconds": None,
        "phase_timeout_seconds": None,
        "qualification_rates": None, "qualification_plateau_seconds": None,
        "discovery_rates": None, "discovery_plateau_seconds": None,
        "slo": read(ASSETS / "slo.proposed.json"),
    }
    return config


def site_checks(config):
    require(config["stage"] == 1, "operator package is Stage 1 P+D1 only")
    require(all(type(v) is int and v > 0 for v in config["safety"].values()),
            "supply explicit positive integer runtime safety bounds")
    validate_config(config, deployable=True)
    completion_url(config["site"]["gateway_endpoint"])
    site = config["operator"]
    for key in ("oc_context", "api_server", "allocation_id", "allocation_expires_utc"):
        require(isinstance(site[key], str) and site[key].strip(), "missing operator." + key)
    api = urlsplit(site["api_server"])
    require(api.scheme == "https" and api.netloc and not api.username and not api.password
            and api.path in ("", "/") and not api.query and not api.fragment, "expected plain HTTPS API server")
    for key in ("rollout_timeout_seconds", "metrics_interval_seconds", "drain_seconds", "phase_timeout_seconds"):
        require(type(site[key]) is int and 0 < site[key] <= 3600, "invalid operator." + key)
    require(site["metrics_interval_seconds"] <= 300, "metrics interval exceeds native sampler window")
    require(site["phase_timeout_seconds"] > site["rollout_timeout_seconds"] + 5,
            "phase timeout must cover rollout and control commands")
    future(site["allocation_expires_utc"])
    validate_slo(site["slo"])
    require(config["observer"].get("native_capture", {}).get("enabled") is True,
            "physical observation requires the configured native capture substrate")


def provenance():
    revision = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip()
    paths = ("h200_research", "deploy/openshift/h200")
    dirty = subprocess.check_output(["git", "status", "--porcelain", "--untracked-files=all", "--", *paths],
                                    cwd=ROOT, text=True)
    require(not dirty, "commit or restore changes in the operator package before sealing a run")
    return revision


def init(args):
    config = read(args.site)
    site_checks(config)
    model, build, corpus = (read(p) for p in (args.model_manifest, args.build_receipt, args.corpus))
    require(operator_archive.sha256(args.model_manifest) == config["storage"]["model_manifest_sha256"]
            and model["repo"] == config["model"]["repo"] and model["revision"] == config["model"]["revision"]
            and model["files"], "model manifest does not match the site pin")
    require(operator_archive.sha256(args.build_receipt) == config["build"]["image_build_receipt_sha256"]
            and build.get("schema") == "h200-image-receipt-v1"
            and build["image_digest"] == config["images"]["research"].rsplit("@", 1)[-1]
            and build["native_patch_sha256"] == config["build"]["native_patch_sha256"]
            and build["runtime_lock_sha256"] == operator_archive.sha256(ASSETS / "runtime.lock.json")
            and build["native_manifest_sha256"] == operator_archive.sha256(ASSETS / "image/patches/manifest.json"),
            "image build receipt does not match the selected image, lock and patch")
    for path in sorted((ROOT / "h200_research").glob("*.py")):
        require(build["build_context_inputs"].get("h200_research/" + path.name) == operator_archive.sha256(path),
                "installed build context must match current plugin source: " + path.name)
    source = provenance()
    home = Path(args.workspace)
    require(not home.exists(), "workspace already exists")
    calendars = {}
    for phase in ("qualify", "discover"):
        key = "qualification" if phase == "qualify" else "discovery"
        calendars[phase] = calendar(config, corpus, phase, "pilot", config["operator"][key + "_rates"],
                                    config["operator"][key + "_plateau_seconds"])
    home.mkdir(parents=True, mode=0o700)
    write(home / "site.json", config)
    write(home / "corpus.json", corpus)
    write(home / "slo.json", config["operator"]["slo"])
    for name, path in (("MODEL_MANIFEST.json", args.model_manifest), ("IMAGE_BUILD_RECEIPT.json", args.build_receipt)):
        shutil.copyfile(path, home / name)
    for name, trace in calendars.items():
        write(home / "calendars" / (name + ".json"), trace)
    write_overlay(config, home / "overlay")
    shutil.copyfile(ASSETS / "runtime.lock.json", home / "RUNTIME_LOCK.json")
    shutil.copyfile(ASSETS / "image/patches/manifest.json", home / "NATIVE_PATCH_MANIFEST.json")
    # Store executable analysis/experiment source as review data, with no local Git metadata.
    for folder in ("h200_research", "deploy/openshift/h200"):
        for path in sorted((ROOT / folder).rglob("*")):
            if path.is_file() and "__pycache__" not in path.parts and not path.is_symlink():
                rel = path.relative_to(ROOT)
                if subprocess.run(["git", "ls-files", "--error-unmatch", str(rel)], cwd=ROOT,
                                  stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL).returncode == 0:
                    target = home / "source" / rel
                    target.parent.mkdir(parents=True, exist_ok=True)
                    shutil.copyfile(path, target)
    seal = {"git_commit": source, "config_sha256": digest(config), "inputs": files(home),
            "ownership": os.urandom(16).hex()}
    write(home / "RUN.json", seal)
    write(home / "STATE.json", {"phases": {}, "attempts": 0})
    return {"status": "SEALED", "run_sha256": digest(seal)}


def verify_model(target):
    root = Path(target)
    manifest = read(root / "MODEL_MANIFEST.json")
    config = template()
    require(manifest["repo"] == config["model"]["repo"] and manifest["revision"] == config["model"]["revision"],
            "model manifest provenance mismatch")
    expected = {row["name"]: row for row in manifest["files"]}
    require(len(expected) == len(manifest["files"]) and any(name.endswith(".safetensors") for name in expected),
            "model file index is incomplete or duplicated")
    for name, row in expected.items():
        require(name == Path(name).name and name not in ("", ".", ".."), "unexpected model file path")
        file = root / name
        require(file.is_file() and not file.is_symlink() and file.stat().st_size == row["bytes"]
                and operator_archive.sha256(file) == row["sha256"], "model file mismatch: " + name)
    staged = {p.name for p in root.glob("*.safetensors")}
    require(staged == {n for n in expected if n.endswith(".safetensors")}, "foreign or missing weight shard")
    return {"status": "MODEL_FILES_MATCH", "files": len(expected),
            "model_manifest_sha256": operator_archive.sha256(root / "MODEL_MANIFEST.json")}


def calendar(config, corpus, phase, mode, rates, seconds):
    require(isinstance(rates, list) and rates and isinstance(seconds, (int, float)),
            "provide explicit offered-rate list and plateau seconds")
    require(len(rates) * seconds + config["safety"]["followup_seconds"] <= 300,
            "episode including follow-up exceeds 300-second metrics window")
    trace = freeze(corpus, mode, rates, seconds, max_requests=config["safety"]["max_requests"])
    for offer in trace["arrivals"]:
        offer["request_id"] = config["run_id"] + "-" + phase + "-" + offer["request_id"]
        require(len(offer["prompt_ids"]) + offer["max_tokens"] <= config["runtime"]["max_model_len"],
                "calendar exceeds serving context bound")
    trace["sha256"] = digest({k: v for k, v in trace.items() if k != "sha256"})
    if phase == "qualify":
        require(len(trace["arrivals"]) <= 128 and trace["duration_ns"] <= 120 * 10**9,
                "native observation qualification bounds exceeded")
    return trace


def checkpoint(root, phase, trace_path=None):
    root = Path(root)
    seal, state = read(root / "RUN.json"), read(root / "STATE.json")
    for name, fingerprint in seal["inputs"].items():
        require(operator_archive.sha256(root / name) == fingerprint, "sealed input changed: " + name)
    value = {"schema": "h200-operator-checkpoint-v1", "phase": phase, "run_sha256": digest(seal)}
    if phase in ("e0-a", "e0-b"):
        require(trace_path, "E0 requires an exact independently reviewed calendar")
        trace = validate(read(trace_path))
        periods = trace["periods"]
        require(periods, "empty E0 calendar")
        seconds = (periods[0]["end_offset_ns"] - periods[0]["start_offset_ns"]) / 1e9
        rebuilt = calendar(read(root / "site.json"), read(root / "corpus.json"), phase, phase.upper(),
                           [p["offered_rps"] for p in periods], seconds)
        require(trace == rebuilt, "E0 calendar differs from exact frozen corpus replay")
        value["trace_sha256"] = trace["sha256"]
    for prev in ("preflight", "deploy", "qualify", "discover", "e0-a", "e0-b"):
        if prev == phase:
            break
        entry = state["phases"].get(prev)
        if entry:
            value[prev] = {"status": entry["status"], "attempt": entry["attempt"]}
            if entry["status"] == "COMPLETE" and prev in GPU_PHASES:
                value[prev]["evidence"] = digest(files(root / "attempts" / entry["attempt"]))
    if phase == "cleanup":
        ledger = root / "OBJECTS.json"
        if ledger.exists():
            value["deployment_inventory_sha256"] = operator_archive.sha256(ledger)
    if phase in ("collect", "cleanup"):
        value["deployment_status"] = state["phases"].get("deploy")
    return value


def approval(path, expected, status=None):
    require(path, "explicit owner/administrator approval file required")
    receipt = read(path)
    require(receipt.get("approved") is True and receipt.get("checkpoint") == expected
            and isinstance(receipt.get("reviewer"), str) and receipt["reviewer"].strip()
            and isinstance(receipt.get("expires_utc"), str), "missing or mismatched approval")
    future(receipt["expires_utc"])
    if status:
        require(receipt.get("qualification") == status and set(receipt.get("mechanisms", {})) == set(PHYSICAL_CHECKS)
                and all(isinstance(x, str) and x.strip() for x in receipt["mechanisms"].values()),
                "reviewed FULL_PASS and explicit evidence references for every physical check required")
    if expected["phase"] in ("e0-a", "e0-b"):
        require(isinstance(receipt.get("workload_review"), str) and receipt["workload_review"].strip(),
                "record pilot rationale, prehistory, warmup and observation scope in workload_review")
    return receipt


class Session:
    def __init__(self, root, work, config, seal):
        self.root, self.work, self.config, self.seal = root, work, config, seal
        self.site = config["operator"]
        self.count = 0
        self.deadline = None
        self.prefix = ["oc", "--context", self.site["oc_context"], "--namespace", config["namespace"]]

    def command(self, args, *, data=None, timeout=120, optional=False):
        self.count += 1
        argv = self.prefix + args
        start = utc().isoformat()
        try:
            if self.deadline is not None:
                remaining = self.deadline - time.monotonic()
                require(remaining > 0, "reviewed phase deadline elapsed")
                timeout = min(timeout, remaining)
            done = subprocess.run(argv, input=data, capture_output=True, text=True, timeout=timeout)
            result = {"argv": argv, "start_utc": start, "end_utc": utc().isoformat(), "exit": done.returncode,
                      "stdout": done.stdout, "stderr": done.stderr}
        except (OSError, subprocess.TimeoutExpired) as error:
            def decoded(value):
                return value.decode(errors="replace") if isinstance(value, bytes) else value
            result = {"argv": argv, "start_utc": start, "exit": None, "error": str(error),
                      "stdout": decoded(getattr(error, "stdout", None)),
                      "stderr": decoded(getattr(error, "stderr", None))}
        write(self.work / "commands" / f"{self.count:04d}.json", result)
        require(optional or result["exit"] == 0, "OpenShift command failed; see command receipt")
        return result

    def bind_context(self):
        result = self.command(["config", "view", "--minify", "-o", "jsonpath={.clusters[0].cluster.server}"])
        require(result["stdout"].strip().rstrip("/") == self.site["api_server"].rstrip("/"),
                "selected context does not match reviewed API server")
        self.prefix += ["--server", self.site["api_server"]]

    def async_run(self, operation):
        async def bounded():
            if self.deadline is None:
                return await operation()
            remaining = self.deadline - time.monotonic()
            require(remaining > 0, "reviewed phase deadline elapsed")
            return await asyncio.wait_for(operation(), timeout=remaining)
        return asyncio.run(bounded())

    def intended(self):
        objects = read(self.root / "overlay/stack.json")["items"]
        owner = "research.llm-d.ai/operator-owner"
        for obj in objects:
            obj["metadata"].setdefault("annotations", {})[owner] = self.seal["ownership"]
            if obj["kind"] in ("Deployment", "StatefulSet"):
                obj["spec"]["template"]["metadata"]["labels"][owner] = self.seal["ownership"]
            elif obj["kind"] == "InferencePool":
                obj["spec"]["selector"]["matchLabels"][owner] = self.seal["ownership"]
            elif obj["kind"] == "Service":
                obj["spec"]["selector"][owner] = self.seal["ownership"]
            elif obj["kind"] == "PodMonitor":
                obj["spec"]["selector"]["matchLabels"][owner] = self.seal["ownership"]
        return objects

    @staticmethod
    def ref(obj):
        kind = obj["kind"].lower()
        api = obj["apiVersion"]
        return kind + ("." + api.split("/")[0] if "/" in api else "") + "/" + obj["metadata"]["name"]

    def preflight(self):
        import importlib.util
        require(importlib.util.find_spec("httpx"), "install the operator HTTP dependency before deployment")
        require(os.environ.get("MOE_RESEARCH_CONTROL_TOKEN"), "observation credential is missing from operator environment")
        self.command(["version", "-o", "json"])
        self.command(["whoami"])
        self.command(["get", "serviceaccount", self.config["site"]["service_account"], "-o", "name"])
        pvc = json.loads(self.command(["get", "pvc", self.config["storage"]["model_claim"], "-o", "json"])["stdout"])
        require(pvc["status"]["phase"] == "Bound", "model PVC must be bound")
        node = json.loads(self.command(["get", "node", self.config["nodes"]["primary"], "-o", "json"])["stdout"])
        require(int(node["status"]["allocatable"].get("nvidia.com/gpu", 0)) >= 4
                and not node["spec"].get("unschedulable", False)
                and any(c["type"] == "Ready" and c["status"] == "True" for c in node["status"]["conditions"]),
                "selected node is not ready with at least four allocatable full GPU resources")
        gateway = json.loads(self.command(["get", "gatewayclass", self.config["site"]["gateway_class"], "-o", "json"])["stdout"])
        require(any(c["type"] == "Accepted" and c["status"] == "True" for c in gateway["status"]["conditions"]),
                "GatewayClass is not accepted")
        verbs = [("get", "pods"), ("list", "pods"), ("get", "pods/log"), ("create", "pods/exec"),
                 ("list", "events"), ("watch", "statefulsets.apps"), ("watch", "deployments.apps"),
                 ("create", "pods"), ("get", "replicasets.apps")]
        for obj in self.intended():
            path = cleanup_plan(self.config, [{**obj, "metadata": {**obj["metadata"], "uid": "dry-run"}}])[0]["url"]
            resource = path.split("/")[-2]
            if "/" in obj["apiVersion"]:
                resource += "." + obj["apiVersion"].split("/")[0]
            verbs.extend((verb, resource) for verb in ("create", "get", "delete"))
        for verb, resource in sorted(set(verbs)):
            reply = self.command(["auth", "can-i", verb, resource])
            require(reply["stdout"].strip() == "yes", "permission absent: " + verb + " " + resource)
        for obj in self.intended():
            require(not self.get(obj), "object name already occupied: " + self.ref(obj))
            self.command(["create", "--dry-run=server", "-f", "-", "-o", "name"], data=json.dumps(obj))
            if obj["kind"] in ("StatefulSet", "Deployment"):
                pod = obj["spec"]["template"]
                admission = {"apiVersion": "v1", "kind": "Pod", "spec": pod["spec"],
                             "metadata": {"name": obj["metadata"]["name"] + "-admission-probe",
                                          "namespace": self.config["namespace"], **pod["metadata"]}}
                self.command(["create", "--dry-run=server", "-f", "-", "-o", "name"], data=json.dumps(admission))
        return {"status": "PREFLIGHT_PASS", "limits": "Node allocatable is not free GPU inventory, SKU, transport or reserved capacity"}

    def get(self, obj):
        reply = self.command(["get", self.ref(obj), "--ignore-not-found", "-o", "json"])
        return json.loads(reply["stdout"]) if reply["stdout"].strip() else None

    def own(self, wanted, found):
        meta = found["metadata"]
        require(meta["name"] == wanted["metadata"]["name"] and meta["namespace"] == self.config["namespace"]
                and meta["labels"].get(LABEL) == self.config["run_id"]
                and meta.get("annotations", {}).get("research.llm-d.ai/operator-owner") == self.seal["ownership"]
                and meta["uid"], "refuse an object without exact run ownership")
        return meta["uid"]

    def deploy(self):
        ledger = self.root / "OBJECTS.json"
        require(not ledger.exists(), "deployment already attempted; use cleanup and a new run identity")
        objects = self.intended()
        for obj in objects:
            require(not self.get(obj), "object name already occupied: " + self.ref(obj))
        saved = {}
        write(ledger, saved)
        for obj in objects:
            # Save intent before the API call so a lost create response can be recovered.
            saved[self.ref(obj)] = {"object": obj, "uid": None}
            write(ledger, saved)
            found = json.loads(self.command(["create", "-f", "-", "-o", "json"], data=json.dumps(obj))["stdout"])
            saved[self.ref(obj)]["uid"] = self.own(obj, found)
            write(ledger, saved)
        # A single elapsed deadline covers all three rollouts.
        deadline = time.monotonic() + self.site["rollout_timeout_seconds"]
        for obj in objects:
            if obj["kind"] in ("Deployment", "StatefulSet"):
                left = max(1, int(deadline - time.monotonic()))
                self.command(["rollout", "status", self.ref(obj), f"--timeout={left}s"], timeout=left + 5)
        pods, endpoints = self.serving()
        return {"status": "ROLLOUT_COMPLETE", "pods": pods, "endpoints": endpoints,
                "object_fingerprints": self.deployed_objects(saved)}

    def deployed_objects(self, ledger):
        fingerprints = {}
        for key, entry in ledger.items():
            actual = self.get(entry["object"])
            require(actual and self.own(entry["object"], actual) == entry["uid"], "deployed object replaced or missing")
            fingerprints[key] = digest({k: actual[k] for k in ("spec", "data", "immutable") if k in actual})
        return fingerprints

    def serving(self):
        run = self.config["run_id"]
        owner_key = "research.llm-d.ai/operator-owner"
        selector = LABEL + "=" + run + "," + owner_key + "=" + self.seal["ownership"]
        listing = json.loads(self.command(["get", "pods", "-l", selector, "-o", "json"])["stdout"])
        rows, endpoints = {}, {}
        ledger = read(self.root / "OBJECTS.json")
        for pod in listing["items"]:
            meta, status = pod["metadata"], pod["status"]
            require(meta["namespace"] == self.config["namespace"] and meta["labels"].get(LABEL) == run
                    and meta["labels"].get(owner_key) == self.seal["ownership"], "foreign Pod in owned listing")
            group = meta["labels"].get("research.llm-d.ai/group")
            if meta["labels"].get("research.llm-d.ai/component") == "epp":
                group = "epp"
            if group == "epp":
                ref, = [x for x in meta["ownerReferences"] if x.get("controller") and x["kind"] == "ReplicaSet"]
                replica = json.loads(self.command(["get", "replicaset", ref["name"], "-o", "json"])["stdout"])
                expected = ledger["deployment.apps/" + run + "-epp"]["uid"]
                require(replica["metadata"]["uid"] == ref["uid"] and any(
                    x.get("controller") and x["uid"] == expected for x in replica["metadata"]["ownerReferences"]),
                    "unexpected EPP controller incarnation")
                owners = meta["ownerReferences"]
                controller = ref["uid"]
            else:
                require(group in ("p", "d1"), "unexpected owned Pod")
                owners = meta["ownerReferences"]
                controller = ledger["statefulset.apps/" + run + "-" + group]["uid"]
            require(group not in rows and meta["namespace"] == self.config["namespace"]
                    and any(x.get("controller") and x["uid"] == controller for x in owners)
                    and (group == "epp" or pod["spec"]["nodeName"] == self.config["nodes"]["primary"])
                    and pod["spec"]["serviceAccountName"] == self.config["site"]["service_account"]
                    and (group == "epp" or meta.get("annotations", {}).get("openshift.io/scc") == self.config["site"]["scc_name"])
                    and not meta.get("deletionTimestamp")
                    and any(c["type"] == "Ready" and c["status"] == "True" for c in status.get("conditions", []))
                    and all(x.get("restartCount") == 0 for x in status["containerStatuses"]),
                    "unexpected serving member, restart, placement or controller incarnation")
            statuses = {x["name"]: x for x in status["containerStatuses"]}
            expected_images = ({"epp": self.config["images"]["epp"]} if group == "epp" else
                               {"vllm": self.config["images"]["research"]})
            if group == "d1":
                expected_images["routing-proxy"] = self.config["images"]["sidecar"]
            for name, image in expected_images.items():
                require(statuses[name]["imageID"].rsplit("@", 1)[-1] == image.rsplit("@", 1)[-1],
                        "runtime did not report the exact pinned image manifest digest")
            import ipaddress
            ip = ipaddress.ip_address(status["podIP"])
            host = "[" + str(ip) + "]" if ip.version == 6 else str(ip)
            port = 8000 if group == "p" else 8200
            if group != "epp":
                endpoints[group] = [f"http://{host}:{port+i}" for i in (0, 1)]
            rows[group] = {"name": meta["name"], "uid": meta["uid"], "pod_ip": str(ip),
                           "scc": meta.get("annotations", {}).get("openshift.io/scc"),
                           "container_ids": {k: v["containerID"] for k, v in statuses.items()}}
        require(set(rows) == {"p", "d1", "epp"} and rows["p"]["pod_ip"] != rows["d1"]["pod_ip"],
                "exact P+D1/EPP Pod identities required")
        return rows, endpoints

    def before_traffic(self):
        pods, endpoints = self.serving()
        state = read(self.root / "STATE.json")
        deployed = read(self.root / "attempts" / state["phases"]["deploy"]["attempt"] / "RESULT.json")
        require(pods == deployed["pods"] and endpoints == deployed["endpoints"], "serving incarnation changed since deployment")
        ledger = read(self.root / "OBJECTS.json")
        require(self.deployed_objects(ledger) == deployed["object_fingerprints"], "deployed configuration drift")
        for kind, conditions in (("gateway", {"Accepted", "Programmed"}), ("httproute", {"Accepted", "ResolvedRefs"})):
            key = kind + ".gateway.networking.k8s.io/" + self.config["run_id"]
            entry = ledger[key]
            actual = self.get(entry["object"])
            require(actual and self.own(entry["object"], actual) == entry["uid"], "gateway or route incarnation changed")
            status = actual.get("status", {})
            if kind == "httproute":
                parents = [p for p in status.get("parents", [])
                           if p["parentRef"]["name"] == self.config["run_id"]]
                require(len(parents) == 1, "ambiguous or absent HTTPRoute parent status")
                status = parents[0]
            require(conditions <= {x["type"] for x in status.get("conditions", []) if x["status"] == "True"
                    and x.get("observedGeneration") == actual["metadata"]["generation"]},
                    "Gateway/HTTPRoute is not accepted and current")
        return pods, endpoints

    async def observation_flush(self, endpoints):
        import httpx
        credential = os.environ.get("MOE_RESEARCH_CONTROL_TOKEN")
        require(credential, "observation credential missing")
        receipts = []
        async with httpx.AsyncClient(timeout=35, trust_env=False) as client:
            for group, ranks in endpoints.items():
                for rank, endpoint in enumerate(ranks):
                    row = {"group": group, "rank": rank, "endpoint": endpoint, "start_utc": utc().isoformat()}
                    try:
                        response = await client.post(endpoint + "/research/observations/flush",
                            headers={"Authorization": "Bearer " + credential}, json={})
                        response.raise_for_status()
                        row["receipt"] = response.json()
                    except Exception as error:
                        row["error"] = str(error)
                    receipts.append(row)
        write(self.work / "FLUSH.json", receipts)

    def snapshot(self, endpoints=None):
        # Collection failure must leave both the preceding workload and partial logs intact.
        if endpoints:
            self.async_run(lambda: self.observation_flush(endpoints))
        for entry in read(self.root / "OBJECTS.json").values():
            obj = entry["object"]
            self.command(["get", "events", "--field-selector",
                          "involvedObject.name=" + obj["metadata"]["name"], "-o", "json"],
                         timeout=10, optional=True)
        return collect(self.config, self.work / "collection", execute=self.snapshot_command,
                       ownership=self.seal["ownership"])

    def snapshot_command(self, argv, *, timeout=120):
        require(argv[:1] == ["oc"], "wrong collection transport")
        return self.command(argv[1:], timeout=timeout)["stdout"]

    def qualify(self):
        pods, endpoints = self.before_traffic()
        runtimes, pairs = [], []
        for group in endpoints:
            pod = pods[group]
            name = pod["name"]
            manifest = self.command(["exec", name, "-c", "vllm", "--", "sha256sum",
                                     "/models/next-fp8/MODEL_MANIFEST.json"])["stdout"]
            require(manifest.split()[0] == self.config["storage"]["model_manifest_sha256"],
                    "mounted model manifest differs from staged receipt")
            self.command(["exec", name, "-c", "vllm", "--", "python", "-m", "h200_research", "runtime-probe",
                          "--output", "/evidence/operator-runtime.json"], timeout=120)
            result = self.command(["exec", name, "-c", "vllm", "--", "cat", "/evidence/operator-runtime.json"])
            runtimes.append(json.loads(result["stdout"]))
            write(self.work / "runtime.json", runtimes)
        require(all(r.get("status") == "IMPORT_PROBE_PASS" for r in runtimes), "pinned runtime probe failed")
        require(all(r.get("nvidia-smi", {}).get("exit_code") == 0
                    and r.get("gpu_topology", {}).get("exit_code") == 0 for r in runtimes),
                "GPU inventory or topology evidence unavailable")
        lock = read(self.root / "RUNTIME_LOCK.json")
        write(self.work / "GPU_INVENTORY.json", gpu_inventory(runtimes, lock["minimum_driver_for_native_cuda_13_0_3"]))
        # Prevent auth-bearing rank-pair tests until both private ranks are reachable.
        async def readiness():
            import httpx
            async with httpx.AsyncClient(timeout=15, trust_env=False) as client:
                for ranks in endpoints.values():
                    for endpoint in ranks:
                        response = await client.get(endpoint + "/health")
                        response.raise_for_status()
        self.async_run(readiness)
        async def probe():
            for p in (0, 1):
                for d in (0, 1):
                    ident = f"{self.config['run_id']}-qualify-p{p}-d{d}"
                    row = {"prefill_rank": p, "decode_group": "d1", "decode_rank": d, "request_id": ident}
                    pairs.append(row)
                    try:
                        row.update(await rank_pair_probe(endpoints["p"][p], endpoints["d1"][d],
                                   read(self.root / "corpus.json")["rows"][0]["prompt_ids"], ident))
                    except Exception as error:
                        row["error"] = str(error)
                        raise
                    finally:
                        write(self.work / "pairs.json", pairs)
        self.async_run(probe)
        analysis = self.episode(read(self.root / "calendars/qualify.json"), endpoints, pods)
        require(analysis["normal"] == analysis["planned"], "qualification Gateway episode has abnormal terminals")
        return {"status": "MECHANISMS_REQUIRE_REVIEW", "analysis": analysis}

    def episode(self, trace, endpoints, pods):
        interval = self.site["metrics_interval_seconds"]
        duration = max(interval, trace["duration_ns"] / 1e9 + self.config["safety"]["followup_seconds"])
        write(self.work / "workload.json", trace)
        write(self.work / "endpoints.json", endpoints)
        async def run():
            capture = asyncio.create_task(sample(endpoints, self.work / "rank-metrics", duration, interval))
            try:
                return await replay(self.config, trace, self.work / "episode")
            finally:
                try:
                    await capture
                except asyncio.CancelledError:
                    capture.cancel()
                    raise
        # A bounded native GPU metrics sample per group shares the workload interval.
        # Commands reserve distinct log indices before starting the two subprocesses.
        import concurrent.futures
        gpu_count = max(1, int(duration / interval))
        with concurrent.futures.ThreadPoolExecutor(max_workers=2) as pool:
            handles = []
            for group in endpoints:
                pod = pods[group]
                # Popen uses only fixed arguments and propagates no auth headers to logs.
                args = self.prefix + ["exec", pod["name"], "-c", "vllm", "--", "nvidia-smi", "dmon",
                                      "-d", str(interval), "-c", str(gpu_count)]
                def gpu(argv=args, group=group):
                    path = self.work / ("gpu-" + group + ".json")
                    begin = utc().isoformat()
                    try:
                        left = self.deadline - time.monotonic() if self.deadline is not None else duration + 30
                        if left <= 0:
                            raise subprocess.TimeoutExpired(argv, 0)
                        proc = subprocess.run(argv, capture_output=True, text=True, timeout=min(duration + 30, left))
                        receipt = {"exit": proc.returncode, "stdout": proc.stdout, "stderr": proc.stderr}
                    except (OSError, subprocess.TimeoutExpired) as error:
                        receipt = {"exit": None, "error": str(error)}
                        for key in ("stdout", "stderr"):
                            val = getattr(error, key, None)
                            receipt[key] = val.decode(errors="replace") if isinstance(val, bytes) else val
                    write(path, {"argv": argv, "started_utc": begin, "finished_utc": utc().isoformat(), **receipt})
                handles.append(pool.submit(gpu))
            events = self.async_run(run)
            for item in handles:
                item.result()
        report = summarize(trace, events, read(self.root / "slo.json"))
        # Cohort counts and wall-window completion counts answer different questions.
        terminals = [e for e in events if e["event"] == "terminal"]
        submitted = [e for e in events if e["event"] == "submitted"]
        base = read(self.work / "episode/CLIENT_RECEIPT.json")["start_monotonic_ns"]
        report["plateaus"] = []
        for p in trace["periods"]:
            lo, hi = (base + p[k] for k in ("start_offset_ns", "end_offset_ns"))
            ids = {e["request_id"] for e in trace["arrivals"] if e["phase"] == p["name"]}
            completed = sum(lo <= e["monotonic_ns"] < hi and e["status"] == "NORMAL" for e in terminals)
            report["plateaus"].append({**p, "planned": len(ids),
                "cohort_submitted": sum(e["request_id"] in ids for e in submitted),
                "normal_terminals_in_window": completed,
                "normal_completions_per_second": completed * 1e9 / (hi - lo),
                "terminal_status_by_request": {e["request_id"]: e["status"] for e in terminals if e["request_id"] in ids}})
        write(self.work / "ANALYSIS.json", report)
        require(report["accounting"] == "PASS" and not report["client_invalid"], "invalid workload accounting or client cap")
        require(not any(e["status"] == "ERROR" for e in terminals), "request error during workload; review raw terminal ledger")
        coverage = set()
        for record in read(self.work / "rank-metrics/METRICS_FETCHES.json")["rows"]:
            if record.get("payload"):
                coverage.add((record["group"], record["rank"]))
        require(coverage == {(g, rank) for g in endpoints for rank in (0, 1)}, "missing rank-metrics evidence")
        require(all(read(self.work / ("gpu-" + g + ".json"))["exit"] == 0 for g in endpoints),
                "GPU monitoring incomplete; review monitoring receipt")
        return report

    def finish_evidence(self, phase):
        if phase in ("qualify", "discover", "e0-a", "e0-b") and (self.root / "OBJECTS.json").exists():
            # The operator chooses this bounded post-load wait in advance. Completion
            # and release still need reconciliation from real native evidence.
            delay = self.site["drain_seconds"]
            require(self.deadline is None or time.monotonic() + delay < self.deadline,
                    "insufficient time for declared drain; use the separate collection checkpoint")
            time.sleep(delay)
            pods, endpoints = self.before_traffic()
            receipts = self.snapshot(endpoints)
            self.before_traffic()
            native = []
            for path in sorted((self.work / "collection").glob("**/*.jsonl")):
                if path.name.startswith(("worker-", "scheduler-")):
                    native.extend(read_jsonl(path))
            frame_paths = sorted((self.work / "collection").glob("**/native-frame-*.json"))
            native_report = analyze_bundle([read(p) for p in frame_paths], native)
            native_report["scope"] = "cumulative Pod snapshot; phase-specific matches require submission IDs"
            write(self.work / "NATIVE_CHECK.json", native_report)
            require(native_report["status"] != "INVALID", "native identity or graph evidence contradicted")
            if phase == "qualify":
                if (self.work / "runtime.json").exists() and (self.work / "pairs.json").exists():
                    report = qualification(self.config, read(self.work / "pairs.json"), native,
                                           read(self.work / "runtime.json"))
                    inventory = read(self.work / "GPU_INVENTORY.json")
                    report["checks"]["gpu_inventory_matches_worker"] = {r["uuid"] for r in inventory} == {
                        e["gpu_uuid"] for e in native if e["event"] == "worker_initialized"}
                    if not report["checks"]["gpu_inventory_matches_worker"]:
                        report["status"] = "BLOCKED"
                    write(self.work / "PHYSICAL_REPORT.json", report)
                    require(report["status"] == "PARTIAL", "automatic qualification prerequisites failed")
            require(all(not r["errors"] and not any(r["restarts"]) for r in receipts)
                    and {r["group"] for r in receipts} >= {"p", "d1"}, "native collection incomplete")
            flush = read(self.work / "FLUSH.json")
            require(len(flush) == 4 and all("receipt" in r and r["receipt"].get("workers") for r in flush),
                    "one or more native flushes did not return a worker receipt")
            for row in flush:
                for worker in row["receipt"]["workers"]:
                    capture = worker.get("native_capture", {})
                    lifecycle = worker.get("native_lifecycle", {})
                    require(not any((worker.get("dropped"), worker.get("error"), worker.get("pending_writer_records"),
                        capture.get("pending"), capture.get("dropped_frames"), lifecycle.get("pending_maps"),
                        lifecycle.get("observer_errors"), lifecycle.get("handle_observation_gaps"))),
                        "native observer incomplete or dropped evidence")

    def cleanup(self):
        ledger = self.root / "OBJECTS.json"
        require(ledger.exists(), "no deployment intents to clean up")
        outcomes = []
        for entry in reversed(list(read(ledger).values())):
            wanted = entry["object"]
            ref = self.ref(wanted)
            try:
                found = self.get(wanted)
                if found is None:
                    outcomes.append({"resource": ref, "status": "ABSENT"})
                    continue
                uid = self.own(wanted, found)
                require(entry["uid"] in (None, uid), "resource replaced; never delete the new UID")
                deletion = cleanup_plan(self.config, [found])[0]
                self.command(["delete", "--raw", deletion["url"], "-f", "-"], data=json.dumps(deletion["body"]))
                outcomes.append({"resource": ref, "status": "DELETE_ACCEPTED", "uid": uid})
            except Exception as error:
                outcomes.append({"resource": ref, "status": "REFUSED_OR_FAILED", "error": str(error)})
        # Accepted deletion is not yet absence; allow a later cleanup-only resume.
        for row in outcomes:
            if row["status"] == "DELETE_ACCEPTED":
                try:
                    found = self.command(["get", row["resource"], "--ignore-not-found", "-o", "name"])
                    row["status"] = "DELETE_PENDING" if found["stdout"].strip() else "ABSENT"
                except Exception as error:
                    row.update(status="VERIFY_FAILED", error=str(error))
        write(self.work / "CLEANUP.json", outcomes)
        require(all(x["status"] == "ABSENT" for x in outcomes), "cleanup not confirmed; review or retry cleanup")
        return {"status": "ALL_RECORDED_OBJECTS_ABSENT"}


def atomic_state(path, state):
    pending = path.with_suffix(".pending")
    write(pending, state)
    pending.replace(path)


def execute(args):
    root = Path(args.workspace)
    state_path = root / "STATE.json"
    with workspace_lock(root):
        state = read(state_path)
        phase = args.phase
        work = root / "attempts" / f"{state['attempts'] + 1:03d}-{phase}"
        work.mkdir(parents=True, exist_ok=False)
        state["attempts"] += 1
        atomic_state(state_path, state)
        try:
            return attempt(args, root, work, state, state_path)
        except BaseException as error:
            write(work / "ERROR.json", {"type": type(error).__name__, "reason": str(error), "time_utc": utc().isoformat()})
            raise


@contextlib.contextmanager
def workspace_lock(root):
    import fcntl
    with (Path(root) / ".operator.lock").open("a") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        yield


def attempt(args, root, work, state, state_path):
    phase = args.phase
    prior = state["phases"].get(phase)
    require(phase in ("preflight", "collect", "cleanup") or prior is None,
            "mutating or traffic phase already attempted; no automatic replay on resume")
    if phase in GPU_PHASES:
        require(not state["phases"].get("cleanup"), "cleanup already started")
    prev = {"deploy": "preflight", "qualify": "deploy", "discover": "qualify", "e0-a": "discover", "e0-b": "e0-a"}.get(phase)
    if prev:
        require(state["phases"].get(prev, {}).get("status") == "COMPLETE", "prerequisite incomplete: " + prev)
    expected = checkpoint(root, phase, args.trace)
    seal, config = read(root / "RUN.json"), read(root / "site.json")
    require(provenance() == seal["git_commit"], "resume using the exact sealed Git revision")
    physical = phase in ("discover", "e0-a", "e0-b")
    receipt = approval(args.approval, expected, "FULL_PASS" if physical else None)
    if physical:
        q = root / "attempts" / state["phases"]["qualify"]["attempt"]
        report = read(q / "PHYSICAL_REPORT.json")
        require(report["status"] == "PARTIAL" and report["config_sha256"] == digest(config)
                and all(report["checks"].get(k) is True for k in
                        ("exact_rank_membership", "distinct_full_h200", "runtime_import_probes",
                         "forced_pair_receipts", "gpu_inventory_matches_worker")),
                "structural physical qualification failed")
        evidence = files(q)
        for item in receipt["mechanisms"].values():
            # One reviewed evidence note may cite several raw files; the cited
            # note itself must be in the sealed qualification attempt.
            require(item in evidence and not item.startswith("commands/") and not item.endswith("APPROVAL.json"),
                    "qualification evidence reference absent or unsuitable: " + item)
    trace = None
    if args.trace:
        require(phase in ("e0-a", "e0-b"), "external trace only accepted during reviewed E0 phase")
        trace = validate(read(args.trace))
        require(trace["sha256"] == expected["trace_sha256"], "trace changed after approval")
        require(len(trace["arrivals"]) <= config["safety"]["max_requests"]
                and trace["duration_ns"] / 1e9 + config["safety"]["followup_seconds"] <= 300,
                "external trace exceeds sealed population or duration bound")
    if phase in GPU_PHASES:
        phase_seconds = config["operator"]["phase_timeout_seconds"]
        future(config["operator"]["allocation_expires_utc"], phase_seconds)
        future(receipt["expires_utc"], phase_seconds)
    write(work / "APPROVAL.json", receipt)
    state["phases"][phase] = {"attempt": work.name, "status": "IN_PROGRESS", "start_utc": utc().isoformat()}
    atomic_state(state_path, state)
    session = Session(root, work, config, seal)
    if phase in GPU_PHASES:
        session.deadline = time.monotonic() + phase_seconds
    try:
        session.bind_context()
        if phase == "preflight":
            result = session.preflight()
        elif phase == "deploy":
            try:
                result = session.deploy()
            except Exception:
                if (root / "OBJECTS.json").exists():
                    try:
                        session.snapshot()
                    except Exception as error:
                        write(work / "COLLECTION_ERROR.json", {"error": str(error)})
                raise
        elif phase == "cleanup":
            # Preserve a last read-only snapshot even when deployment/traffic
            # failed too early for its own post-stage collection.
            if not prior and (root / "OBJECTS.json").exists():
                try:
                    session.snapshot()
                except Exception as error:
                    write(work / "COLLECTION_ERROR.json", {"error": str(error)})
            result = session.cleanup()
        elif phase == "collect":
            try:
                _, endpoints = session.before_traffic()
            except (OSError, KeyError, ValueError):
                endpoints = None
            result = {"collection": session.snapshot(endpoints)}
        else:
            operation_error = None
            try:
                if phase == "qualify":
                    result = session.qualify()
                else:
                    pods, endpoints = session.before_traffic()
                    trace = trace if trace is not None else read(root / "calendars/discover.json")
                    result = {"analysis": session.episode(trace, endpoints, pods)}
            except BaseException as error:
                operation_error = error
                raise
            finally:
                try:
                    session.finish_evidence(phase)
                except Exception as error:
                    write(work / "COLLECTION_ERROR.json", {"error": str(error)})
                    if operation_error is None:
                        raise
        write(work / "RESULT.json", result)
    except BaseException:
        state["phases"][phase]["status"] = "FAILED"
        atomic_state(state_path, state)
        raise
    state["phases"][phase].update(status="COMPLETE", end_utc=utc().isoformat())
    atomic_state(state_path, state)
    return {"phase": phase, "status": "COMPLETE", "attempt": str(work)}


def attach(args):
    source, root = Path(args.file), Path(args.workspace)
    require(source.is_file() and not source.is_symlink() and re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_.-]*", source.name),
            "attach an explicit regular evidence file")
    with workspace_lock(root):
        return attach_file(args, root, source)


def attach_file(args, root, source):
    state = read(root / "STATE.json")
    require(args.phase in state["phases"], "run phase not found")
    require(not any(p in state["phases"] for p in {
        "qualify": ("discover", "e0-a", "e0-b"), "discover": ("e0-a", "e0-b"), "e0-a": ("e0-b",)
    }.get(args.phase, ())), "this phase's evidence is already bound by a later attempt")
    folder = root / "attempts" / state["phases"][args.phase]["attempt"] / "operator-evidence"
    folder.mkdir(exist_ok=True)
    with source.open("rb") as src, (folder / source.name).open("xb") as dst:
        shutil.copyfileobj(src, dst)
    return {"path": str(folder / source.name), "sha256": operator_archive.sha256(folder / source.name)}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    cmds = parser.add_subparsers(dest="cmd", required=True)
    p = cmds.add_parser("template")
    p.add_argument("--output", required=True)
    p = cmds.add_parser("init")
    for name in ("site", "workspace", "model-manifest", "build-receipt", "corpus"):
        p.add_argument("--" + name, required=True)
    p = cmds.add_parser("verify-model")
    p.add_argument("--target", required=True)
    for name in ("checkpoint", "run"):
        p = cmds.add_parser(name)
        p.add_argument("phase", choices=LIVE)
        p.add_argument("--workspace", required=True)
        p.add_argument("--trace")
        if name == "run":
            p.add_argument("--approval", required=True)
        else:
            p.add_argument("--output")
    p = cmds.add_parser("calendar")
    p.add_argument("phase", choices=("e0-a", "e0-b"))
    p.add_argument("--workspace", required=True)
    p.add_argument("--rates", nargs="+", type=float, required=True)
    p.add_argument("--seconds", type=float, required=True)
    p.add_argument("--output", required=True)
    p = cmds.add_parser("attach")
    p.add_argument("phase", choices=("qualify", "discover", "e0-a", "e0-b", "collect"))
    p.add_argument("--workspace", required=True)
    p.add_argument("--file", required=True)
    p = cmds.add_parser("archive")
    p.add_argument("--workspace", required=True)
    p.add_argument("--output", required=True)
    p = cmds.add_parser("verify")
    for name in ("archive", "checksum"):
        p.add_argument("--" + name, required=True)
    p.add_argument("--extract")
    p = cmds.add_parser("analyze")
    p.add_argument("--workspace", required=True)
    p.add_argument("--output", required=True)
    args = parser.parse_args(argv)
    if getattr(args, "output", None):
        require(not Path(args.output).exists(), "refuse to overwrite existing output")
    if args.cmd == "template":
        result = template()
    elif args.cmd == "init":
        result = init(args)
    elif args.cmd == "verify-model":
        result = verify_model(args.target)
    elif args.cmd == "checkpoint":
        expected = checkpoint(args.workspace, args.phase, args.trace)
        result = {"approved": False, "checkpoint": expected, "reviewer": None, "expires_utc": None}
        if args.phase in ("discover", "e0-a", "e0-b"):
            result.update(qualification=None, mechanisms={k: None for k in PHYSICAL_CHECKS})
        if args.phase in ("e0-a", "e0-b"):
            result["workload_review"] = None
    elif args.cmd == "run":
        result = execute(args)
    elif args.cmd == "calendar":
        root = Path(args.workspace)
        result = calendar(read(root / "site.json"), read(root / "corpus.json"), args.phase,
                          args.phase.upper(), args.rates, args.seconds)
    elif args.cmd == "attach":
        result = attach(args)
    elif args.cmd == "archive":
        with workspace_lock(args.workspace):
            result = {"archive": package(args.workspace, archive=args.output)}
    elif args.cmd == "verify":
        result = operator_archive.verify(args.archive, args.checksum, args.extract)
    else:
        result = operator_archive.analyze(args.workspace, args.output)
    if args.cmd in ("template", "checkpoint", "calendar") and getattr(args, "output", None):
        write(args.output, result)
        result = {"path": args.output}
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
