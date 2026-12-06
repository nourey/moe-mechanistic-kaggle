# One-node H200 temporal decode experiment

The selected model is Qwen3-Next-80B-A3B-Instruct-FP8 at the existing immutable
revision. This candidate uses one two-GPU P group, then two independent two-GPU
D1/D2 groups on the same node. It preserves the HT producer, LL+DeepGEMM
decoders, ModelRunnerV1, async scheduling, CUDA Graph defaults, DBO on decode,
EPLB and prefix caching. Every feature remains subject to physical verification.
Private rank ports are used directly. The separate NIXL/Gateway procedure and
its historical gates remain in the repository.

## 1. Prepare on the operator host

Use the [shared build procedure](image/BUILDING.md) and the operator inputs in
the [root handoff](../../../HANDOFF.md). Rebuild the image from the reviewed
checkout so it includes the external connector and temporal observers. Record the image digest and
build/patch receipts. Verify native DeepEP, DeepGEMM, CUDA/NCCL/NVSHMEM and model
imports. The CPU operator needs Python 3.12+, `httpx`, `datasets` and the
model's compatible `transformers` tokenizer. Freeze and retain those versions.

```bash
E=/absolute/path/to/new-evidence-directory
mkdir "$E"
python -m h200_research.temporal template --base deploy/openshift/h200/config.example.json --output "$E/site.json"
python -m h200_research.operator verify-model --target /absolute/path/to/next-fp8
python -m h200_research.temporal corpus --config "$E/site.json" \
  --model-path /absolute/path/to/next-fp8 --dataset-revision "$ULTRACHAT_COMMIT" \
  --discovery 1 --validation 1 --qualification 4 --output "$E/corpus.json"
python -m h200_research.temporal render --config "$E/site.json" --phase producer --output "$E/producer"
kustomize build "$E/producer"
```

Before corpus/render, fill the generated site config with the dedicated
namespace, single H200 node, reviewed research image and patch/build digests,
SA/SCC/observation Secret, model claim/hash and reviewed CPU, RAM, shared
memory and ephemeral storage limits. For the experiment add a separate writable
state PVC, a fresh `temporal.store_id`, and a reviewed per-rank CPU tier byte
limit. Both consumer Pods must be able to mount the same PVC on that node.
Record filesystem type, available space, expected state footprint, actual
local GPU fabric and private rank access. The temporal renderer omits EPP,
Gateway, sidecar, benchmark image and UCX inputs. The point of this run is
native filesystem restore. The original P/D deployment has its own inputs.

Model verification and corpus preparation require the model manifest and
tokenizer files on the executing filesystem. If the model PVC is reachable
only in an approved CPU preparation Pod, run those commands there with the
same checkout, dependencies and site config. Copy the manifest and frozen
`corpus.json` back to the operator host; render on the host.

Use `--candidate` to render unresolved templates offline. The renderer adds a
scheduling gate when inputs are unresolved. Always use a final render without
`--candidate` for reviewed deployment. Before creating resources, confirm context,
namespace access, actual four free full H200s, PVCs and SCC admission. Check
`oc auth can-i` for the named resources, Pod exec/port-forward/logs and deletion
of these owned resources. Review server-side dry runs of the overlay and the
serving Pod spec (including SCC). These live checks need explicit infrastructure
authorization. The renderer itself performs no cluster operations.

The command above prepares the six-prompt physical qualification corpus. After
review, prepare a separate frozen corpus with `--discovery 512 --validation 64
--qualification 4` for discovery and later validation. The selection takes the first user turn,
applies the pinned chat template, removes duplicate token sequences and
samples a fixed-seed bounded scan. Over-context samples are excluded whole.
Qualification and validation inputs are disjoint from discovery. If reference
generation naturally ends at Y1, the raw receipt is preserved and preparation
stops. The filesystem connector needs a later native step for prompt-end CoW
on this path. Do not suppress EOS or replace a row during a measured run.

## 2. Authorized producer and handoff

Create only the reviewed producer overlay. A worked shell uses the approved
`oc` context and sets `NS`, `RUN` and `STORE_ID` from the reviewed config.
Use private local forwards or direct private service addresses. The producer
endpoint JSON is `{"p":["http://127.0.0.1:18000","http://127.0.0.1:18001"]}`
when using the example forwards. Use a separate terminal for each forward.

```bash
oc -n "$NS" create -k "$E/producer"
oc -n "$NS" wait --for=condition=Ready "pod/$RUN-p-0" --timeout=1800s
oc -n "$NS" port-forward "pod/$RUN-p-0" 18000:8000 18001:8001
```

Query `/health` on both forwarded P ports before producing. Capture the effective
runtime inside this Pod with the [runtime probe below](#effective-runtime-probe)
before the producer is stopped.

```bash
for port in 18000 18001; do
  curl --noproxy '*' --fail --silent --show-error --max-time 10 "http://127.0.0.1:$port/health" || exit 1
done
```

For each live client command, first pass `--checkpoint` in place of
`--authorization`. Save its output as the `checkpoint` value in a separate
owner-reviewed JSON record containing `approved: true`, `reviewer` and
`expires_utc` (an ISO-8601 UTC timestamp). Preserve the records with evidence.
Credentials remain in authorized environment variables, never in a bundle.

```bash
python -m h200_research.temporal produce --config "$E/site.json" --corpus "$E/corpus.json" \
  --endpoints "$E/p-ranks.json" --output "$E/references.json" --authorization "$E/produce-approval.json"

# Evaluate files on the same mount after the native stores have drained.
oc -n "$NS" cp "$E/site.json" "$RUN-p-0:/scratch/site.json"
oc -n "$NS" cp "$E/corpus.json" "$RUN-p-0:/scratch/corpus.json"
oc -n "$NS" cp "$E/references.json" "$RUN-p-0:/scratch/references.json"
oc -n "$NS" exec "$RUN-p-0" -- python -m h200_research.temporal seal-store \
  --config /scratch/site.json --corpus /scratch/corpus.json --references /scratch/references.json \
  --native /evidence --store-path "/persistent/$STORE_ID" --output /scratch/store-seal.json
oc -n "$NS" cp "$RUN-p-0:/scratch/store-seal.json" "$E/store-seal.json"
```

The store seal joins every original prompt to applied native grants and
successful exact-boundary writes of every cache group. It hashes earlier
observed prompt-state files as well. Client completion can precede filesystem
completion. If the seal reports pending stores, allow up to 45 seconds for
native progress and try sealing again before deleting the producer. Do not
resubmit requests to advance the store. Stop if any group, hash or prompt is
missing or a filesystem write failed. Freeze the persisted files independently
of Pod lifetime. [Flush both private P rank listeners](../../../docs/research/moe-autoscaling/NATIVE_OBSERVATION_QUALIFICATION.md#flush-private-rank-observation-evidence)
before collection or deletion. Retain the receipts and check their pending,
error and drop fields. Only retry after native progress; missing or incomplete
captures leave the mechanism unverified. Capture the Pod UID, per-rank UUIDs
and logs. Use approved cluster logging for shutdown lines after Pod deletion.

```bash
mkdir -p "$E/native/p"
oc -n "$NS" cp "$RUN-p-0:/evidence/." "$E/native/p"
oc -n "$NS" logs "$RUN-p-0" > "$E/producer-server.log"
```

After deleting only the owned producer overlay, wait for the Pod to disappear
and have the infrastructure owner record both producer GPU UUIDs released.
Retain the actual release and storage evidence. Create `release.json` from that
review with `node`, `producer_uid`, `producer_absent: true`,
`released_gpu_uuids` (the two original full GPU UUIDs), `reviewer`,
`evidence_sha256` (actual release evidence digest), and `store_sha256` (the
canonical JSON digest of `store-seal.json` using `h200_research.contract.digest`).
The release record is an operator attestation backed by those artifacts.

```bash
oc -n "$NS" delete -k "$E/producer" --wait=true
oc -n "$NS" wait --for=delete "pod/$RUN-p-0" --timeout=180s
python -m h200_research.temporal handoff --config "$E/site.json" --store "$E/store-seal.json" \
  --release "$E/release.json" --output "$E/handoff.json"
python -m h200_research.temporal render --config "$E/site.json" --phase consumers \
  --handoff "$E/handoff.json" --output "$E/consumers"
kustomize build "$E/consumers"
```

Retain the sealed store or a byte-verified storage snapshot before consumers
start. The native filesystem tier can write additional checkpoints during
restore. Fresh matched arms must start from independent writable copies of
the same sealed state and with fresh consumer processes.

## 3. Authorized four-rank physical qualification

```bash
oc -n "$NS" create -k "$E/consumers"
oc -n "$NS" wait --for=condition=Ready "pod/$RUN-d1-0" "pod/$RUN-d2-0" --timeout=1800s
# Run these two port forwards in separate terminals.
oc -n "$NS" port-forward "pod/$RUN-d1-0" 18200:8200 18201:8201
oc -n "$NS" port-forward "pod/$RUN-d2-0" 18300:8200 18301:8201
```

Set `decode-ranks.json` to
`{"d1":["http://127.0.0.1:18200","http://127.0.0.1:18201"],"d2":["http://127.0.0.1:18300","http://127.0.0.1:18301"]}`
for these forwards. Each case keeps its producer's DP rank index. Decode
receives only original IDs and Y1. The 256-token total cap leaves up to 255
consumer tokens. Natural EOS is enabled. At qualification the subsequent
token IDs, final reason and sampled log probabilities must match the
reference within the existing absolute tolerance.

Before qualification, query `/health` on **each** private forwarded rank port
and retain the results. The Kubernetes Pod probe checks rank 0 only.

```bash
for port in 18200 18201 18300 18301; do
  curl --noproxy '*' --fail --silent --show-error --max-time 10 "http://127.0.0.1:$port/health" || exit 1
done
```

### Effective runtime probe

While each owned P, D1 and D2 Pod exists, capture the effective runtime from
its container using the command below with `POD` set to that Pod's name. Copy
the probe and logs before deleting the Pod. Cross-check actual GPUs, driver and
fabric with the site's device receipts. Read the JSON `status` and `checks`
alongside the import errors and runtime pins. CLI completion alone does not
establish imports, kernels or communication.

```bash
oc -n "$NS" exec "$POD" -- python -m h200_research runtime-probe --output /evidence/runtime.json
```

```bash
oc -n "$NS" cp "$E/store-seal.json" "$RUN-d1-0:/scratch/store-seal.json"
oc -n "$NS" exec "$RUN-d1-0" -- python -m h200_research.temporal verify-store \
  --store /scratch/store-seal.json --store-path "/persistent/$STORE_ID" --output /scratch/verified.json
oc -n "$NS" cp "$RUN-d1-0:/scratch/verified.json" "$E/store-verified.json"
python -m h200_research.temporal qualify --config "$E/site.json" --corpus "$E/corpus.json" \
  --references "$E/references.json" --store "$E/store-seal.json" --handoff "$E/handoff.json" \
  --store-verification "$E/store-verified.json" \
  --endpoints "$E/decode-ranks.json" --output "$E/q-client.json" --authorization "$E/qualify-approval.json"
```

After native drain, [flush each private D1/D2 rank listener](../../../docs/research/moe-autoscaling/NATIVE_OBSERVATION_QUALIFICATION.md#flush-private-rank-observation-evidence)
before copying. Keep the pending/error/drop receipts and any incomplete frames.

```bash
mkdir -p "$E/native/d1" "$E/native/d2"
oc -n "$NS" cp "$RUN-d1-0:/evidence/." "$E/native/d1"
oc -n "$NS" cp "$RUN-d2-0:/evidence/." "$E/native/d2"
python -m h200_research.temporal audit-qualification --config "$E/site.json" \
  --references "$E/references.json" --store "$E/store-seal.json" --clients "$E/q-client.json" \
  --native "$E/native" --output "$E/q-state.json"
```

`STATE_PASS` requires four distinct H200 workers, coherent FA/GDN geometry,
source/target rank, full prompt-end file-to-GPU joins, zero original prompt
grants, real Y1 input and initial single-token GDN decode. Separately collect
the existing native capture/flush/profile evidence for actual EP collectives,
FP8 GEMM, selected DeepEP path, CUDA Graph, DBO and EPLB. The
[existing native observation procedure](../../../docs/research/moe-autoscaling/NATIVE_OBSERVATION_QUALIFICATION.md)
describes the mechanism receipts. Use its dispatch/combine, kernel, routing,
DBO and EPLB checks and the existing read-only flush against each underlying
decode rank. The NIXL qualification and P/D Gateway checks are for the separate
streaming experiment. Sparse traffic may not exercise DBO or trigger an EPLB
map change. Record coverage and separately qualify any requested feature under
the native triggering conditions before interpreting a discovery run.

## 4. Bounded pilot, discovery and matched intervention

After state and mechanism review, start with a short backed-off single-rate
pilot of unique discovery prompts, recording native restore time and offer
lateness. Increase rates only within reviewed safety, capacity and time
limits. Freeze the low, medium, higher and reduced positive rates based on
observed backlog and service. The final drain has zero offers. A calendar
fails if it would reuse a prompt, and the driver flags client safety limits
separately from native queueing. Save the pilot receipt and rate rationale.

```bash
python -m h200_research.temporal calendar --config "$E/site.json" --corpus "$E/corpus.json" \
  --partition discovery --rates "$REVIEWED_RATES_COMMA_SEPARATED" --seconds "$PLATEAU_SECONDS" \
  --drain "$DRAIN_SECONDS" --output "$E/discovery-trace.json"
python -m h200_research.temporal replay --config "$E/site.json" --corpus "$E/corpus.json" \
  --references "$E/references.json" --store "$E/store-seal.json" --handoff "$E/handoff.json" \
  --store-verification "$E/store-verified.json" \
  --qualification "$E/q-state.json" --trace "$E/discovery-trace.json" --endpoints "$E/decode-ranks.json" \
  --arm discovery --output "$E/discovery-client" --authorization "$E/discovery-approval.json"
```

Start the metrics window in **another terminal** so it overlaps replay. Save
DCGM and profiler exports separately. Keep the actual measurement coverage.

```bash
python -m h200_research.temporal metrics --endpoints "$E/decode-ranks.json" \
  --seconds "$METRICS_SECONDS" --interval "$METRICS_INTERVAL" --output "$E/rank-metrics"
```

Drain and flush the rank observers after replay, then copy the complete native
evidence before analyzing on the host.

```bash
python -m h200_research.temporal analyze --trace "$E/discovery-trace.json" \
  --references "$E/references.json" --store "$E/store-seal.json" --client "$E/discovery-client" \
  --native "$E/native" --slo deploy/openshift/h200/slo.proposed.json --output "$E/discovery-analysis.json"
```

Replay approval additionally contains `physical_mechanism_evidence` referencing
reviewed captures for EP communication, selected kernel/backend, graph/DBO/EPLB
coverage and observation settings. Check per-plateau sends and generated
tokens, terminal accounting, per-rank `/metrics`, and native acceptance →
file promotion → GPU load → first grant separates delivery from decode. Compare
request TPOT and restore wait to scheduler and native execution traces. A
throughput plateau while state delivery starves workers is insufficient
evidence of decode saturation. Throughput counts only new consumer tokens.
The proposed SLO is unapproved; the report keeps SLO-goodput undefined.

For a later reviewed matched pair, use one frozen validation calendar in both
fresh standups. Replace `--arm discovery` with `--arm control` or
`--arm treatment` and add an identical zero-based
`--activate-at-plateau REVIEWED_INDEX` to both. D2 remains resident. Control
logs the intervention boundary and continues D1 traffic. Treatment changes
new planned bindings only. It alternates D1/D2 independently for each producer
rank index. Preserve fresh-store and GPU allocation receipts, identical observer
config, and separate approvals. Neither a user-facing effective RPS threshold
nor a predictive signal is preselected.

After auditing both arms, compare them offline:

```bash
python -m h200_research.temporal compare --control "$E/control-analysis.json" \
  --treatment "$E/treatment-analysis.json" --output "$E/matched-contrast.json"
```

## 5. Collect, stop and verify

On failure or success, preserve per-rank logs, Pod/placement/image/device
identity, native captures, client requests, failed attempts, metrics and
profile evidence. The archive contains state hashes and receipts. Keep
large state payloads and credentials outside it. Clean up only the labeled,
reviewed overlay after comparing resource UIDs to the creation receipts.
Confirm device release and retain the model and state PVCs.

```bash
python -m h200_research.temporal package --evidence "$E"
python -m h200_research.operator verify --archive "$E.zip" --checksum "$E.zip.sha256"
oc -n "$NS" delete -k "$E/consumers" --wait=true
```
