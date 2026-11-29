# Reproduction

Checkout: /Users/ayberk/dev/llm-d-benchmark @ dce3622d3af357ce528eebd5ae575c999cb8146b.
Scratch toolchain: /private/tmp/wide-ep-blis-render314-20261105.
Evidence contains every initial failed acquisition log and subsequent successful log.
No repository source/dependencies/metadata were modified. No system Python changes.

## Toolchain acquisition

Commands run from the checkout; redirections go to scratch logs.

```sh
/opt/anaconda3/bin/python -m venv /private/tmp/wide-ep-blis-render314-20261105/bootstrap
/private/tmp/wide-ep-blis-render314-20261105/bootstrap/bin/python -m pip install --disable-pip-version-check --cache-dir /private/tmp/wide-ep-blis-render314-20261105/pip-cache uv
UV_PYTHON_INSTALL_DIR=/private/tmp/wide-ep-blis-render314-20261105/python UV_CACHE_DIR=/private/tmp/wide-ep-blis-render314-20261105/uv-cache /private/tmp/wide-ep-blis-render314-20261105/bootstrap/bin/uv python install 3.14.0 --no-bin
UV_CACHE_DIR=/private/tmp/wide-ep-blis-render314-20261105/uv-cache /private/tmp/wide-ep-blis-render314-20261105/bootstrap/bin/uv venv --python /private/tmp/wide-ep-blis-render314-20261105/python/cpython-3.14.0-macos-aarch64-none/bin/python3.14 /private/tmp/wide-ep-blis-render314-20261105/venv
UV_CACHE_DIR=/private/tmp/wide-ep-blis-render314-20261105/uv-cache /private/tmp/wide-ep-blis-render314-20261105/bootstrap/bin/uv pip install --python /private/tmp/wide-ep-blis-render314-20261105/venv/bin/python PyYAML Jinja2 'pydantic>=2.0,<3'
```

Network acquisition initially failed under the sandbox; the identical acquisitions succeeded after explicit escalation approval. Exact versions are in PYTHON.json and logs. Only the renderer import dependencies and their transitive dependencies were installed, not the complete benchmark/harness runtime. The pinned project has no lockfile; the selected dependency versions are preserved in this receipt without changing project declarations.

## Offline render and checks

Set EVIDENCE_DIR to this evidence directory, then run from the checkout:

```sh
PYTHONDONTWRITEBYTECODE=1 PYTHONPATH="$PWD" /private/tmp/wide-ep-blis-render314-20261105/venv/bin/python "$EVIDENCE_DIR/offline_render.py"
kustomize build config/deployments/research/wide-ep-blis > "$EVIDENCE_DIR/rendered.yaml"
PYTHONDONTWRITEBYTECODE=1 PYTHONPATH="$PWD" /private/tmp/wide-ep-blis-render314-20261105/venv/bin/python "$EVIDENCE_DIR/verify_rank_manifest.py"
PYTHONDONTWRITEBYTECODE=1 PYTHONPATH="$PWD" /private/tmp/wide-ep-blis-render314-20261105/venv/bin/python "$EVIDENCE_DIR/inspect_plan.py" "$EVIDENCE_DIR"
(cd "$EVIDENCE_DIR" && shasum -a 256 -c SHA256SUMS)
```

The first render used render_plans.py. offline_render.py repeats the same full RenderSpecification + RenderPlans pipeline with audit hooks rejecting socket connection, DNS and subprocess execution. Both exit 0 and generate 39 byte-identical plan files, including config.yaml. VersionResolver and ClusterResourceResolver are None to avoid remote lookup; unresolved image/infra inputs remain unresolved. Plans and logs are external.

The nine-group verifier is reused unchanged: its final line saying full benchmark plan is unverified is historical script wording, superseded by RENDER_RESULT_OFFLINE.json. It validates the separate Kustomize overlay, not a fictitious six-rank RenderPlans output.

inspect_plan.py evaluates two actual pure CLI configuration helpers and the unchanged run-only selection expression via AST. This is explicit-path configuration evidence, not execution of CLI dispatch or any run/lifecycle/cluster step. It uses an unresolved.invalid endpoint solely as a non-contacted branch input.

No kubeconform or kubeval executable was found; no offline CRD schema validation performed.
