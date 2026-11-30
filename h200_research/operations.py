"""Explicit operator commands and bounded evidence preservation; no implicit standup."""
import hashlib
import json
import subprocess
import tempfile
import zipfile
from pathlib import Path

from .contract import GROUP_LABEL, LABEL, digest, require, validate_config, write


def command(argv, *, timeout=120, log=None):
    done = subprocess.run(argv, capture_output=True, text=True, timeout=timeout)
    if log:
        write(log, {"argv": argv, "exit_code": done.returncode, "stdout": done.stdout, "stderr": done.stderr})
    require(done.returncode == 0, f"command failed ({done.returncode}): {argv[0:3]}\n{done.stderr}")
    return done.stdout


def cluster_commands(config, overlay):
    """Review text only. No command in this function is executed."""
    ns, run = config["namespace"], config["run_id"]
    return {"status": validate_config(config), "review_only": True,
            "commands": [["oc", "auth", "can-i", "create", "statefulsets.apps", "-n", ns],
                         ["oc", "apply", "--dry-run=server", "-n", ns, "-k", str(overlay)],
                         ["oc", "apply", "-n", ns, "-k", str(overlay)],
                         ["oc", "rollout", "status", "-n", ns, "statefulset/" + run + "-p", "--timeout=30m"],
                         ["oc", "rollout", "status", "-n", ns, "statefulset/" + run + "-d1", "--timeout=30m"]],
            "prerequisites": ["owner reviewed commands and cluster access; no automatic G0 approval",
                "immutable derived/sidecar/EPP/benchmark images", "reviewed existing-stack llm-d Gateway/EPP",
                "authorized SCC, SA, model volume and actual RDMA/fabric setup"]}


def collect(config, output, *, execute=command, ownership=None):
    """Read only namespaced run-owned Pods/logs; no secrets or global inventory."""
    ns, run = config["namespace"], config["run_id"]
    root = Path(output)
    root.mkdir(parents=True, exist_ok=False)
    raw_execute = execute
    command_index = 0
    def execute(argv, *, timeout=120):
        nonlocal command_index
        command_index += 1
        if raw_execute is command:
            return command(argv, timeout=timeout, log=root / f"command-{command_index:04d}.json")
        return raw_execute(argv, timeout=timeout)
    selector = LABEL + "=" + run
    if ownership is not None:
        selector += ",research.llm-d.ai/operator-owner=" + ownership
    pods = json.loads(execute(["oc", "get", "pods", "-n", ns, "-l", selector, "-o", "json"]))
    require(pods["items"], "no run-owned pods found")
    receipts = []
    for pod in pods["items"]:
        meta = pod["metadata"]
        require(meta["namespace"] == ns and meta["labels"].get(LABEL) == run, "foreign pod in collection")
        if ownership is not None:
            require(meta["labels"].get("research.llm-d.ai/operator-owner") == ownership, "foreign operator Pod in collection")
        name, uid = meta["name"], meta["uid"]
        folder = root / name
        folder.mkdir()
        write(folder / "pod.json", pod)
        errors = []
        for container in pod["spec"]["containers"]:
            cname = container["name"]
            try:
                (folder / (cname + ".log")).write_text(execute(["oc", "logs", "-n", ns, name, "-c", cname, "--timestamps"]))
            except Exception as error:
                errors.append({"container": cname, "operation": "logs", "error": str(error)})
            if ownership is not None and any(s["name"] == cname and s.get("restartCount", 0)
                    for s in pod.get("status", {}).get("containerStatuses", [])):
                try:
                    (folder / (cname + ".previous.log")).write_text(execute(
                        ["oc", "logs", "-n", ns, name, "-c", cname, "--timestamps", "--previous"]))
                except Exception as error:
                    errors.append({"container": cname, "operation": "previous_logs", "error": str(error)})
        if any(c["name"] == "vllm" for c in pod["spec"]["containers"]):
            try:
                execute(["oc", "cp", "-c", "vllm", ns + "/" + name + ":/evidence", str(folder / "native")], timeout=300)
            except Exception as error:
                errors.append({"operation": "copy_evidence", "error": str(error)})
        current = json.loads(execute(["oc", "get", "pod", name, "-n", ns, "-o", "json"]))
        require(current["metadata"]["uid"] == uid, "Pod incarnation changed during collection")
        receipts.append({"name": name, "uid": uid, "group": meta["labels"].get(GROUP_LABEL),
                         "errors": errors, "restarts": [s.get("restartCount", 0) for s in pod.get("status", {}).get("containerStatuses", [])]})
    write(root / "COLLECTION.json", {"run": run, "config_sha256": digest(config), "pods": receipts,
          "status": "PARTIAL" if any(r["errors"] or any(r["restarts"]) for r in receipts) else "COLLECTED_NOT_VALIDATED"})
    return receipts


def cleanup_plan(config, objects):
    """UID-preconditioned DeleteOptions; never namespace/PVC/Secret/SA deletion."""
    urls = {"StatefulSet": ("apps/v1", "statefulsets"), "Deployment": ("apps/v1", "deployments"),
            "Service": ("v1", "services"),
            "ConfigMap": ("v1", "configmaps"), "Job": ("batch/v1", "jobs"),
            "PodMonitor": ("monitoring.coreos.com/v1", "podmonitors"),
            "InferencePool": ("inference.networking.k8s.io/v1", "inferencepools"),
            "Gateway": ("gateway.networking.k8s.io/v1", "gateways"),
            "HTTPRoute": ("gateway.networking.k8s.io/v1", "httproutes")}
    plan = []
    for obj in objects:
        meta = obj["metadata"]
        require(obj["kind"] in urls, "cleanup resource kind not allowed")
        require(meta.get("namespace") == config["namespace"] and meta.get("labels", {}).get(LABEL) == config["run_id"], "refuse foreign cleanup")
        require(meta.get("uid"), "cleanup requires actual captured resource UID")
        api, plural = urls[obj["kind"]]
        prefix = "/api/v1" if api == "v1" else "/apis/" + api
        plan.append({"url": prefix + "/namespaces/" + meta["namespace"] + "/" + plural + "/" + meta["name"],
                     "body": {"apiVersion": "v1", "kind": "DeleteOptions",
                              "preconditions": {"uid": meta["uid"]}, "propagationPolicy": "Foreground"}})
    return plan


def package(root, *, archive=None):
    root = Path(root).resolve()
    require(root.is_dir(), "missing evidence directory")
    archive = Path(archive).resolve() if archive else root.with_suffix(".zip")
    checksum = Path(str(archive) + ".sha256")
    require(not archive.is_relative_to(root), "output ZIP must be outside the evidence workspace")
    require(not archive.exists() and not checksum.exists(), "do not overwrite prior evidence archive")
    archive.parent.mkdir(parents=True, exist_ok=True)
    paths = []
    for p in sorted(root.rglob("*")):
        require(not p.is_symlink(), "evidence symlinks forbidden")
        if not p.is_file():
            continue
        if p == root / "SHA256_MANIFEST.json":
            continue
        require(not any(x.lower().split(".")[0] in ("kubeconfig", "token", "credentials", "secret")
                        or x.lower() == ".env" or x.lower().endswith((".key", ".pem"))
                        for x in p.relative_to(root).parts), "credential-like evidence path")
        require(p.suffix not in (".safetensors", ".bin", ".pt"), "model/tensor weight payload forbidden")
        if p.name != ".operator.lock":
            paths.append(p)
    members = []
    # Hash the exact bytes streamed to ZIP, including large profiler traces.
    with tempfile.TemporaryDirectory(dir=archive.parent) as staging:
        temp = Path(staging) / "bundle.zip"
        with zipfile.ZipFile(temp, "x", compression=zipfile.ZIP_DEFLATED) as z:
            for path in paths:
                name, size, sha = path.relative_to(root).as_posix(), 0, hashlib.sha256()
                with path.open("rb") as src, z.open(name, "w", force_zip64=True) as dst:
                    for data in iter(lambda: src.read(1024 * 1024), b""):
                        dst.write(data)
                        sha.update(data)
                        size += len(data)
                members.append({"path": name, "sha256": sha.hexdigest(), "bytes": size})
            z.writestr("SHA256_MANIFEST.json", json.dumps(members, indent=2) + "\n")
        with temp.open("rb") as stream:
            value = hashlib.file_digest(stream, "sha256").hexdigest()
        # Publish the completed file without replacing a racing writer's archive.
        import os
        os.link(temp, archive)
    with checksum.open("x") as stream:
        stream.write(value + "  " + archive.name + "\n")
    return str(archive)
