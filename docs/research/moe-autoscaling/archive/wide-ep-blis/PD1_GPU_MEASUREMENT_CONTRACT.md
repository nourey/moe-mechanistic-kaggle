# First P+D1 GPU measurement contract

**Version:** 0.1 · **Status:** DRAFT_PENDING_REVIEW · **Preserved:** 2026-11-19.

This is the canonical preservation of the conversation's v0.1 specification, with explicit reconciliation notes. The [original Turkish final message](artifacts/research-continuity-20261119/reports/05-measurement-contract-v0.1.md) remains unchanged. No contract, numerical choice, implementation, workload, GPU allocation or spending is approved by this file. [Handoff](RESEARCH_HANDOFF.md) · [causal reference](MOE_CAUSAL_REFERENCE.md) · [conflicts](DECISIONS.md#research-continuity-register-2026-11-19).

## Scope and claims

Target Qwen3-30B-A3B BF16, disaggregated P+D1, two independent TP1/PP1/DP2/EP2 worlds, four simultaneous physical GPUs, serial NIXL READ and DeepEP HT. No D2/E1, KEDA policy, C fit or S/I scoring.

| Claim | Required evidence | Limit |
|---|---|---|
| Q functional | Real EP2 kernels, four rank-pair transfer/terminal joins and valid resources | No capacity/calibration claim |
| M local decision | Same request/decision eligibility, allocation, budget and grant | No single-root/system-capacity conclusion |
| M physical execution | Actual disaggregated job linked to all relevant rank traces | Long operation != capacity bottleneck |
| M serving behavior | Unprofiled request-level outcomes and verified actual offers | Only the measured workload/layout |
| Capacity/causal relief | Alternatives excluded or a separately specified controlled comparison | Not automatic from first descriptive M |

Q-PD1 is the initial four-GPU diagnostic. Full six-GPU M1-007 remains the existing C prerequisite until separately amended. M is a proposed characterization label, not an approved replacement gate or data partition.

## Release inputs

Before execution, an owner/operator-approved manifest must contain:

- vLLM `db9527a46873454610df6dbedf79a36d6bf1a7f6`, router `3ee50d490cd99a5c7c1046b2171f4602e4c133b2`, benchmark `dce3622d3af357ce528eebd5ae575c999cb8146b`, exact local diffs/hashes and immutable images/build receipts.
- Model/tokenizer `ad44e777bcd18fa416d9da3bd8f70d33ebb85d39`, config/index/all-shard checksum manifest and read-only storage availability.
- DeepEP `d4f41e4e93602a15e95f55f6ee8df8f1aaa0e4bb` legacy Buffer; actual Torch/CUDA/NCCL/NIXL/UCX/NVSHMEM versions. Candidate recipes are not verified image compatibility; record actual built dependencies.
- Four actual GPU UUIDs, SKU/memory, node/NUMA/placement, group-local NVLink/peer access and actual P/D network/data plane. Existing hardware candidate is H100 80 GB, two same-node SM90 GPUs per group; no allocation is confirmed.
- P frontend ports8000/8001; D1 sidecar8000/8001 to native8200/8201; actual NIXL endpoints. No EPP/Gateway in the first smoke. Do not claim EPP offered-work-rate validity from this route.
- Effective BF16/TP1/PP1/DP2/EP2, DeepEP HT, graph NONE, DBO/EPLB off, APC off, KV-load-failure fail, sequence/token/context/block settings. Any change is a distinct reviewed measurement variant.
- Workload materials/seeds, planned offers, length/stop policy, warmup/reset, repetitions, duration/follow-up, sender validity and measurement schema. Values remain REQUIRED, not invented here.
- Named operator, private listener/log/exec/profiler permissions, resource/time/retry/spend ceiling and separate execution release. G0 must be accepted or a dated, specifically scoped exception must exist. A Q-only exception does not authorize M or C.

Use [PD1_4GPU_SMOKE](PD1_4GPU_SMOKE.md) for existing operator/pin requirements. It remains a functional candidate, not an approved M harness.

## Minimum evidence and producers

Availability: **EXPORTED** = source provides an export path, not a deployed result; **INTERNAL** = information exists without the required receipt; **PROFILE** = physical tracing required; **UNVERIFIED** = correlation/availability not established.

| Priority / observation | Quantity and unit | Producer / scope | Sampling and clock | Inference and gap |
|---|---|---|---|---|
| Essential: client ledger | Planned/actual send, content/terminal times [s], counts/status | Client attempt/offer; M harness field coverage UNVERIFIED | Every offer/attempt/content event; client monotonic | Joint delivery outcomes; current nonstreaming smoke insufficient |
| Essential: P/D identity | Client/sidecar/frontend/internal child, descriptor owner/rank/address | Sidecar NIXLv2, frontend/input processor, connector logs; partial EXPORTED | Events/transactions; retain namespace/incarnation | Functional join; do not infer by matching numeric IDs |
| Essential diagnostic: scheduler | Considered/skipped/readiness, budget/slot, positive token grants | `Scheduler.schedule`, `SchedulerOutput`; INTERNAL | Bounded complete decision interval, per-core local sequence/time | Local decision evidence, not capacity proof |
| Essential diagnostic: KV | Required/free/reserved blocks, attempt/result, rejecting branch/preemption | `KVCacheManager.allocate_slots`; INTERNAL; aggregate occupancy EXPORTED | Allocation point; block units | Identifies denial only if an attempt and branch are observed |
| Essential diagnostic: batch/GPU | Real request membership, scheduled/computed/context tokens; operation durations [s after declared conversion] | Scheduler/worker INTERNAL + PROFILE | Same actual P/D job, both ranks of each group; raw trace clocks/units retained | CPU iteration elapsed is not GPU duration; batch-to-operation join missing |
| Essential: transfer | Descriptor/handle, DONE, bytes, duration [s], errors | NIXL worker/stats and scheduler; partial EXPORTED/INTERNAL | Event plus before/after histogram/counter; clock IDs | Payload duration excludes poll/notification/admission; handle count not inherently request count |
| Deeper attribution | Expert destination/placement, kernel shape/time, dispatch/combine dependency | HT internals + PROFILE | Per layer/batch/expert/rank/stream | Count skew alone does not identify critical-path cost |
| Later I only | Authority incarnation G/E/effective order, candidate/selection/dispatch | Shared authority/request path | Each command/capture/binding | Not part of first four-GPU M; Real live treatment still closed |

Source functions and their limits are indexed in [the causal reference](MOE_CAUSAL_REFERENCE.md). Each analysis must cite the actual producing record and current source/hash, not merely a metric name.

## Client ledger and outcomes

Every planned offer is retained, including unsent, failed and unresolved attempts. Retries get fresh attempt IDs and an explicit parent relation; they do not become extra successful parent offers.

Required record fields:

- Run, purpose (Q/M), workload/offer key, unique attempt ID and retry parent; actual response/wire identifiers.
- Planned arrival, actual submission start and submission result; clock origin/unit/resolution.
- Streaming part sequence, receive time, raw SSE/delta and content-versus-metadata distinction; token IDs/count only when actually established.
- First/last content receipt, stream end and terminal receipt separately; HTTP status, finish reason, error, timeout/cancellation origin and output count semantics.
- Derived TTFT/mean-TPOT/e2e, measurement basis and completeness; missing/unknown fields explicitly represented.

A chunk is not necessarily one token. Do not interpolate token times. Record whether the evidence is token-aligned or chunk-only. Role/metadata-only chunks are not first generated content. Output counting must address EOS, hidden/filtered output and stop handling before joint SLO classification.

The original draft proposed client-delivery TTFT from actual submission and mean delivery TPOT `(last_content-first_content)/(N_output-1)`. It is an operational delivery measure, not GPU ITL. For N<2 TPOT is undefined, never silently zero. The owner must settle single-token/output-policy handling prospectively; realized short responses cannot be removed from the denominator post hoc.

**Unresolved reconciliation:** preregistration's scored reference is scheduled offer time. Preserve both `TTFT_send=first_content-actual_send` and `TTFT_offer=first_content-planned_offer`, plus sender lag, on the same client clock. The first is descriptive client service timing; neither can silently replace the preregistered primary metric. Chunk-based versus token-based SLO basis remains an O1 choice. This file does not approve either change.

Server TTFT/TPOT histograms and optional server spans are separate from client delivery. Separate marginal histograms cannot recover the request-level joint event. Native mean TPOT uses engine token-time semantics; do not mix it with client timing to manufacture a common SLO result.

## Bounded diagnostic evidence

Predeclare the diagnostic request/decision interval and maximum collection bound. Include competing requests needed to explain its allocation and budgets, rather than logging every operation indefinitely.

Each relevant decision records core/rank/incarnation/local order, request state and scan position, considered/not-considered, readiness, budget/slot at the control, allocation attempt inputs/result/rejecting branch, positive grant and preemption. Existing state alone is insufficient. Reasons must come from actual authoritative branches, not guessed labels or a new scheduler classifier.

Differentiate allocation rejection, no allocation attempt, budget/sequence/order restriction, remote deferral, running with zero grant, submitted work and actual execution. A grant with no observed execution is not proof of no execution; a known pre-submission point or complete corresponding operation evidence is needed.

Profile actual disaggregated work across relevant P and D1 EP ranks. The current `profile_group()` direct-rank probes precede the pair loop; keep them as Q probes, not request-linked M evidence. An isolated one-real-request interval can support a bounded association by exclusion if all other real work is ruled out. Multirequest batches require explicit membership-to-worker correlation.

Do not equate expert counts, kernel work, execution times and critical-path contribution. Missing links leave the stronger claim UNSUPPORTED. All-rank prior work and submission/stream dependencies are needed to distinguish slow transport from late peers. Sum of operation times is not completion duration.

Preserve raw profiler clocks/units; validate conversion before durations are scored. Shape/stack recording, tensor copies, profiling and logs can perturb scheduling or synchronize GPUs. No negligible-overhead claim without evidence. Native CPU iteration elapsed is not a replacement GPU measurement.

## P/D correlation and ownership

Required chain: client attempt -> optional EPP capture/selection -> sidecar/frontend -> P child -> remote descriptor -> D child/core/rank -> receive consumption -> first positive grant -> client terminal. EPP G/E fields are **N/A** for the bypass smoke, not fabricated or borrowed from Hosted receipts.

Core, frontend, NIXL engine and transfer-handle identifiers have different owners. Preserve Pod UID/container/process/engine incarnation and reset/retry boundaries. A trustworthy Core nonce can establish incarnation/utility responsiveness; it is not model/EP/KV readiness. Missing provenance remains unknown; no synthetic Kubernetes/engine identity is adopted.

Record P completion/hold, D allocation, handshake/READ, worker DONE, notification, scheduler receive, grant and source free as distinct available boundaries. `Finished sending` precedes the scheduler free call; it supports free-path entry, not independent post-free refcount proof. If release timing/ownership is not observed, that subclaim remains unsupported rather than blocking unrelated terminal/READ observations.

Local program order, explicit events and correlated identities support partial causal order. Cross-process/GPU timestamps are not interchangeable. Do not subtract them without qualified alignment/uncertainty. Use narrower local durations/happens-before when global timing is unavailable.

## Measurement phases and verdicts

| Phase | Entry / observations | Acceptance | Failure or unavailable evidence |
|---|---|---|---|
| 0 Release and measurement preflight | Complete approved pins/resources/schema/workload/budget | All required inputs reviewed; actual collectors/fields identified | Missing authorization/pin/access -> BLOCKED |
| 1 Bounded Q-PD1 | Four GPUs, two separate EP2 worlds; four serial P0->D0, P0->D1, P1->D0, P1->D1 paths | Real kernel, descriptor/READ, positive bytes, error deltas and terminal joins; no silent full-prompt fallback | Observed contradiction -> FAIL; absent required evidence -> BLOCKED subclaim |
| 2 Diagnostic M | Q passed; actual P/D all-rank trace and bounded decisions | Relevant decision/execution/transfer boundaries distinguishable within declared scope | No blocking occurrence -> NOT_OBSERVED, not bottleneck-free; join loss -> unsupported attribution |
| 3 Unprofiled M | Profiler off; fresh declared preparation; same recipe/workload and complete ledger | Valid actual offers/outcomes, serving/latency curves and required uncertainty information | Sender invalidity, restart or incomplete record -> affected inference INCONCLUSIVE/BLOCKED |

Functional safety/integrity requirements retain existing zero-new-error and identity/ownership checks. Repeated M need not duplicate every Q probe; requalification is required after material config/build/identity changes. Diagnostic and unprofiled samples are never pooled as equivalent performance observations. Record prepare/warmup/run/follow-up/cleanup and paid allocation separately; do not truncate evidence to successful tails.

PASS means the named evidence claim passed; FAIL means an observed contradiction; BLOCKED means required inputs/evidence absent; NOT_OBSERVED means no relevant event occurred; INCONCLUSIVE means evidence cannot resolve the inference; UNSUPPORTED means an unavailable/out-of-scope claim. Request UNKNOWN is an ascertainment state, not a serving success or error. An overall summary must retain this vector, not promote partial coverage to physical PASS.

## SLO, knee and data rules

No numeric SLO, attainment target, knee load, duration, replication count, error margin or spend is selected here. Fixed justified external limits or a preregistered D1-reference derivation are owner choices. A derivation rule freezes before reference observations; resulting limits freeze before scored observations. Dedicated reference data are not reused as independent validation.

Joint attainment needs the same request's valid terminal and all frozen timing/length conditions. Known errors/rejects or proven SLO violations contribute zero. Timeout is not automatically server failure: use the approved deadline/ascertainment contract. If compliance remains possible but unobserved, preserve bounds [0,1]. Cleanup cancellation does not prove natural failure. Verifiably unsent offers remain in the all-offer ledger but are sender losses; delivery validity is necessary for a capacity interpretation.

Goodput uses successful joint-SLO offers per fixed main offered window H; follow-up does not enlarge H. Unknown outcomes require GP bounds, not an invented point estimate. Follow-up is administrative, not a new completion SLO or automatic request cancellation. The canonical preregistration's unresolved grace/output rules remain open.

A descriptive rate/latency curve is not an SLO knee. Before scoring, freeze joint-SLO basis, attainment criterion and knee/bracketing/stop method. If the measured range does not bracket the boundary, report it unmeasured. Stability and SLO saturation are different. No threshold chosen to favor a D2 outcome.

Q data never calibrates performance. M remains exploratory unless prospectively assigned an approved reference/training role, with lineage recorded; it cannot later be labelled fresh S/I. Later C fits permitted D1 data, S independently validates a frozen model, discovery uses allowed information, and I evaluates predictions frozen before D2 outcomes. No M partition/seed range is silently added to the preregistration.

## BLIS mapping and identifiability

| Physical observation | Component it could constrain | Independent check / remaining ambiguity |
|---|---|---|
| Actual block capacity, flags, allocation and grants | Scheduler/KV transitions | Capacities/config measured, not fit to queue curves; check independent compositions |
| Executed batch/context and GPU operations | Batch/attention/host/expert costs | Aggregate duration cannot uniquely decompose costs; independent shapes needed |
| Placement/expert work/timing | Imbalance profiles | Retrospective measured skew does not prove prospective routing prediction |
| Rank/stream completion dependencies | EP progression | Same E0 totals can hide different changed-shape E1 responses |
| READ versus receive/admit/hold/free boundaries | Transfer and ownership timing | A single effective latency can hide a wrong ownership timeline |
| Client outcomes and terminal accounting | Frontend/output/lifecycle mapping | Server generation timing does not establish client delivery |
| Shared-load observation | Link/resource coupling | One payload/shape or NIXL-only fit cannot identify arbitrary EP/NIXL interference |

No fitting occurs under this contract. Functional mechanics, physical calibration, independent behavior validation and D2 intervention validation remain separate. A simpler rank-aware admission/service/ownership model may suffice.

## Smallest proposed measurement changes

1. **Client request ledger + P/D identity correlation**, first auditing the chosen inference-perf fields and its actual pin. Reuse the workload engine; add only missing record/export capability if needed. This belongs to the M measurement path, not a production default.
2. Bounded diagnostic scheduler/allocator receipt at existing authoritative decision points. No blanket logs or new eligibility state machine; separately review exact writable files and stop conditions.
3. Reuse private profiler controls/raw trace collection for the same P/D work; add membership correlation only where exclusion-based association is inadequate.
4. Reuse descriptor/log/telemetry joins first. Add a missing boundary only for a specific claim. Do not require full per-expert instrumentation or transport mediation before every first characterization.

These are proposals, not a combined allowlist. No source edits, harness changes or GPU run are authorized by preserving the contract.

## Environments and readiness

An authorized llm-d cluster can qualify the actual ecosystem path with reviewed images, placement, private access and explicit resource release. An independent environment can support Q/M if the same physical/software domain is demonstrated; bare serving does not validate EPP/KEDA or project-accessible infrastructure. Historical GPU CI support does not confirm current allocation.

Kaggle T4x2 remains the completed small-model NIXL diagnostic only; it cannot satisfy this four-GPU Qwen BF16 EP2 contract or calibrate the target. No repeat is requested.

**Review-ready draft; implementation pending; target GPU execution blocked by pins, measurement gaps and human release.** The next candidate increment is client ledger + P/D correlation, followed separately by bounded decision receipts and real request-linked profiling. Full M1-002/M1-007, G0, physical fidelity and BLIS superiority are not accepted.
