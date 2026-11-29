# Local validation

Use the Python 3.14.0 virtualenv from the existing renderer handoff. Set BENCH to the pinned local benchmark checkout and LLMD to the local llm-d checkout. OUT is a new scratch directory.

```bash
export PYTHONDONTWRITEBYTECODE=1 PYTHONPATH="$BENCH" SMOKE_BENCHMARK="$BENCH"
unset HF_TOKEN LLMDBENCH_HF_TOKEN HUGGING_FACE_HUB_TOKEN
"$PY" "$LLMD/.github/scripts/e2e/test_research_1525_ep2_smoke.py" -v
"$PY" "$LLMD/.github/scripts/e2e/research-1525-ep2-smoke.py" prepare --benchmark "$BENCH" --output "$OUT"
actionlint "$LLMD/.github/workflows/research-1525-nixl-smoke.yaml"
```

The retained RenderPlans run used a Python audit hook to reject DNS, socket connections and subprocesses other than Git revision inspection and Kustomize. It rendered 38 templates with zero errors. No deployment YAML or release receipt was emitted because no production pin file was supplied. The effective benchmark config disables standalone, ModelService and Kustomize deployment and selects an externally managed endpoint. The benchmark output is separate from the gated Kubernetes candidate.

The offline CRD check used the local F InferencePool v1 OpenAPI schema with Python jsonschema Draft 7. Kustomize rendering and targeted structural assertions covered built-in objects. The target cluster's admission, CNI, restartable init sidecar support and CRD CEL behavior remain untested.

Compilation and Bash parsing used Python compile and Bash -n. Existing sidecar Go regressions were attempted offline at the pinned router checkout using GOTOOLCHAIN=local GOPROXY=off GOSUMDB=off go test -mod=readonly ./pkg/sidecar/proxy. The installed Go 1.26.5 failed the project's 1.27.2 version check before compilation. The November 7 temporary toolchain/cache paths were absent.

The local tests, render and source checks did not run GPU or cluster operations. No real image, node, PVC or approval pins are included.
