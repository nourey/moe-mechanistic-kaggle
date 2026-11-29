# #1525 four-GPU P+D1 physical smoke candidate

**Status on 2026-11-10** · Local candidate. GPU, cluster, G0 and allocation approval remain open. [Offline model-provenance recheck](artifacts/pd1-4gpu-recheck-20261110/RESULT.md) · [Original validation artifacts](artifacts/pd1-4gpu-candidate-20261110/)

Use a maintainer-operated disposable namespace on an approved existing cluster. The new benchmark overlay composes the six-rank base and removes D2, EPP and Gateway resources. The F sidecar performs serial NIXL P/D. A prefill-only InferencePool supplies its namespace-local SSRF allowlist. The explicit prefill header and decode listener independently address both ranks of each group. This route leaves the six-rank Real E0 bootstrap out of the first physical smoke.

The existing two-GPU Actions workflow remains a diagnostic fallback. Its driver and chart assume Qwen3-0.6B, one GPU per role and a single router-selected request. It also retains a zero infra ref. Actions can reuse the manual approval, protected environment and artifact patterns after this route is proven. That option requires reviewed caller/infra revisions and cluster credentials.

## Inputs for the maintainer

- Reserve four physical H100 80 GB candidate devices. Each P or D1 Pod needs two same-node SM90 devices with NVLink and bidirectional CUDA peer access. Pin one node per Pod. Confirm actual GPU/host memory, device access, billing unit and a time/retry ceiling. Same-node and cross-node P→D placement qualify only the tested layout.
- Supply immutable platform image digests and build receipts for Linux CUDA vLLM 0.31.0 at `db9527a46873454610df6dbedf79a36d6bf1a7f6` and the F routing sidecar at `3ee50d490cd99a5c7c1046b2171f4602e4c133b2`. The candidate recipe uses CUDA 13.0.3, PyTorch 2.13.0, NCCL 2.30.7, DeepEP `d4f41e4e93602a15e95f55f6ee8df8f1aaa0e4bb` with the legacy Buffer API, NVSHMEM 3.3.24, NIXL 1.4.1 and the exact UCX from the built image. Verify the host driver and build compatibility. [Pinned DeepEP requirements](https://github.com/deepseek-ai/DeepEP/tree/d4f41e4e93602a15e95f55f6ee8df8f1aaa0e4bb#requirements) · [CUDA driver table](https://docs.nvidia.com/cuda/archive/13.0.3/cuda-toolkit-release-notes/index.html#cuda-driver)
- Pre-stage the complete flat Qwen3-30B-A3B snapshot at `ad44e777bcd18fa416d9da3bd8f70d33ebb85d39` on a read-only claim accessible from both selected nodes. Supply hashes for the model and tokenizer configs, weight index and every shard. The driver checks the config and weight-index hashes against the [M0-002 source receipt](artifacts/m0-002-20261030/memory-worksheet.json). The engine verifies the immutable checksum manifest before starting, and collection checks the mounted manifest against the reviewed release. The BF16 weight floor is about 29.87 GiB/rank before KV and runtime workspaces.
- Provision `wide-ep-1525-pd1-smoke` with label `research.llm-d.ai/issue=1525`, a compatible InferencePool v1 CRD, restartable init sidecars, NVIDIA GPU scheduling and a CNI that enforces the proposed ingress isolation. Confirm NIXL connectivity for rank handshake ports 5600/5601 and the selected UCX data plane. Keep profiler listeners private. The runner needs namespaced create/get/list/delete for the rendered objects, Pod log/exec and Namespace/PVC reads.
- Close G0 and obtain a separate physical release, or record an explicit dated exception for this bounded diagnostic. Freeze Q-specific inputs, instrumentation, time and spending. The approval reference in the pin file records a human decision. It confers no permission itself.

Supply an operator-reviewed JSON pin file. The keys are `approval_reference`, `context`, `server` (HTTPS API endpoint), `namespace_uid`, `model_pvc`, `model_checksums` (multiline SHA-256 manifest), `shm_size`, `trace_size` (positive integer followed by Gi), `torch`, `cuda` (torch version string 13.0), `nccl`, `nixl`, `ucx` and `transport` (approved layout/data plane). Provide `nodes` with keys `p`, `d1`, `images` with keys `vllm`, `routing-proxy` and `revisions` with keys `benchmark`, `vllm`, `router`, `model`, `deepep`. Benchmark source is `dce3622d3af357ce528eebd5ae575c999cb8146b`. Use the exact pins above for the other sources. The tool emits only the gated candidate without a pin file. Real inputs must be reviewed before using the released render.

## One attempt after authorization

Set variables from the reviewed handoff. Use Python 3.14 with the benchmark renderer dependencies. Deploy only the separately reviewed deployment YAML. The benchmark plan is render evidence.

```bash
set -euo pipefail
: "${BENCH:?benchmark checkout with the reviewed overlay}"
: "${LLMD:?llm-d checkout with the reviewed driver}"
: "${PY:?Python 3.14 interpreter with renderer dependencies}"
: "${PINS:?operator-approved pin JSON}"
: "${OUT:?new evidence directory}"
export PYTHONPATH="$BENCH" PYTHONDONTWRITEBYTECODE=1
unset HF_TOKEN LLMDBENCH_HF_TOKEN HUGGING_FACE_HUB_TOKEN
smoke="$LLMD/.github/scripts/e2e/research-1525-ep2-smoke.py"
"$PY" "$smoke" prepare --benchmark "$BENCH" --pins "$PINS" --output "$OUT"
# Pause for manifest hash, source and cluster review before continuing.
ctx=$(jq -er .pins.context "$OUT/release.json")
ns=wide-ep-1525-pd1-smoke
k=(kubectl --context "$ctx" --namespace "$ns")
"$PY" "$smoke" check-access --output "$OUT"
finish() {
  local run_rc=$? cleanup_rc=0
  trap - EXIT
  "${k[@]}" get pods -o wide > "$OUT/final-pods.txt" 2>&1 || true
  for role in p d1; do
    "${k[@]}" logs "deployment/wide-ep-blis-$role" -c vllm --tail=2000 \
      > "$OUT/final-$role.log" 2>&1 || true
  done
  "${k[@]}" logs deployment/wide-ep-blis-d1 -c routing-proxy --tail=1000 \
    > "$OUT/final-d1-sidecar.log" 2>&1 || true
  "$PY" "$smoke" teardown --output "$OUT" || cleanup_rc=$?
  if (( run_rc != 0 )); then exit "$run_rc"; fi
  exit "$cleanup_rc"
}
trap finish EXIT
"${k[@]}" create -f "$OUT/deployment.yaml"
"${k[@]}" rollout status deployment/wide-ep-blis-p --timeout=22m
"${k[@]}" rollout status deployment/wide-ep-blis-d1 --timeout=22m
"$PY" "$smoke" collect --output "$OUT"
```

Use one authorized operator and an approved external wall-clock limit. On interruption or a cleanup conflict, reconcile the exact manifest and run label. Teardown checks namespace UID, manifest hash and resource ownership. It issues only named foreground deletes with UID and resource-version preconditions. It keeps ingress controls until run-owned Pods disappear.

## Acceptance

1. Both Pods are Ready with matching imageID, args and environment and no restart. Require four distinct SM90 physical GPU UUIDs, NVLink and peer access inside each Pod, the verified snapshot, each Pod's effective BF16 DP2 startup config and four direct rank completions. Require rank-labelled GPU kernel records for legacy DeepEP EP2 dispatch and combine on both ranks of both Pods. Keep profiling out of performance measurement.
2. Send four serial requests in order P0→D1-0, P0→D1-1, P1→D1-0 and P1→D1-1. Require rank-qualified EngineCore joins, matching source address and producer/consumer child IDs, READ completion, producer send/release, one completed transfer and positive bytes on the selected decode rank, unchanged peer counters, zero new transfer/notification errors and a terminal result. With prefix caching disabled and KV load failure set to fail, require remote-token admission covering the prompt. Stop at the first failed check and retain its artifacts.
3. Require zero remaining run-owned Pods and named resources. Retain pins, render, logs, traces, metrics, terminal receipts and failures. Exact UCX payload lane, Gateway/EPP, six-GPU residency and treatment remain outside this smoke's acceptance.

The local tests use synthetic runtime inputs. Actual rank log and profiler formats, GPU loading, EP2 and NIXL still require the first physical run.
