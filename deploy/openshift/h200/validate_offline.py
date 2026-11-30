"""CPU-only checks with complete command receipts. Requires Python >=3.14 for render."""
import argparse
import hashlib
import json
import os
import subprocess
import sys
from pathlib import Path


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--output", required=True)
    p.add_argument("--benchmark-dir", required=True)
    args = p.parse_args()
    root = Path(__file__).resolve().parents[3]
    out = Path(args.output).resolve(); out.mkdir(parents=True, exist_ok=False)
    records = []
    def run(name, argv, expected=0, timeout=300):
        process_env = {**os.environ, "PYTHONDONTWRITEBYTECODE": "1",
            "PYTHONPATH": str(root) + os.pathsep + str(root / "tests")}
        # Legacy fixtures parse git's text file listing. A process-local setting
        # preserves real Unicode filenames without changing repository/global config.
        # The initial failing default-environment run remains in the review archive.
        process_env.update(GIT_CONFIG_COUNT="1", GIT_CONFIG_KEY_0="core.quotePath", GIT_CONFIG_VALUE_0="false")
        result = subprocess.run(argv, cwd=root, env=process_env,
            capture_output=True, text=True, timeout=timeout)
        (out / (name + ".stdout")).write_text(result.stdout)
        (out / (name + ".stderr")).write_text(result.stderr)
        receipt = {"name": name, "argv": argv, "git_core_quotePath": "false (child process only)",
                   "pythonpath": process_env["PYTHONPATH"], "exit_code": result.returncode, "expected_exit": expected,
                   "pass": result.returncode == expected}
        records.append(receipt)
        (out / "COMMANDS.json").write_text(json.dumps(records, indent=2) + "\n")
        return result
    # New fixtures plus tracked legacy tests only: never include the pre-existing,
    # uncommitted Qwen test by accidental unittest discovery.
    tracked = subprocess.check_output(["git", "ls-files", "tests"], cwd=root, text=True).splitlines()
    modules = [p[:-3].replace("/", ".") for p in tracked if Path(p).name.startswith("test_") and p.endswith(".py")]
    modules += ["tests.test_h200_contract", "tests.test_h200_workload", "tests.test_h200_native"]
    modules += ["tests.test_h200_build", "tests.test_native_capture_contract", "tests.test_native_lifecycle",
                "tests.test_native_qualification", "tests.test_native_snapshot", "tests.test_native_source_patch"]
    modules += ["tests.test_h200_operator"]
    modules = list(dict.fromkeys(modules))
    run("tests", [sys.executable, "-m", "unittest", "-v", *modules])
    run("compile", [sys.executable, "-m", "compileall", "-q", "h200_research", "deploy/openshift/h200/validate_offline.py"])
    config = json.loads((root / "deploy/openshift/h200/config.example.json").read_text())
    for stage in (1, 2):
        config["stage"] = stage
        path = out / f"stage{stage}.json"; path.write_text(json.dumps(config))
        overlay = out / f"stage{stage}"
        run(f"render-{stage}", [sys.executable, "-m", "h200_research", "render", "--config", str(path), "--candidate", "--output", str(overlay)])
        run(f"kustomize-{stage}", ["kustomize", "build", str(overlay)])
        run(f"final-refusal-{stage}", [sys.executable, "-m", "h200_research", "validate", "--config", str(path)], expected=1)
    run("benchmark", [sys.executable, "-m", "h200_research", "benchmark-render", "--benchmark-dir", args.benchmark_dir,
                      "--output", str(out / "benchmark")])
    run("diff-check", ["git", "diff", "--check"])
    files = [p for folder in (root / "h200_research", root / "deploy/openshift/h200") for p in folder.rglob("*")
             if p.is_file() and "__pycache__" not in p.parts]
    manifest = {str(p.relative_to(root)): hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(files)}
    (out / "SOURCE_HASHES.json").write_text(json.dumps(manifest, indent=2) + "\n")
    summary = {"status": "PASS" if all(r["pass"] for r in records) else "PARTIAL",
               "python": sys.version, "commands": records,
               "scope": "CPU/static only; no image build/model download/GPU/cluster/physical qualification"}
    (out / "SUMMARY.json").write_text(json.dumps(summary, indent=2) + "\n")
    print(json.dumps(summary, indent=2))
    return 0 if summary["status"] == "PASS" else 1


if __name__ == "__main__":
    raise SystemExit(main())
