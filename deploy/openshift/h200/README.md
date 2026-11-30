# H200 / OpenShift physical research execution candidate

External operators should start with [OPERATOR.md](OPERATOR.md). It binds the
same Stage 1 deployment and evidence tools into a checkpointed handoff.

**2026-11-29. Local implementation, not physical qualification or execution approval.**
Do not run the cluster/GPU commands below until the owner reviews them, the
administrator supplies the site inputs and an allocation/budget is explicitly approved.
The checked-in example cannot pass final validation or schedule GPU Pods.

**2026-11-30 supplement:** bounded native observation producers and an isolated
11-file vLLM patch are now implemented and CPU-checked. The former missing producer
is no longer only a source opportunity. Actual H200 graph/DBO/EPLB/FP8/hybrid
correspondence remains unqualified. Use the exact
[native qualification sequence](../../../docs/research/moe-autoscaling/NATIVE_OBSERVATION_QUALIFICATION.md)
before full E0 discovery. Earlier `eb1952f` validation remains historical evidence.

## Selected physical regime

Primary: `Qwen/Qwen3-Next-80B-A3B-Instruct-FP8`, revision
`c5f5f263bdd5cc134092897864e8905d8fe7b928`. Native checkpoint FP8 routed weights,
BF16 unquantized modules; `--dtype bfloat16` does **not** turn this into BF16 weights.
Do not add online `--quantization fp8`, change the checkpoint, or assume identical
FP8 implementations from the model name. Each group is TP1/PP1/DP2 with EP enabled:
two request-owning ranks and one independent EP2 world in one Pod.

H200's documented 141 GB class memory makes BF16/EP2 a credible **separate** option:
source-based per-rank weight floors are about 76.4 GiB BF16 and 38.8 GiB FP8,
before runtime/cache/graph/workspace overhead. These are not measured residency.
Keeping FP8 preserves the previously selected serving regime and its relevant
quantized kernels. A later BF16/EP2 comparison can isolate precision without the
old BF16/EP4 topology confound. H200 form factor, usable memory and fabric remain
administrator/physical facts, not guarantees inferred from this estimate.

| Stage | Placement | Serving request | Allocation |
|---|---|---|---|
| 1 discovery | P and D1 on the same explicit four-GPU node | 2+2 full GPUs | four GPUs, no D2 |
| 2 validation/intervention | P/D1 stay on primary; D2 EP2 on secondary | 2+2+2 full GPUs | six active, possibly eight reserved |

Stage 1 is not the matched control for Stage 2. Both later E0/E1 arms must have the
same six resident GPUs, same placement and resource competitors; only new-binding
D2 eligibility changes. Requalify all eight P-to-D rank paths, particularly the
cross-node D2 paths. Placement/transport is an effect modifier. A relocation
diagnostic can separate attribution, but is not mandatory for the total effect
of a correctly matched fixed-placement intervention.

P uses legacy DeepEP HT; decode uses legacy LL + DeepGEMM + DBO. APC, chunked
prefill, async scheduling, EPLB and hybrid-state behavior are retained. Native
safety decisions remain authoritative: HT/DP can disable graphs; legacy DeepEP
can disallow shared overlap; Next DBO uses V1, not incompatible V2. None of these
flags prove actual execution or excitation. MTP/Thinking are separate unqualified
branches, not silently enabled. No eager/Triton/AGRS substitute is offered.

## Immutable build and local preparation

Use `runtime.lock.json`, not the older llm-d guide's vLLM 0.23 image. Candidate
base is the recorded Linux/amd64 vLLM 0.31.0 digest. Source pins cover vLLM,
legacy DeepEP, vLLM's DeepGEMM fork and NIXL. CUDA 13.0.3, torch 2.13.0,
NCCL 2.30.7, NVSHMEM 3.3.24 and NIXL 1.4.1 are required build inputs.
Exact UCX build, optional native packages, derived image, sidecar, EPP and
benchmark **digests/SBOM are not supplied or claimed qualified**.

The base image may lack required optional native modules. An authorized Linux
builder must check this before serving; no pip-latest repair or disabled-feature
fallback. Driver requirement for the native CUDA 13.0.3 regime is R580 or newer
(Linux compatibility floor 580.126.20); record the actual driver/toolkit/runtime.

```bash
# Local CPU/offline only; no cluster contact.
python3 -m unittest -v tests.test_h200_contract tests.test_h200_workload tests.test_h200_native
python3 -m h200_research validate --config deploy/openshift/h200/config.example.json --candidate
python3 -m h200_research render --config deploy/openshift/h200/config.example.json --candidate --output /tmp/h200-review
kustomize build /tmp/h200-review
# Use Python >=3.14 with PyYAML/Jinja2/pydantic for the pinned benchmark.
python3.14 -m h200_research benchmark-render --benchmark-dir /path/to/llm-d-benchmark --output /tmp/h200-benchmark
```

`benchmark-render` actually calls pinned RenderSpecification + RenderPlans for
E0-A/B with all deployment engines disabled and an external Gateway. It denies
network/cluster/subprocess activity during rendering. Generated default sanity
profiles, auxiliary templates and nightly benchmark placeholders are **not** the
scientific workload and must not be applied or executed as the E0 experiment.
The exact-calendar adapter below preserves explicit offer IDs/times missing from
that default profile. Existing benchmark reporting/standup integration is reused;
there is no new CI or autoscaler. Full CLI run/teardown was not executed locally.

Only after approval, on a trusted Linux image builder (not this task):

```bash
/approved/python deploy/openshift/h200/image/build_context.py --runtime-lock deploy/openshift/h200/runtime.lock.json --native-patch deploy/openshift/h200/image/patches/native-observation.patch --native-manifest deploy/openshift/h200/image/patches/manifest.json --output /approved/h200-image-context
docker build --network=none --platform linux/amd64 -t REVIEWED_REGISTRY/research:REVIEWED_TAG /approved/h200-image-context
# Record pushed immutable digest, SBOM, wheel/source hashes, UCX build and plugin source hashes.
# Do not use the tag in config.json; enter the immutable digest after review.
```

The image hash-verifies/applies the isolated native observation patch and installs
only this observation package over the pinned base, excluding unrelated dirty
OLMoE/Qwen adapters. Installed source hashes are checked again before model load.
Use [the sealed build/receipt procedure](image/BUILDING.md); constructors do not
download dependencies. Actual image-native imports/CLI and optional native kernel
availability remain unverified. A build failure must not be repaired by a latest
package substitution or disabled optimization.

## Administrator inputs and storage

Fill a private copy of `config.example.json`. Required: dedicated namespace/SA,
actual primary/secondary hostname, full H200 allocation, CPU/RAM/shm/ephemeral
budgets, SCC use grant, image pull access/digests, model PVC/manifest hash,
GatewayClass/private endpoint, monitoring/profiling policy, exact UCX/build receipt,
fabric/NAD/device permissions and a per-run observation credential Secret.
See `admin-requirements.json`; no cluster-admin or infrastructure address is assumed.

Serving requests arbitrary non-root UID, RuntimeDefault, no host IPC/network/PID,
no privileged/hostPath; drop ALL and request IPC_LOCK only. The administrator must
review the narrow SCC grant; do not substitute privileged SCC.
The approved SCC must also supply a valid namespace fsGroup/supplemental-group
policy so the arbitrary UID can write scratch/evidence/shm emptyDirs and read the
model PVC. Check actual admitted securityContext and write access before loading;
this overlay does not invent a fixed UID/GID or promise volume permissions.
GPU Operator, DCGM and developer-profiler privileges are separate. Optional PodMonitor requires
existing user-workload monitoring/CRD; no monitoring installation is attempted.

Prepare the read-only model PVC in an approved CPU download Pod or mounted host:

```bash
python -m h200_research model-prepare --target /models/next-fp8
python -m h200_research prepare-corpus --source deploy/openshift/h200/corpus.example.jsonl --model-path /models/next-fp8 --output corpus.json
```

This is an approximately 80 GB-class weight download, not executed here. The
manifest hashes every selected file at the pinned HF revision. Enter the actual
`MODEL_MANIFEST.json` SHA-256 in config. Stage 2 needs cross-node RWX or a separately
reviewed identical per-node copy. Serving mounts it read-only; no weights enter Git.

## Reviewed OpenShift standup and qualification commands

Commands in this section are **proposed, not executed**. Use a reviewed private
`config.json`; never remove candidate scheduling gates to bypass missing inputs.
Credentials stay in Secret/file/environment, never CLI output, Git or evidence.

```bash
python -m h200_research validate --config config.json
python -m h200_research render --config config.json --output run-overlay
python -m h200_research commands --config config.json --output run-overlay
oc auth can-i create statefulsets.apps -n RESEARCH_NAMESPACE
oc apply --dry-run=server -n RESEARCH_NAMESPACE -k run-overlay
oc apply -n RESEARCH_NAMESPACE -k run-overlay
oc rollout status -n RESEARCH_NAMESPACE statefulset/RUN_ID-p --timeout=30m
oc rollout status -n RESEARCH_NAMESPACE statefulset/RUN_ID-d1 --timeout=30m
```

The overlay renders one EPP replica, Gateway, FailClose InferencePool on 8000/8001,
`/v1` HTTPRoute and P/D Pods. Decode sidecar forwards 8000/8001 to 8200/8201.
Stage-1 EPP uses ordinary llm-d P/D profiles and queue/max-score selection, **not**
the six-member research authority or its deterministic picker. Validate that exact
configuration in the chosen EPP build. Actual owners/distribution must be measured;
balanced ownership is not guaranteed by this policy. This policy difference must
be reviewed/frozen before E0-A; do not describe queue selection as fixed round robin.
Stage-2 D2 is resident but excluded from this static E0 pool. No selector-edit,
new eligibility algorithm or E1 activation command is supplied. The accepted Real
authority/live-readiness integration remains required for later atomic intervention.

After rollout, gather Pod UID, rank listeners, actual imageID, GPU UUID/memory/MIG
mode and topology before any load. Within each approved serving Pod, run:

```bash
python -m h200_research runtime-probe --output /evidence/runtime.json
```

It checks imports/versions/legacy `deep_ep.Buffer`, CUDA availability and retains
raw nvidia-smi/topology/UCX/nvcc output. It does not prove kernels, model residency,
collectives, NIXL or hybrid continuation. Use `oc exec` only for run-owned Pods.
Fill `endpoints.json` from the actual Pod records: P direct 8000/8001, D underlying
8200/8201; never confuse these with D sidecar addresses.

```bash
python -m h200_research qualify-pairs --config config.json --authorization qualification-authorization.json --endpoints endpoints.json --corpus corpus.json --output evidence/pairs.json
python -m h200_research sample-metrics --endpoints endpoints.json --seconds 60 --interval 2 --output evidence/metrics
python -m h200_research collect --config config.json --output evidence/native-collection
python -m h200_research qualification-report --config config.json --pairs evidence/pairs.json --native RAW_NATIVE_JSONL_FILES --runtime P_RUNTIME_JSON D1_RUNTIME_JSON --output evidence/qualification.json
```

Authorization must explicitly name run/config hash, scope `qualification`, owner
approval and expiry. Pair command follows the upstream NIXL proxy protocol through
the exact direct frontend ports; retains all four Stage-1/eight Stage-2 paths.
HTTP status/output is not a completed READ proof, and this direct probe is not
Gateway/sidecar-path qualification. Retain the separate Gateway request evidence.

Physical acceptance needs all of: distinct full H200 UUIDs, model file/dtype and
actual rank kernel/world witnesses, GPU expert dispatch/combine dependencies,
request/engine-qualified completed KV READ with positive bytes and error deltas,
FA+GDN state receipt and correct decode continuation, expected trailing token
versus full-prompt fallback, every required rank pair, actual Gateway/sidecar route,
terminal/release accounting and no observer corruption. Use a bounded approved
Nsight/CUPTI window if required, preserving optimized execution and DCGM policy.
PodReady/class names/HTTP200 are insufficient. On failure, collect before cleanup.

## E0-A / E0-B calendar and execution

Rates, durations, repetitions, warmup/prehistory and safety bounds are operational
owner choices **after** a bounded pilot, not invented capacity/SLO thresholds.
Use observed accepted work/progress/backlog to choose a bracket. If P or NIXL binds
before D, record that; do not call it decode capacity. Stop on client pacing cap,
rank/transfer fault, identity/accounting drift, unsafe memory or unbounded drain.

```bash
# R_LOW/R_MID/R_HIGH/PLATEAU_SECONDS/MAX_REQUESTS must be reviewed actual values.
python -m h200_research freeze --corpus corpus.json --mode E0-A --rates R_LOW R_MID R_HIGH R_LOW --seconds PLATEAU_SECONDS --max-requests MAX_REQUESTS --output trace-a.json
python -m h200_research freeze --corpus corpus.json --mode E0-B --rates R_QUIET R_TRANSIENT R_SUSTAINED R_QUIET --seconds PLATEAU_SECONDS --max-requests MAX_REQUESTS --output trace-b.json
python -m h200_research replay --config config.json --trace trace-a.json --authorization e0-authorization.json --qualification reviewed-qualification.json --output evidence/e0-a-rep1
python -m h200_research replay --config config.json --trace trace-b.json --authorization e0-authorization.json --qualification reviewed-qualification.json --output evidence/e0-b-rep1
python -m h200_research analyze --run evidence/e0-a-rep1 --slo deploy/openshift/h200/slo.proposed.json --native RAW_NATIVE_JSONL_FILES
python -m h200_research pack --root evidence
```

The checked-in SLO is a **proposal**: valid terminal completion AND TTFT AND mean
TPOT, all planned offers denominator, fixed follow-up; numeric values unapproved.
Unknown/coalesced token delivery remains UNKNOWN; undefined SLO yields UNDEFINED,
not zero goodput. TTFT here is client first delivered content; native progress and
effective GPU completion use separate clocks/events. Censored/failed/unsent work
is retained. An open-loop safety cap invalidates capacity inference, not the ledger.

E0-A uses fixed token length/content cycle and natural output stopping; E0-B mixes
short/long/shared-prefix content and variable output caps. The example repeated
prefix is 2048 actual token IDs after tokenization; actual APC reuse and GDN
checkpoints must still be observed. These synthetic families are not production data.
Keep independent runs/prehistory/warmups and matched `reference`/`diagnostic` observer
conditions; do not compare their timings as identical instrumentation. No overhead
equivalence is claimed before physical comparison. Frozen schedules are never
regenerated from the outcome of a replay.

### Current hard observation gate

The automatic qualification report intentionally stops at PARTIAL/BLOCKED: it
does not infer expert execution, hybrid transfer or critical paths from metadata.
`replay` requires an independently reviewed physical `FULL_PASS` qualification for
the same config; the current tool does not fabricate such a release. **Do not edit
PARTIAL to FULL_PASS to run discovery.** Native `--enable-return-routed-experts`
requires V2 and rejects NIXL, while the selected Next DBO path needs V1. That flag
is not enabled, the guard is not bypassed and natural optimizations are not disabled.
The current observer provides owner/grants/KV/host submission/application and V1
batch-row correspondence; per-ubatch routing/placement/expert/dependency attribution,
EPLB effective-map events and FA/GDN transfer joins remain UNVERIFIED. A bounded
backend-specific native producer/qualification is needed to close those links.
This is a genuine mechanistic E0 blocker, not a reason to rerun OLMoE or build a
generic collector. Authorized model/rank/path qualification can proceed first.

## Evidence collection and bounded cleanup

`collect` selects only this namespace/run, retains full command/log failures and
checks Pod UID again after copying. It does not query Secrets. Evidence emptyDir
must be copied **before** deletion/restart. `/research/observations/flush` is a
private authenticated fixed RPC snapshot; it neither stops writers nor proves
GPU/scheduler drain. Kernel counts and observer-instance UUID are not request/Core
attestation. Across nodes, monotonic clocks are incomparable until calibrated;
retain message dependencies and source/publication/fetch uncertainty.

```bash
oc get statefulsets,deployments,services,configmaps,inferencepools,gateways,httproutes -n RESEARCH_NAMESPACE -l research.llm-d.ai/run=RUN_ID -o json > evidence/owned-objects.json
python -m h200_research cleanup-plan --config config.json --objects evidence/owned-objects.json --output evidence/cleanup.json
# Review each URL/body. For each captured object only:
oc delete --raw REVIEWED_OBJECT_URL -f REVIEWED_DELETE_OPTIONS_JSON
```

DeleteOptions includes the captured UID precondition and Foreground propagation.
Never delete namespace/PVC/Secret/SA or wildcard foreign resources. Confirm owned
Pods have terminated, full GPUs released and no orphan process before reusing the
node. Cleanup failures invalidate a fresh-run claim and remain in evidence.

ZIP contains trace/config/source identity, client events, native JSONL, logs,
metrics/fetch receipts, runtime/Pod/GPU/model manifests, qualification, cleanup,
analysis and SHA-256 manifest. Keep credentials, kubeconfig, weights and private
site records out of public Git. No H200 run, model download, image build/push,
cluster operation or physical SLO/predictive benefit is claimed by this change.
