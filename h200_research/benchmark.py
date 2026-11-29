"""Actual pinned RenderPlans reuse; no standup/teardown or workload execution."""
import importlib.metadata
import json
import subprocess
import sys
from pathlib import Path

from .contract import MODEL, SOURCE_PINS, require, write


def render(benchmark_dir, output):
    require(sys.version_info >= (3, 14), "pinned benchmark requires Python >=3.14")
    benchmark = Path(benchmark_dir).resolve()
    revision = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=benchmark, text=True).strip()
    require(revision == SOURCE_PINS["benchmark"], "benchmark revision mismatch")
    output = Path(output).resolve()
    output.mkdir(parents=True, exist_ok=False)
    scenario = {"scenario": [{"name": "h200-" + mode.lower(),
        "common": {"model": {"name": MODEL, "shortName": "next-fp8", "path": "/models/next-fp8", "huggingfaceId": MODEL},
                   "images": {key: {"tag": "v0.31.0"} for key in ("vllm", "vllmOpenai", "udsTokenizer", "standalone")}},
        "namespace": {"name": "required-research-namespace"},
        "standalone": {"enabled": False}, "modelservice": {"enabled": False},
        "kustomize": {"enabled": False, "repoRef": SOURCE_PINS["llm_d"]},
        "gateway": {"externallyManaged": True},
        "harness": {"name": "inference-perf", "profile": "sanity_random.yaml"},
        "description": {"text": "Render-only existing-stack adapter; exact E0 calendar uses h200_research replay. Default sanity profile is NOT the E0 workload."},
        } for mode in ("E0-A", "E0-B")]}
    write(output / "scenario.yaml", scenario)  # JSON is valid YAML.
    spec = {"values_file": {"path": str(benchmark / "config/templates/values/defaults.yaml")},
            "template_dir": {"path": str(benchmark / "config/templates/jinja")},
            "scenario_file": {"path": str(output / "scenario.yaml")}}
    write(output / "specification.yaml.j2", spec)
    sys.path.insert(0, str(benchmark))
    # Fail if this supposedly offline renderer starts cluster/network/subprocess work.
    def offline(event, args):
        if event in {"socket.connect", "socket.getaddrinfo", "subprocess.Popen", "os.system"}:
            raise RuntimeError("offline render forbids " + event)
    sys.addaudithook(offline)
    from llmdbenchmark.config import config
    from llmdbenchmark.parser.render_specification import RenderSpecification
    from llmdbenchmark.parser.render_plans import RenderPlans
    config.plan_dir, config.log_dir = output / "plans", output / "logs"
    config.plan_dir.mkdir(); config.log_dir.mkdir()
    resolved = RenderSpecification(output / "specification.yaml.j2", benchmark).eval()
    result = RenderPlans(template_dir=Path(resolved["template_dir"]["path"]),
        defaults_file=Path(resolved["values_file"]["path"]), scenarios_file=Path(resolved["scenario_file"]["path"]),
        output_dir=config.plan_dir, version_resolver=None, cluster_resource_resolver=None,
        cli_namespace="required-research-namespace").eval()
    receipt = {"result": result.to_dict(), "deployment_status": "NON_DEPLOYABLE_RENDER_ONLY",
               "benchmark_revision": revision,
               "python": sys.version, "dependencies": {d.metadata["Name"]: d.version for d in importlib.metadata.distributions()},
               "scope": "actual RenderSpecification/RenderPlans; no CLI dispatch, run, standup or teardown",
               "workload": "default sanity profile is NOT scientific E0; use sealed exact-calendar replay"}
    write(output / "BENCHMARK_RENDER.json", receipt)
    require(not result.has_errors and len(result.rendered_paths) == 2, "RenderPlans failed")
    return receipt
