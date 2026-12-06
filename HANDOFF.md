# H200 OpenShift experiment handoff

**Start here.** The first target is a six-prompt producer run followed by four
isolated decode qualification cases. This handoff does not authorize cluster
access, allocation, spending or GPU execution. Obtain approval from the site
owner and research owner for the named run before live steps. This is the
single-node temporal filesystem experiment. Use `h200_research.temporal` for
its run phases. The older `h200_research` NIXL/Gateway run path, `h200_research.operator`
session driver, four/six-GPU concurrent P/D manifests, BLIS/Hosted paths and
Kaggle notebooks are separate experiments. The shared image, model, observation
and archive utilities named below are intentional exceptions.

## A. Research objective

For [llm-d autoscaling #1525](https://github.com/llm-d/llm-d-autoscaling/issues/1525),
measure how a real MoE decode group stops keeping up with increasing offered
work, then test whether pre-intervention observations predict the benefit of
admitting a second complete group better than simpler work-rate and rank-pressure
signals. Two independent EP2 groups separate adding a serving group from changing
the EP width. Keep both groups resident in both measured arms to isolate routing
eligibility from startup. Prefill runs earlier so the same four GPUs suffice and
decode pressure can be observed apart from concurrent prefill. Filesystem
delivery introduces its own constraint and is measured separately.

Sealed state reuse, valid accounting and comparable physical traces define a
successful experiment. Saturation may remain unobserved within the safe bounds.
D2 may help, have little effect or make results worse. A positive result, an
SLO threshold and a preferred signal are all open.

## B. Current implementation status

| Level | Evidence and limit |
| --- | --- |
| Physical, T4 only | Strict C passed 4/4 on the tiny FP16 Qwen3-Next DP2/EP2 fixture. The producer and workers exited and released GPU memory. A fresh process restored all 545 or 1,087 original tokens for both owners, processed Y1 using native GDN decode, recomputed zero original prompt tokens and matched reference Y2–Y8. The empty-store control recomputed the prompt. [Strict C result and archive SHA-256](next_persistence/README.md#2026-12-05-physical-strict-c-result). |
| CPU/static | Temporal checkpoint `8a64c60d020592a71a6f6971625ae240a870c1ff`. Both Kustomize candidates rendered with 2/4 GPU requests and blocked scheduling without site inputs. The focused run had 124 passes and four HTTP observer tests skipped for missing FastAPI. Store seals, restore joins, phase guards and frozen schedules were exercised locally. [Checkpoint record](docs/research/moe-autoscaling/RESEARCH_PROGRESS.md#2026-12-05--single-node-temporal-h200-candidate). |
| Pending, H200 | Derived image imports and residency; actual filesystem-to-GPU restore on the FP8 model, EP collectives, selected HT/LL and FP8 execution, CUDA Graph/DBO/EPLB coverage, observer overhead, discovery and the D2 contrast. `STATE_PASS` is only the state/continuation gate. |

Historical M1-002 remains `IN_PROGRESS` and G0 remains `NOT_ACCEPTED`. This handoff
grants no approval for those records or production `ENABLE_D2`.

## C. Active architecture

```text
One OpenShift node with four full H200 GPUs

P [TP1 / PP1 / DP2 / EP2, 2 GPUs]      state PVC + Y1 + reference outputs
  native OffloadingConnector  ------------------------>
  terminate P, prove both GPUs released                 |
                                                        v
D1 [TP1 / PP1 / DP2 / EP2, 2 GPUs]  <-- sealed native filesystem state
D2 [TP1 / PP1 / DP2 / EP2, 2 GPUs]  <-- same initial state, independent EP world
  both use StrictOffloadingConnector; direct private rank listeners
```

**Phase 1** produces native FA KV, GDN recurrent and convolution state through
the filesystem tier and generates an uninterrupted reference. Consumers get
original token IDs and Y1 only. They preserve the producer's DP rank index
because native filesystem identity is rank-specific. **Phase 2** performs
four-rank qualification, then uses D1 alone for the bounded pilot, rising and
falling offered rates and drain. **Phase 3** repeats one frozen validation
calendar on fresh pairs of resident groups. Control stays on D1. Treatment
alternates D1/D2 for new offers after a frozen boundary, separately for each DP
rank index. Existing requests retain their destination. This is a client-side
experiment binding through direct ranks. Its scope is resident capacity on one
node, with no production EPP command, live NIXL or inter-node transport.

## D. Infrastructure checklist

Fill one private `site.json` generated from
[the site template](deploy/openshift/h200/config.example.json). Use `stage: 1`
even for the D1/D2 phase because the temporal renderer owns the phase mapping.

| Mandatory input | Where to put it and how to verify it |
| --- | --- |
| Four free **full H200** devices, one Linux/amd64 worker node | `nodes.primary`, `gpu.resource=nvidia.com/gpu`, `gpu.mig=false`. Admin confirms quota and placement. Retain the GPU Operator/device inventory, UUIDs, PCI IDs, memory, MIG state, driver and `nvidia-smi topo -m`. Check actual assigned UUIDs in each Pod and confirm both EP2 pairs can communicate on the local fabric. A label or request count is insufficient. |
| Private namespace, unique run, existing serving SA and narrow SCC | `namespace`, `run_id`, `site.service_account`, `site.scc_name`. Verify exact context, namespace and SA with the admin. The operator needs create/get/list/watch/delete on the experiment's StatefulSets and Services, Pod read/watch, logs, exec and port-forward. Confirm these with `oc auth can-i`, including subresources. Admin confirms the SA can use the named SCC and checks a server-side dry-run of the workload **and Pod admission**. Require arbitrary non-root UID, `RuntimeDefault`, dropped capabilities except `IPC_LOCK`, volume write/read rights and valid fsGroup policy. `scc_name` records the expected choice; compare the actual admitted SCC. No privileged SCC or host PID/IPC/network. |
| Linux image builder, authorized registry, pinned research image | `images.research` is the derived `repo@sha256:…`; `build.image_build_receipt_sha256` and `build.native_patch_sha256` are SHA-256 values. Retain context manifest, actual registry digest, SBOM and build logs. Verify pull permissions using the existing SA and check Pod `imageID` against the reviewed digest. The Dockerfile starts from the pinned Linux/amd64 candidate. |
| Runtime and library identity | [Runtime lock](deploy/openshift/h200/runtime.lock.json) pins vLLM 0.31.0 at `db9527a46873454610df6dbedf79a36d6bf1a7f6`, CUDA 13.0.3, Torch 2.13.0, NCCL 2.30.7, NVSHMEM 3.3.24 and exact DeepEP/DeepGEMM source revisions. Record the actual installed builds and driver (lock floor 580.126.20), verify `deep_ep.Buffer`, DeepGEMM and native dependencies. The base may omit these. NIXL 1.4.1 is in the shared lock and probe; UCX tuning and NIXL transfer are outside temporal qualification. |
| Model PVC and immutable model/tokenizer | `storage.model_claim` and `storage.model_manifest_sha256`. The serving mount is read-only at `/models/next-fp8`. Model is `Qwen/Qwen3-Next-80B-A3B-Instruct-FP8` at `c5f5f263bdd5cc134092897864e8905d8fe7b928`. Verify all manifest files and on-node readability. Record storage headroom before downloading this large snapshot. |
| Separate writable, persistent state PVC | `temporal.state_claim`, `temporal.store_id`, `temporal.cpu_tier_bytes_per_rank`. Verify the same filesystem is accessible to P, D1 and D2 on that node, including concurrent D1/D2 mounts and write rights under the SA. Record filesystem and capacity, and preserve a byte-verified snapshot for each matched arm. Confirm native FS I/O in qualification. |
| Resource budgets and workload bounds | `resources.cpu`, `.memory`, `.shm`, `.ephemeral_storage`; `runtime`, `observer` and `safety`. Review two host offload tiers per Pod and four across D1/D2, memory-backed `/dev/shm`, model startup/graph headroom, evidence space and request/drain limits. Record actual allocation, peaks and throttling; no measured safe site values are supplied. |
| Private rank access and native observation | P vLLM ports `8000/8001`, D1/D2 vLLM ports `8200/8201`. Prefer localhost port-forwards, separate per Pod, or a reviewed private client path. Confirm both listeners **per Pod**; the manifest probes rank 0 only. Limit access by the site's network policy. Set `site.observation_secret` to an existing Secret with key `token` and `site.profiling_policy` to the reviewed policy. Use existing authenticated flush and GPU observation permissions. No Gateway, EPP image, sidecar, public Route, inter-node RDMA or `UCX_TLS` input is needed for this renderer. |
| Immutable workload and review inputs | Record checked-out research SHA, lock/model and derived image digests, selected UltraChat full commit (`ULTRACHAT_COMMIT`), Python/dependency versions, frozen corpus, configuration and owner approval for each phase. Record host clock domain and any limitations on lining up client, scheduler and device traces. |

Use existing DCGM/Prometheus and approved, bounded profiler capture if available.
Record permissions, scope and missing fields. No monitoring installation or
cluster-admin access is assumed. If a proxy interferes with direct private
listeners, use the approved private path and record it. Keep credentials out of
configuration, Git, terminal captures and result ZIPs.

## E. Execution runbook

Run repository commands from its root on the **operator host** unless marked
otherwise. Choose `REVIEWED_REF` as the full GitHub commit SHA containing this
handoff, or a subsequent owner-reviewed revision. Build and operate from that
same checkout. Use a fresh evidence directory outside Git and private files.

```bash
git clone https://github.com/nourey/moe-mechanistic-kaggle.git
cd moe-mechanistic-kaggle
git checkout --detach "$REVIEWED_REF"
test "$(git rev-parse HEAD)" = "$REVIEWED_REF"
git status --porcelain
```

The status output should be empty. Use an isolated Python 3.12+ operator
environment with `httpx`, `huggingface_hub`, `datasets` and the model-compatible
`transformers`. Record versions. Have `oc`, Kustomize, Git and archive utilities
available. The temporal path does not require the benchmark's Python 3.14.
Use `oc` only in the authorized context. The exact phase commands live in the
[temporal runbook](deploy/openshift/h200/TEMPORAL.md). Follow only the linked
sections in the order below.

```bash
python3 -m venv "$OPERATOR_VENV"
. "$OPERATOR_VENV/bin/activate"
python -m pip install -r "$REVIEWED_OPERATOR_REQUIREMENTS"
python -m pip freeze
```

`OPERATOR_VENV` is a fresh private path. `REVIEWED_OPERATOR_REQUIREMENTS` is the
site's reviewed, pinned host-tool requirements for the four packages above and
their dependencies. This isolated environment is for CPU tooling only; the
serving Python and compiled dependencies come from the reviewed image.

| Order | Action and stop condition |
| --- | --- |
| 1–3. Source, tools and image | Verify the checkout above. On the **authorized Linux builder**, create a sealed context and build from [the image instructions](deploy/openshift/h200/image/BUILDING.md). Tag the resulting image in the approved registry, publish only with permission, resolve its digest and emit the build receipt. Verify native module presence/version and `vllm serve --help` in that image before attaching a model or submitting traffic. A pure import/preflight cannot qualify GPU kernels. Stop for a patch mismatch, missing native dependencies or pin drift. |
| 4–6. Model, site and six prompts | On an **authorized CPU host or CPU storage-preparation Pod** with the model volume mounted, run `python -m h200_research model-prepare --target "$MODEL_DIR"` in a clean target, or verify an existing sealed model with `python -m h200_research.operator verify-model --target "$MODEL_DIR"`. In [temporal §1](deploy/openshift/h200/TEMPORAL.md#1-prepare-on-the-operator-host), generate and fill `site.json`, hash the model manifest, then run the six-prompt corpus command wherever the verified manifest and tokenizer are readable. For a Pod-only PVC, use the same checkout and CPU tools in that Pod and copy `corpus.json` and the public model file manifest back to the host. The producer prepares all six. Run the candidate and final renders into separate new directories. Only a reviewed final render may be applied. |
| 7–10. P, reference, seal, release | [Temporal §2](deploy/openshift/h200/TEMPORAL.md#2-authorized-producer-and-handoff). **Host** verifies authorized context/permissions, creates the P-only overlay, records Pod/image/device identity, starts private forwards and runs `produce` with approved input hashes. `seal-store` runs **inside P** against `/persistent` and `/evidence`. Confirm successful native stores and sealed files, flush both P rank observers and collect volatile logs before deleting only the verified P overlay. Verify complete producer/worker termination and release of its two actual UUIDs. Complete the reviewed `release.json`, run `handoff`, and render consumers. Stop on an incomplete seal, EOS at Y1, unknown process fate or GPU release, or any other missing handoff input. |
| 11–13. D1/D2 and physical qualification | [Temporal §3](deploy/openshift/h200/TEMPORAL.md#3-authorized-four-rank-physical-qualification). **Host** creates the consumers overlay, verifies all four listeners and collects four GPU identities. `verify-store` runs **in the consumer mount**. Run isolated `qualify`, copy per-Pod native records and run `audit-qualification` from the host. Keep `q-state.json` if produced. On audit failure, preserve the exit code, stderr and partial client/native evidence. Review Section F and the mechanism checklist before any larger workload. |
| 14–16. Corpus, pilot and discovery | After owner review of physical evidence, prepare a fresh frozen corpus (512 discovery, separate validation and qualification rows) through §1. Repeat producer → seal → release → consumers and obtain qualification receipts that match the **new** store/configuration. Follow [temporal §4](deploy/openshift/h200/TEMPORAL.md#4-bounded-pilot-discovery-and-matched-intervention) for a bounded D1-only pilot, reviewed plateau rates, reduced rate, zero-offer drain and analysis. Use unique prompts in each measured episode, independent fresh consumers and byte-verified initial state when comparing episodes; keep warmup/pilot evidence separate from measured evidence. Report no saturation observed if the bounds are reached first. |
| 17. Matched D2 intervention | After discovery review, freeze candidate signals, simpler baselines, one validation calendar and intervention boundary. Reuse §4 with authorized `control` and `treatment` runs, independent fresh standups, equivalent initial cache/store and observation, same GPU placement and identical calendar. Record the actual admitted D2 ranks and immutable earlier bindings. Use the offline `compare` command for the descriptive contrast. Freeze an SLO and review repeat design before a goodput or predictive claim. |
| 18. Package and cleanup | [Temporal §5](deploy/openshift/h200/TEMPORAL.md#5-collect-stop-and-verify). Copy volatile evidence before deleting any owned Pods, package on the host, verify checksum and keep the frozen store untouched. Review resource UIDs before bounded removal. Confirm GPU release and append a cleanup receipt. If the first archive predates cleanup, keep it and send the cleanup receipt separately or create a new verified archive. |

For `produce`, `qualify` and `replay`, generate the exact checkpoint using
`--checkpoint` with the intended command. Obtain review of that checkpoint and
use `--authorization` with the approved, expiring JSON. For replay the approval
must also reference reviewed physical mechanism evidence. Use `--help` on the
exact CLI subcommand for local verification. After the first attempt at step
13, go directly to step 18 to preserve evidence, including any open mechanisms,
and release the resources. Steps 14–17 require separate scientific and resource
approval.

## F. Acceptance criteria

- **Producer handoff:** two correctly identified P workers, native grants applied
  from cold prompt start through the full prompt, exact prompt-end stores for
  all required FA/GDN groups, successful completed writes with file-byte hashes,
  reference Y1 and subsequent tokens, no pending stores, and evidence that the
  old Pod/processes are gone and their GPU allocations released.
- **Four-rank state gate:** four full H200 UUIDs, two in each independent EP2
  group, one verified case for each D1/D2 × DP0/DP1. Require exact file-to-GPU
  completion before the first grant, unchanged expected cache geometry, zero
  original prompt tokens scheduled, Y1 as the sole first worker input at the
  original prompt frontier, native single-token GDN decode, and reference suffix,
  termination and sampled log probabilities within the recorded tolerance.
- **Physical execution gate:** review actual rank participation in EP dispatch
  and combine, native routing and placement joins, selected DeepEP HT (P) and
  LL (D), and native FP8 DeepGEMM execution. Configuration and import success
  are preparatory. Retain actual graph capture/replay, DBO ubatch/dependencies,
  shared-expert path and EPLB effective map/copy/adoption evidence when exercised.
  Short isolated cases may never start DBO or change placement; label them
  `UNVERIFIED` and separately obtain bounded native-trigger evidence in the
  intended regime before full discovery. Record reference versus diagnostic
  observation overhead where needed. Use the [native evidence criteria and
  fixed per-rank flush](docs/research/moe-autoscaling/NATIVE_OBSERVATION_QUALIFICATION.md#flush-private-rank-observation-evidence)
  for mechanics only. The NIXL-specific Q commands/handle checks are separate.
- **Discovery and intervention:** match each planned offer to actual submission,
  native acceptance, terminal result and strict restoration. Record per-rank
  backlog, scheduler/KV constraints, routed expert/padded work, communication
  and available GPU activity; report per-plateau new tokens/s (excludes Y1),
  completions/s, TTFT/TPOT/latency, and native state-promote/restore waits.
  Separate a client or filesystem bottleneck from a group that receives ready
  work and cannot keep up. For C/T require D1-only control, actual post-boundary
  D2 dispatch in treatment, unchanged in-flight assignments, equivalent initial
  resources and complete valid accounting. Report unknowns and interference.

## G. Evidence to return

Send the ZIP and its adjacent `.zip.sha256`, plus a short phase verdict
(`PASS`, `FAIL`, `BLOCKED` or `UNVERIFIED` as applicable) and the first failed
gate. Include source/image/model/dataset hashes; private site config with no
secrets, rendered manifests and approved checkpoints; device/runtime/SCC and
cleanup receipts; corpus, references, sealed file inventory and GPU-release
evidence; `q-client.json` and `q-state.json`; raw scheduler/worker/routing and
flush records and profiling coverage; client schedules and request/terminal
events; KV allocation, restore timing and GPU/metrics exports; and all failure
logs and offline analysis results available for the stages executed. Leave
model weights, native state payloads, tokens and kubeconfig out of the bundle.
Flag redactions and preserve the private originals. If packaging fails, retain
the raw evidence directory. The receiver uses `h200_research.operator verify`
as shown in §5. For a qualification-only archive, rerun `audit-qualification`
from §3 against the returned configuration, reference, store, client and
native files. Use `analyze` after replay and `compare` after both valid arms
using §4 and the returned evidence. A partial bundle may lack those inputs.

## H. Failure handling and file map

Stop at the first unmet required gate. Preserve the failing command, exit
status, attempted configuration, Pod events, stdout/stderr and available device
and native evidence. Collect them before cleanup, including partial experiments.
For an infrastructure correction, record the exact change and make a fresh
attempt with new checkpoints. For any change to the backend, model, scheduler,
state layout, workload, observer mode or acceptance criteria, report the issue
and seek research-owner review before measured execution. Do not permit
fallback prompt computation or count absent evidence as a successful outcome.

| Purpose | Active path |
| --- | --- |
| Template, phase deployment and full command examples | [Template](deploy/openshift/h200/config.example.json), [renderer](h200_research/temporal_deployment.py), [temporal runbook](deploy/openshift/h200/TEMPORAL.md) |
| Immutable build | [Image context](deploy/openshift/h200/image/BUILDING.md), [runtime lock](deploy/openshift/h200/runtime.lock.json) |
| Lifecycle and workload | [Temporal CLI](h200_research/temporal.py), [corpus and rank binding](h200_research/temporal_workload.py), [open-loop replay](h200_research/replay.py) |
| Strict restore and observations | [Strict connector](next_persistence/strict_connector.py), [filesystem receipts](next_persistence/filesystem.py), [temporal native hooks](h200_research/temporal_native.py), [native hooks](h200_research/native_mixins.py) |
| Evidence, analysis and tests | [Temporal audit](h200_research/temporal_evidence.py), [archive verifier](h200_research/operator_archive.py), [temporal tests](tests/test_h200_temporal.py) |

Use the [research index](docs/research/moe-autoscaling/README.md) for provenance
and scoped history. It includes older deployment decisions. A fresh clone
contains public summaries and hashes. The private physical ZIPs remain outside
Git and are not execution prerequisites.
