"""Kaggle driver: one bounded wheel install, four isolated GPU lifetimes and ZIP."""
import argparse
import datetime as dt
import hashlib
import json
import os
import platform
import re
import shutil
import signal
import subprocess
import sys
import time
import urllib.request
import venv
from pathlib import Path
from urllib.parse import urlsplit

from h200_research.operations import package

from .contract import CPU_TIER_BYTES, MODEL, MODEL_REVISION, VARIANTS, VLLM_REVISION, analyze, read, require, write

GIB = 1024**3
VERSION = "0.31.0"
TORCH = "2.13.0"
RELEASE_WHEEL_SHA = "39132b433967f0962d03d8a5f633b9bee6b32708f566c7d5637b79f8d0ef3433"
ROOT = Path(__file__).resolve().parents[1]


def capture(args, *, timeout=30):
    try:
        result = subprocess.run(args, capture_output=True, text=True, timeout=timeout)
        return {"argv": list(map(str, args)), "exit": result.returncode,
                "stdout": result.stdout, "stderr": result.stderr}
    except (OSError, subprocess.TimeoutExpired) as error:
        return {"argv": list(map(str, args)), "exit": None, "stdout": "", "stderr": str(error)}


def inventory():
    return capture(["nvidia-smi", "--query-gpu=uuid,name,compute_cap,memory.total,memory.used,driver_version",
                    "--format=csv,noheader,nounits"])


def gpu_rows(result):
    require(result["exit"] == 0, "no usable NVIDIA inventory")
    fields = [[x.strip() for x in line.split(",")] for line in result["stdout"].splitlines() if line.strip()]
    require(all(len(row) == 6 for row in fields), "unexpected GPU inventory")
    return {u: {"name": n, "sm": sm, "total_mib": int(total), "used_mib": int(used), "driver": driver}
            for u, n, sm, total, used, driver in fields}


def preflight(evidence, workspace, *, install):
    nvidia = inventory()
    torch = capture([sys.executable, "-c", "import torch,json;"
        "print(json.dumps(dict(version=torch.__version__,cuda=torch.version.cuda,"
        "arch=torch.cuda.get_arch_list(),devices=torch.cuda.device_count())))"])
    mem = Path("/proc/meminfo")
    available = int(re.search(r"MemAvailable:\s+(\d+)", mem.read_text())[1]) * 1024 if mem.exists() else None
    shm = shutil.disk_usage("/dev/shm").free if Path("/dev/shm").is_dir() else None
    report = {"python": sys.version, "platform": platform.platform(), "glibc": platform.libc_ver(),
              "pip": capture([sys.executable, "-m", "pip", "--version"]), "pip_required": install,
              "nvidia": nvidia, "torch": torch, "ram_available": available, "compute_processes": process_gpus(),
              "workspace_free": shutil.disk_usage(workspace).free, "dev_shm_free": shm}
    write(evidence / "environment.json", report)
    require(sys.platform == "linux" and platform.machine() == "x86_64" and sys.version_info[:2] == (3, 13),
            "expected Kaggle Linux x86_64 / Python 3.13")
    rows = gpu_rows(nvidia)
    require(len(rows) == 2 and all("T4" in g["name"] and g["sm"] == "7.5" and g["total_mib"] >= 15000
                and g["used_mib"] <= 512 and tuple(map(int, g["driver"].split("."))) >= (580,126,20)
                for g in rows.values()), "requires two idle T4s and CUDA 13 driver floor")
    require(report["workspace_free"] >= 8*GIB and available is not None and available >= 12*GIB,
            "insufficient free disk/RAM for bounded wheel preparation and fixture")
    require(shm is not None and shm >= 2*CPU_TIER_BYTES + 128*1024**2,
            "insufficient /dev/shm for two native offload mmap regions and NCCL reserve")
    if install:
        require(report["pip"]["exit"] == 0, "base pip unavailable")
    require(report["compute_processes"]["exit"] == 0 and not report["compute_processes"]["stdout"].strip(),
            "GPU compute processes present or not observable")
    return rows


def request(url, method="GET", limit=4*1024**2):
    with urllib.request.urlopen(urllib.request.Request(url, method=method), timeout=25) as reply:
        if method == "HEAD":
            return int(reply.headers["Content-Length"])
        data = reply.read(limit + 1)
    require(len(data) <= limit, "metadata response exceeds limit")
    return json.loads(data)


def artifacts(out):
    # Query metadata before any large download. Pin the release artifact and
    # tiny model commit. The resolved dependency URLs are hash-locked below.
    release = request("https://pypi.org/pypi/vllm/" + VERSION + "/json")
    wheels = [x for x in release["urls"] if "cp38-abi3" in x["filename"]
              and re.search(r"manylinux[^/]*x86_64\.whl$", x["filename"])]
    wheel, = wheels
    require(wheel["digests"]["sha256"] == RELEASE_WHEEL_SHA, "PyPI release wheel digest differs from pinned receipt")
    libc, version = platform.libc_ver()
    minimum = re.search(r"manylinux_(\d+)_(\d+)", wheel["filename"])
    if minimum:
        require(libc == "glibc" and tuple(map(int, version.split(".")[:2])) >= tuple(map(int, minimum.groups())),
                "wheel requires newer glibc")
    upstream = request(f"https://huggingface.co/api/models/{MODEL}/revision/{MODEL_REVISION}?blobs=true")
    require(upstream["sha"] == MODEL_REVISION, "tiny-model source identity drift")
    configs = {x["rfilename"]: x for x in upstream["siblings"] if x["rfilename"] in ("config.json", "model.safetensors")}
    config = request(f"https://huggingface.co/{MODEL}/resolve/{MODEL_REVISION}/config.json")
    require(configs["model.safetensors"]["size"] < GIB and configs["model.safetensors"]["lfs"]["sha256"],
            "model weights exceed bounded tiny fixture or have no upstream digest")
    require(config["architectures"] == ["Qwen3NextForCausalLM"] and config["model_type"] == "qwen3_next"
            and {"linear_attention", "full_attention"} <= set(config["layer_types"])
            and config["num_experts"] % 2 == 0 and config["shared_expert_intermediate_size"] > 0
            and config["linear_key_head_dim"] == config["linear_value_head_dim"] == 128,
            "tiny checkpoint lacks required state or EP dimensions")
    write(out / "upstream-metadata.json", {"release_wheel": wheel, "torch_requirement": TORCH,
                                          "model_files": configs, "tiny_config": config})
    return wheel, configs, config


def setup_python(base, out, wheel, allow_install, env):
    if not allow_install:
        return sys.executable
    target = base / "venv"
    venv.EnvBuilder(with_pip=False, symlinks=True).create(target)
    python = str(target / "bin/python")
    # Base pip manages the isolated interpreter without relying on ensurepip.
    pip_install = [sys.executable, "-m", "pip", "--python", python,
                   "--isolated", "--disable-pip-version-check", "install", "--no-cache-dir", "--only-binary=:all:",
                   "--index-url", "https://pypi.org/simple"]
    locked = out / "resolved-wheels.txt"

    def pip(name, args, timeout):
        with (out / (name + ".log")).open("x") as log:
            log.write(json.dumps(args) + "\n")
            log.flush()
            result = subprocess.run(args, stdout=log, stderr=subprocess.STDOUT, env=env, timeout=timeout)
        require(result.returncode == 0, name + " failed; see log")

    report_file = out / "pip-resolution.json"
    pip("wheel-resolve", pip_install + ["--dry-run", "--ignore-installed", "--report", str(report_file),
                                       "torch==" + TORCH, "vllm==" + VERSION], 360)
    selected = read(report_file)["install"]
    reserved, lines = 0, []
    for row in selected:
        name, info = row["metadata"]["name"], row["download_info"]
        uri = info["url"].split("#", 1)[0]
        sha = info["archive_info"]["hashes"]["sha256"]
        parsed = urlsplit(uri)
        require(parsed.scheme == "https" and parsed.hostname in ("files.pythonhosted.org", "pypi.org")
                and parsed.path.endswith(".whl") and re.fullmatch(r"[0-9a-f]{64}", sha),
                "resolver selected non-pinned or unexpected wheel origin")
        if name.lower() == "vllm":
            require(uri == wheel["url"] and sha == wheel["digests"]["sha256"], "resolver wheel differs from reviewed release artifact")
        size = wheel["size"] if uri == wheel["url"] else request(uri, "HEAD")
        reserved += size
        lines.append(f"{name} @ {uri} --hash=sha256:{sha}")
    locked.write_text("\n".join(sorted(lines)) + "\n")
    write(out / "wheel-budget.json", {"download_bytes": reserved, "decision_bytes": reserved*3+4*GIB,
                                     "available_bytes": shutil.disk_usage(base).free})
    require(reserved * 3 + 4*GIB <= shutil.disk_usage(base).free,
            "wheel download, expanded environment and workspace reserve exceed free disk")
    pip("wheel-install", pip_install + ["--require-hashes", "--no-deps", "-r", str(locked)], 700)
    pip("pip-check", [sys.executable, "-m", "pip", "--python", python, "check"], 60)
    return python


def process_gpus():
    return capture(["nvidia-smi", "--query-compute-apps=gpu_uuid,pid,used_gpu_memory",
                    "--format=csv,noheader,nounits"])


def session_members(sid):
    result = {}
    for path in Path("/proc").glob("[0-9]*/stat"):
        try:
            fields = path.read_text().rsplit(")", 1)[1].split()
            if int(fields[3]) == sid and fields[0] != "Z":
                result[path.parent.name] = {"start_ticks": int(fields[19]), "state": fields[0]}
        except (OSError, IndexError, ValueError):
            continue
    return result


def check_released(baseline, sid):
    snapshot, compute = inventory(), process_gpus()
    rows = gpu_rows(snapshot)
    require(compute["exit"] == 0, "GPU process inventory unavailable")
    return {"inventory": snapshot, "compute_processes": compute, "session_members": session_members(sid),
            "released": not session_members(sid) and not compute["stdout"].strip()
             and rows.keys() == baseline.keys() and all(row["used_mib"] <= baseline[u]["used_mib"] + 64
                                                        for u,row in rows.items())}


def launch(python, phase, spec, evidence, baseline, env, *, timeout_seconds):
    work = evidence / phase
    work.mkdir()
    spec_path = work / "launch.json"
    write(spec_path, {**spec, "out": str(work), "phase": phase})
    argv = [python, "-m", "next_persistence.worker", str(spec_path)]
    with (work / "engine.log").open("x") as log:
        proc = subprocess.Popen(argv, cwd=ROOT, env=env, start_new_session=True, stdout=log, stderr=subprocess.STDOUT)
        write(work / "process.json", {"argv": argv, "launcher_pid": proc.pid, "sid": proc.pid,
                                       "timeout_seconds": timeout_seconds,
                                       "initial_members": session_members(proc.pid)})
        try:
            code = proc.wait(timeout=timeout_seconds)
        finally:
            forced = False
            for signum in (signal.SIGTERM, signal.SIGKILL):
                if proc.poll() is not None and not session_members(proc.pid):
                    break
                forced = True
                try:
                    os.killpg(proc.pid, signum)
                except ProcessLookupError:
                    pass
                try:
                    proc.wait(timeout=5)
                except subprocess.TimeoutExpired:
                    pass
                until = time.monotonic() + 4
                while session_members(proc.pid) and time.monotonic() < until:
                    time.sleep(.2)
            until = time.monotonic() + 25
            while True:
                released = check_released(baseline, proc.pid)
                if released["released"] or time.monotonic() >= until:
                    break
                time.sleep(.5)
            write(work / "teardown.json", {**released, "forced": forced, "exit": proc.poll()})
    require(code == 0 and not forced and released["released"], phase + " failed or engine lifetime not cleanly terminated")
    return read(work / "outputs.json")


def sha(path):
    with Path(path).open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def store_inventory(store):
    return {str(p.relative_to(store)): {"bytes": p.stat().st_size, "sha256": sha(p)}
            for p in sorted(store.rglob("*")) if p.is_file() and not p.is_symlink()}


def child(args, out, name, env, timeout=150):
    with (out / (name + ".log")).open("x") as log:
        log.write(json.dumps(args) + "\n")
        log.flush()
        done = subprocess.run(args, stdout=log, stderr=subprocess.STDOUT, env=env, timeout=timeout)
    require(done.returncode == 0, name + " failed; see log")


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--workspace", type=Path, required=True, help="new directory under /kaggle/working")
    p.add_argument("--install", action="store_true", help="allow one isolated binary-only installation")
    p.add_argument("--preflight-only", action="store_true")
    p.add_argument("--reduced", action="store_true", help="explicit reduced deterministic checkpoint after a proven dimension blocker")
    p.add_argument("--phase-timeout-seconds", type=int, default=440, help="maximum worker lifetime per phase")
    p.add_argument("--variant", choices=VARIANTS, default="baseline")
    p.add_argument("--strict-restore", action="store_true", help="defer C restores until the full original prompt is ready")
    a = p.parse_args()
    if a.phase_timeout_seconds <= 0:
        p.error("--phase-timeout-seconds must be positive")
    if a.reduced and a.variant != "baseline":
        p.error("A/B/C use the already-qualified model and its frozen token IDs")
    if a.strict_restore and a.variant != "C":
        p.error("--strict-restore requires --variant C")
    base = a.workspace.resolve()
    base.mkdir(parents=True, exist_ok=False)
    out = base / "evidence"
    out.mkdir()
    temp = base / "tmp"
    temp.mkdir()
    env = {k:v for k,v in os.environ.items() if k not in ("PYTHONPATH", "PYTHONHOME", "CUDA_VISIBLE_DEVICES")}
    env.update(PYTHONHASHSEED="1525", TMPDIR=str(temp), HF_HOME=str(base/"hf"), OMP_NUM_THREADS="2",
               PIP_CONFIG_FILE=os.devnull, HF_HUB_DISABLE_TELEMETRY="1", CUDA_DEVICE_ORDER="PCI_BUS_ID")
    status = {"status": "BLOCKED", "vllm_revision": VLLM_REVISION, "model_revision": MODEL_REVISION,
              "model": MODEL, "reduced": a.reduced, "scope": "T4 functional qualification only",
              "phase_timeout_seconds": a.phase_timeout_seconds, "variant": a.variant,
              "strict_restore": a.strict_restore}
    try:
        status["research_commit"] = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip()
        write(out / "experiment-source.json", {"revision": status["research_commit"], "files":
              {p.relative_to(ROOT).as_posix(): sha(p) for p in sorted(Path(__file__).parent.iterdir())
               if p.is_file() and p.suffix in (".py", ".json", ".md")}})
        baseline = preflight(out, base, install=a.install and not a.preflight_only)
        wheel, _, _ = artifacts(out)
        if a.preflight_only:
            status.update(status="PREFLIGHT_PASS", reason="hardware and artifact metadata only; no installed runtime or state proof")
            return 0
        python = setup_python(base, out, wheel, a.install, env)
        precuda = process_gpus()
        write(out / "compute-processes-before-probe.json", precuda)
        require(precuda["exit"] == 0 and not precuda["stdout"].strip(), "GPU acquired by another process")
        child([python, "-m", "next_persistence.prepare", str(base), str(out)] + (["--reduced"] if a.reduced else []),
              out, "runtime-model-prepare", env, timeout=240)
        before = process_gpus()
        write(out / "compute-processes-before.json", before)
        require(before["exit"] == 0 and not before["stdout"].strip(), "existing GPU process detected; nothing stopped")
        model, store, empty = base/"model", base/"store", base/"empty-store"
        store.mkdir()
        empty.mkdir()
        spec = {"model": str(model), "plan": str(out/"prompt-plan.json"), "store": str(store),
                "variant": a.variant, "strict_restore": a.strict_restore}
        outcomes = {}
        for phase in ("reference", "producer", "restore", "empty"):
            status["phase"] = phase
            if phase == "empty":
                require(not list(empty.iterdir()), "negative-control store not empty")
            outcomes[phase] = launch(python, phase, {**spec, "store": str(empty if phase == "empty" else store)},
                                     out, baseline, env, timeout_seconds=a.phase_timeout_seconds)
            if phase == "producer":
                files = store_inventory(store)
                require(any(p.endswith(".bin") for p in files), "producer left no filesystem blocks after shutdown")
                write(out/"store-after-producer.json", files)
            if phase == "restore":
                before = read(out/"store-after-producer.json")
                after = store_inventory(store)
                write(out/"store-after-restore.json", after)
                require(all(after.get(k) == v for k,v in before.items()), "persisted producer file identity changed")
        layout = read(out/"reference/layouts.json")["0"]
        checks = analyze(out, read(out/"prompt-plan.json"), layout, outcomes,
                         variant=a.variant, strict_restore=a.strict_restore)
        write(out/"QUALIFICATION.json", checks)
        status["status"] = "PASS" if all(c["status"] == "PASS" for c in checks.values()) else "FAIL"
        return 0 if status["status"] == "PASS" else 1
    except (Exception, KeyboardInterrupt) as error:
        # A launched model/qualifier failure is distinct from a missing runtime.
        status.update(status="FAIL" if status.get("phase") else "BLOCKED",
                      error_type=type(error).__name__, reason=str(error))
        (out/"failure.log").write_text(__import__("traceback").format_exc())
        print(status, file=sys.stderr)
        return 1
    finally:
        write(out/"STATUS.json", status)
        stamp = dt.datetime.now(dt.timezone.utc).strftime("%Y%m%dT%H%M%SZ")
        name = "next-persistence-" + stamp + "-" + hashlib.sha256(str(base).encode()).hexdigest()[:8] + ".zip"
        archive = package(out, archive=base.parent/name)
        print("Evidence ZIP:", archive, flush=True)


if __name__ == "__main__":
    raise SystemExit(main())
