# Native EngineCore producer qualification

**Native execution BLOCKED.** The producer checkout is at vLLM 0.31.0 commit `db9527a46873454610df6dbedf79a36d6bf1a7f6`. All seven files match the accepted SHA-256 manifest. The accessible host is Darwin arm64 and its local Docker socket is absent. No Linux build target or GPU context, namespace and allocation was confirmed and authorized. Local Kubernetes configuration is not allocation evidence. No container, cluster or GPU command was executed. The retained Mac native test stopped during dependency imports and contributes zero native constructor or restart evidence.

## 1. Zero-GPU native gate

Use an approved native Linux x86-64 BuildKit builder with storage for the selected base layers, compiler outputs, and package cache. A compatible existing test image is preferable when its installed producer hashes match. Otherwise use the checkout's CPU test target. It installs vLLM's compiled CPU wheel, Python 3.12, PyTorch 2.13.0 CPU (plus its matched torchvision and torchaudio), the repo's native CPU/common requirements, and the CPU test requirements including pytest 9.1.0. The test also imports FastAPI and HTTPX from that resolved environment. The test stubs model/IO dependencies but instantiates the actual imported EngineCoreProc and invokes its direct utility handler. It needs no weights or accelerators. Install matched dependencies through the image recipe rather than upgrading isolated packages in the Mac environment.

Run from the approved Linux builder. Set QUAL to the directory containing this runbook and the approved producer manifest. Use the accepted seven-file patch if the destination checkout has only the pinned base. Do not apply it twice. A base package tag without the accepted source hashes is insufficient.

```bash
set -euo pipefail
: "${VLLM_SRC:?approved checkout with accepted producer patch}"
: "${QUAL:?directory containing this runbook and the SHA manifest}"
: "${OUT:?new private evidence directory}"
umask 077
mkdir -p "$OUT"
cd "$VLLM_SRC"
test "$(git rev-parse HEAD)" = db9527a46873454610df6dbedf79a36d6bf1a7f6
sha256sum -c "$QUAL/PRODUCER_SHA256SUMS"
docker buildx build --load --platform linux/amd64 \
  -f docker/Dockerfile.cpu --target vllm-test --build-arg PYTHON_VERSION=3.12 \
  --build-arg max_jobs=4 --metadata-file "$OUT/cpu-build.json" \
  -t wide-ep-vllm:031-producer-cpu-test .
docker image inspect wide-ep-vllm:031-producer-cpu-test > "$OUT/cpu-image.json"
docker run --rm --network none --entrypoint bash \
  -e PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 -e HF_HUB_OFFLINE=1 -e TRANSFORMERS_OFFLINE=1 \
  -v "$QUAL/PRODUCER_SHA256SUMS:/qual/expected:ro" \
  wide-ep-vllm:031-producer-cpu-test -euc '
    cd /vllm-workspace
    python3 - <<"PY"
import hashlib
from pathlib import Path
import sys
import torch
import vllm
import vllm.v1.engine.core as core
print(sys.version, torch.__version__, core.__file__)
for line in Path("/qual/expected").read_text().splitlines():
    expected, name = line.split(maxsplit=1)
    path = Path(vllm.__file__).parent.parent / name if name.startswith("vllm/") else Path(name)
    actual = hashlib.sha256(path.read_bytes()).hexdigest()
    if actual != expected:
        raise SystemExit(f"installed source hash mismatch: {name}")
print("Installed producer and test hashes match")
PY
    python3 -m pytest --noconftest -p no:cacheprovider \
      tests/v1/engine/test_enginecore_incarnation.py -v
  ' 2>&1 | tee "$OUT/native-producer-test.log"
```

Acceptance requires the checked-in native constructor test to execute and pass, along with the remaining cases. A passing constructor test qualifies the imported implementation with its CPU model/IO fixture. Live DP frontend routing and failure behavior still require the serving smoke. Record base and resolved image digests and wheel/runtime inventory. The repo recipe has floating upstream inputs, so a later build command alone cannot guarantee byte-identical images.

## 2. P+D1 GPU smoke after named approval

Use four dedicated candidate H100 80 GB GPUs. Keep both ranks of each DP2/EP2 group on one node with qualified peer access. Use distinct Pod network/IPC namespaces. Shared memory and host RAM must cover the pinned Qwen3-30B-A3B BF16 load. Freeze actual GPU UUIDs, node placement and the P→D network before running. Same-node and cross-node NIXL qualify only their measured transport. Stage the model and tokenizer at `ad44e777bcd18fa416d9da3bd8f70d33ebb85d39` and verify staged checksums.

Build the CUDA serving image from the same verified checkout or use the exact accepted image digest. The source Dockerfile defaults are Ubuntu 24.04, Python 3.12, CUDA 13.0.3, PyTorch 2.13.0, NCCL 2.30.7, DeepEP `d4f41e4e93`, NVSHMEM 3.3.24, and NIXL 1.4.1 with KV connectors installed. Use NVIDIA container GPU injection and a compatible Linux driver. NVIDIA lists 580.126.20 for the CUDA 13.0 Update 3 toolkit on Linux x86-64. Record the actual host driver and test compatibility. Freeze loaded NIXL/UCX/plugin versions, GPU P2P and the approved NIXL transport and NIC configuration. The Dockerfile's optional connectors setting is false by default.

```bash
# BUILD_BASE and FINAL_BASE are approved full image refs with @sha256 digests.
: "${BUILD_BASE:?approved pinned manylinux CUDA builder}"
: "${FINAL_BASE:?approved pinned Ubuntu CUDA runtime base}"
case "$BUILD_BASE,$FINAL_BASE" in *@sha256:*,*@sha256:*) ;; *) exit 2;; esac
cd "$VLLM_SRC"
test "$(git rev-parse HEAD)" = db9527a46873454610df6dbedf79a36d6bf1a7f6
sha256sum -c "$QUAL/PRODUCER_SHA256SUMS"
docker buildx build --load --platform linux/amd64 \
  -f docker/Dockerfile --target vllm-openai \
  --build-arg "BUILD_BASE_IMAGE=$BUILD_BASE" \
  --build-arg "FINAL_BASE_IMAGE=$FINAL_BASE" \
  --build-arg CUDA_VERSION=13.0.3 --build-arg PYTHON_VERSION=3.12 \
  --build-arg NCCL_VERSION=2.30.7 --build-arg DEEPEP_COMMIT_HASH=d4f41e4e93 \
  --build-arg NVSHMEM_VER=3.3.24 --build-arg INSTALL_KV_CONNECTORS=true \
  --metadata-file "$OUT/cuda-build.json" -t wide-ep-vllm:031-producer-q .
docker image inspect wide-ep-vllm:031-producer-q > "$OUT/cuda-image.json"
# On the authorized GPU host with its approved image already loaded.
: "${Q_GPU_UUIDS:?comma-separated approved physical GPU UUIDs}"
: "${Q_CUDA_IMAGE:?approved CUDA image ID or digest}"
nvidia-smi --id "$Q_GPU_UUIDS" --query-gpu=index,uuid,name,driver_version,memory.total --format=csv
nvidia-smi topo -m
docker run --rm --network none --runtime=nvidia -e "NVIDIA_VISIBLE_DEVICES=$Q_GPU_UUIDS" \
  --entrypoint python3 "$Q_CUDA_IMAGE" \
  -c 'import torch; print(torch.__version__, torch.version.cuda, torch.cuda.nccl.version()); assert torch.cuda.is_available()'
```

The existing benchmark overlay is a non-deployable source of exact intended args. Use a separately reviewed rendered Q manifest for the approved namespace with immutable image IDs, model access, startup deadline, two GPUs per Pod, IPC/network policy and the pinned F sidecar. Keep the candidate engine args from kustomization.yaml, including Python multi-port external LB, `deepep_high_throughput`, TP1/PP1/DP2/EP2, BF16 and serial NIXL READ with `kv_load_failure_policy=fail`. Set `VLLM_USE_RUST_FRONTEND=0`, keep developer RPC and response-body logging off, and set `VLLM_RESEARCH_ENGINECORE_TOKEN_FILE` to an operator-provisioned private token readable by the vLLM container user. A 0644/0440 file fails the producer's private-mode check. Use a fresh 32-byte hex token file per run, keep it out of stdout and arguments, and set the workload's approved readiness timeout. P+D1 is an isolated rank/sidecar smoke. The existing three-Pod Real E0 bootstrap requires all six endpoints.

```bash
# Only on the named authorized context and namespace, with the Q manifest approved.
kubectl --context "$Q_CONTEXT" -n "$Q_NAMESPACE" apply -f "$Q_MANIFEST"
kubectl --context "$Q_CONTEXT" -n "$Q_NAMESPACE" rollout status deployment/wide-ep-blis-p --timeout="$Q_STARTUP_TIMEOUT"
kubectl --context "$Q_CONTEXT" -n "$Q_NAMESPACE" rollout status deployment/wide-ep-blis-d1 --timeout="$Q_STARTUP_TIMEOUT"
# Supply exact Pod names and UIDs from the approved post-start identity record.
export Q_CONTEXT Q_NAMESPACE Q_RECEIPTS
"$QUAL/collect_pod.sh" P  "$Q_P_POD"  "$Q_P_UID"
"$QUAL/collect_pod.sh" D1 "$Q_D1_POD" "$Q_D1_UID"
```

Compare observed imageID to the approved platform image for each Pod and require four distinct nonces across the accepted rank rows. The helper requires two fresh challenges per rank and matching Pod/container metadata before and after the collection. Run the following manual negative and functional checks against the same approved test Pods. Replace environment values only from the reviewed identity receipt.

```bash
k=(kubectl --context "$Q_CONTEXT" -n "$Q_NAMESPACE" --request-timeout=20s)
# Rank 1 sent to the rank-0 underlying frontend must return 503.
set +e
"${k[@]}" exec -i "$Q_D1_POD" -c vllm -- python3 -I - 8200 1 \
  < "$QUAL/collect_rank.py" > "$OUT/wrong-rank.json"
result=$?
set -e
test "$result" -ne 0
jq -e '.http_status == 503 and .response == null' "$OUT/wrong-rank.json"
# Unauthenticated local challenge must return 401.
test "$("${k[@]}" exec "$Q_D1_POD" -c vllm -- curl -sS -o /dev/null -w '%{http_code}' \
  --max-time 5 -H 'Content-Type: application/json' -d '{}' \
  http://127.0.0.1:8200/internal/wide-ep/v1/enginecore-incarnation)" = 401

# Direct completions on each role's underlying ranks, then four serial sidecar P→D1 pairs.
printf -v prompt 'alpha beta gamma delta %.0s' {1..64}
body=$(jq -nc --arg prompt "$prompt" '{model:"Qwen/Qwen3-30B-A3B",prompt:$prompt,max_tokens:2,temperature:0,stream:false}')
for rank in 0 1; do
  for group in P D1; do
    pod="$Q_P_POD"; port=$((8000 + rank))
    if [[ "$group" == D1 ]]; then pod="$Q_D1_POD"; port=$((8200 + rank)); fi
    "${k[@]}" exec "$pod" -c vllm -- curl -fsS --max-time 15 \
      -H 'Content-Type: application/json' -d "$body" \
      "http://127.0.0.1:$port/v1/completions" > "$OUT/direct-$group-$rank.json"
    jq -e '.choices[0].finish_reason != null and .usage.completion_tokens > 0' \
      "$OUT/direct-$group-$rank.json" > /dev/null
  done
done
for p in 0 1; do for d in 0 1; do
  "${k[@]}" exec "$Q_D1_POD" -c vllm -- curl -fsS --max-time 15 \
    "http://127.0.0.1:$((8200 + d))/metrics" > "$OUT/p$p-d$d.metrics.before"
  "${k[@]}" exec "$Q_D1_POD" -c vllm -- curl -fsS --max-time 15 \
    -H 'Content-Type: application/json' \
    -H "x-llm-d-prefiller-host-port: $Q_P_IP:$((8000 + p))" -d "$body" \
    "http://127.0.0.1:$((8000 + d))/v1/completions" > "$OUT/p$p-d$d.json"
  jq -e '.choices[0].finish_reason != null and .usage.prompt_tokens > 16 and .usage.completion_tokens > 0' \
    "$OUT/p$p-d$d.json" > /dev/null
  # Poll metrics on the same direct D rank until its periodic publication deadline.
  # This first scrape is a receipt and may precede publication.
  "${k[@]}" exec "$Q_D1_POD" -c vllm -- curl -fsS --max-time 15 \
    "http://127.0.0.1:$((8200 + d))/metrics" > "$OUT/p$p-d$d.metrics.after"
done; done
```

Do not overlap pair requests. Wait for each isolated window's transfer metrics to publish before the next pair. Keep the sidecar's approved prefill allowlist and exact endpoints. Positive `vllm:nixl_bytes_transferred_count` and `_sum` deltas on the selected D rank plus zero failed transfer/notification increments and a valid response are evidence of completed NIXL work in that window. Require per-request producer descriptor, destination receipt/admission, and producer notification/release correlation before asserting the complete transfer lifecycle. A 200 or a nonce alone cannot establish it. For EP2 require runtime group/rank initialization receipts and observations showing both GPUs participate in model work in each group. Record both direct inference before/after probe and a flag-disabled reference smoke if claiming an on/off inference regression comparison.

**Failure/restart.** With a separate approved fault budget, stop ordinary traffic and record one D1 rank-1 nonce and its exact container ID, child PID, parent chain, and process start identity. In the disposable Pod, list processes with `kubectl exec ... -c vllm -- ps -eo pid,ppid,lstart,args` if available or inspect /proc. Identify the actual EngineCore_DP1 child under the rank-1 frontend before issuing a single `kill -TERM PID` via the existing authorized exec path. Keep a short probe loop against the old container running before the signal. Accept only 503 or lost listener/connection for the disconnected old instance. Capture supervisor and container status/logs including `kubectl logs POD -c vllm --previous` if restarted, and classify an unobserved outage as unobserved. The pinned supervisor starts its children once and tears them down on a child exit or unhealthy probe. Normal replacement belongs to the existing orchestrator. After bounded recovery, collect both fresh nonces at the same rank ports under the newly observed container/Pod identity. Require different affected core nonce. Abort on an old reply being accepted as a new incarnation. Preserve any terminal or unsuccessful attempts. No in-place hot restart or custom supervisor is used.

## 3. Resident-D2 functional gate

Add the second D Pod only after P+D1 passes. This requires two further approved GPUs for six total, and a new three-Pod bootstrap record. Repeat the four challenges and bracketing identity reads per Pod and require six distinct nonces at a common recorded E0 membership view. Check each D2 rank's model-serving and EP2 residency using isolated approved functional traffic outside measurement. Exercise the additional four P→D2 KV pairs only in separately authorized isolated Q traffic. While EPP is verified at E0, sample ordinary EPP-routed requests, verify D1 bindings and zero D2 dispatch, and retain a real NO_CHANGE receipt. Compare pre/post discovery identity and container metadata. Keep production ENABLE_D2 closed. This stage qualifies functionality and residency separately from intervention behavior.

Tag the run and outputs Q-FUNCTIONAL. Keep Q samples and fault/restart artifacts out of D1 calibration. Freeze D1-only calibration inputs separately. Reserve later independent intervention measurements with D2 already resident in both arms and no qualification/fault requests mixed into the measurement windows.

## Collection authority

Use a human operator or existing narrowly scoped subject with approved exec on named serving Pods and read permission for those Pods. Verify permissions with `kubectl auth can-i get pods/POD` and `kubectl auth can-i create pods/POD --subresource=exec` on the authorized context. Check the transport-specific GET permission too if its exec client uses GET. Exec is an operational privilege, so it belongs to a bounded Q session. No new Service, proxy route, public listener, persistent collector or Sidecar change is needed. The token remains in the container. This method establishes the collection path on paper only until run against the approved deployment.

Sources: [Kubernetes exec](https://kubernetes.io/docs/tasks/debug/debug-application/get-shell-running-container/) · [Named exec RBAC](https://kubernetes.io/docs/reference/access-authn-authz/rbac/#referring-to-resources) · [CUDA driver release table](https://docs.nvidia.com/cuda/archive/13.0.3/cuda-toolkit-release-notes/index.html#cuda-driver) · [NVIDIA container runtime check](https://docs.nvidia.com/datacenter/cloud-native/container-toolkit/latest/sample-workload.html)
