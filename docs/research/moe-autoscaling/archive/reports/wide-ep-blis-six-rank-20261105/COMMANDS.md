# Offline validation commands

Run from /Users/ayberk/dev/llm-d-benchmark at dce3622d3af357ce528eebd5ae575c999cb8146b.

Set EVIDENCE_DIR to this directory. All evidence and temporary plan outputs remain outside the checkout.

```sh
kustomize version
kustomize build config/deployments/research/wide-ep-blis > "$EVIDENCE_DIR/rendered.yaml"
PYTHONDONTWRITEBYTECODE=1 PYTHONPATH="$PWD" /opt/anaconda3/bin/python \
  "$EVIDENCE_DIR/verify_rank_manifest.py"
git --no-optional-locks apply --check --reverse --whitespace=error "$EVIDENCE_DIR/four-file.patch"
git --no-optional-locks diff --exit-code HEAD
git --no-optional-locks status --short --untracked-files=all
```

Kustomize v5.8.1, Python 3.13.5, local PyYAML and Jinja2 were used. Nine assertion groups passed. The verifier invokes RenderSpecification, then evaluates only the pinned supervisor's pure argument functions extracted through Python AST. It never imports the vLLM engine or starts processes.

The full RenderPlans attempt used the existing prior render_benchmark_plan.py script in the sibling wide-ep-blis-offline-manifest-20261105 evidence directory, with PYTHONDONTWRITEBYTECODE=1 and PYTHONPATH set to the checkout. It exited 1 during import. Benchmark pyproject.toml requires Python >=3.14. The available Python 3.13 cannot parse the pinned experiment/parser.py exception syntax. Complete stderr and exit status are retained. Full benchmark CLI, dependency resolution, Kubernetes API schemas and runtime argument parsing remain unvalidated.

The source inspector confirms explicit --endpoint-url selects run-only mode and the run step list contains no teardown. These findings establish a source path and a static scenario, not an executed paired run or a validated reset.
