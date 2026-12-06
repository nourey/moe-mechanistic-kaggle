# Research progress

## 2026-11-29 H200/OpenShift implementation update

| Area | Current status |
|---|---|
| H200/OpenShift allocation | Owner-selected staged 4 then 6 full GPUs; potentially 8 reserved in Stage 2; actual allocation not executed |
| Isolated implementation | `h200_research/` plus OpenShift config/build/runbook and CPU tests implemented locally; see validation receipts |
| Physical qualification | Commands and four/eight direct rank-path probes prepared; no H200 execution |
| E0-A/E0-B | Sealed open-loop workload/client/accounting implemented; full release BLOCKED on physical mechanism/identity evidence |
| Benchmark integration | Real Python 3.14 RenderPlans, existing-stack plan metadata; not benchmark GPU execution |
| Remaining legacy tests | Broad results/failures explicitly retained in H200 validation; not declared all-green |
| Milestones | M1-002 IN_PROGRESS, M1-007 target physical Q unexecuted, G0 NOT_ACCEPTED |

Next action: review immutable image build and exact administrator inputs, then authorize bounded Stage-1 qualification. Resolve natural-kernel route/placement/DBO observation before full E0 discovery. No additional simulator or generic collector work is authorized by this checkpoint.

Final local result: 32 new H200 tests / 176 total CPU tests passed under the
documented process-local legacy filename/import context; default-context failures
remain retained. Stage1/Stage2 Kustomize and two actual benchmark RenderPlans pass.
See [full results](h200-validation/README.md); physical status stays unexecuted.

Current implementation/evidence: [H200 checkpoint](H200_IMPLEMENTATION.md). This dated entry supersedes only conflicting hardware, allocation and execution-status references in the earlier checkpoint below; scientific safeguards and earlier results remain in force. Exact earlier text is preserved in `archive/h200-20261129-before/`.

## Earlier documentation checkpoint — retained history (9c2e8fc)

Checkpoint: 2026-11-29. Documentation/preservation only; no experiments rerun.

| Area | Actual status |
|---|---|
| Earlier native/host CPU mechanics | Bounded accepted results retained; full fidelity not established |
| Hosted six-engine E0/E1 | CPU fixture PASS; 8/8 both arms, D2 dispatch 0 vs 4; synthetic readiness/time |
| Broad CPU regression | PARTIAL: 577 PASS / 1 FAIL / 2 SKIP; baseline failure and in-flight warnings retained |
| Real bootstrap/control | Controlled CPU E0/NO_CHANGE; production ENABLE_D2 refused LIVE_READINESS_UNAVAILABLE |
| EngineCore producer | Native ARM64 CPU 20/20 + separate ZeroMQ probe; physical serving/restart not established |
| Kaggle small-model NIXL | E-M1-016 bounded functional PASS; physical UCX payload transport unresolved |
| OLMoE T4x2 FP16 DP2/EP2 | Physical functional, owner/remote contribution, routing and load evidence retained |
| maxseq4/8 | Matched collection PASS; guard/waiting changes, no uniform performance dominance |
| Four-GPU capacity harness | Implemented and CPU-checked; only B two-GPU smoke physically observed |
| Qwen3-30B/4-GPU overlay | Offline candidate/render validation, not physical EP2/P-D qualification |
| Next FP8/six H100 | Owner-selected target; no physical load/qualification or E0 implementation |
| Natural Next reference and E0-A/B | Detailed proposals; runtime/feature freeze and physical verification open |
| Predictive signal/SLO benefit | Undiscovered/unvalidated; no frozen approved thresholds/controller |
| BLIS | Historical method and evidence retained; not part of active plan |
| Milestones/approval | M1-002 IN_PROGRESS; M1-007 physical Q unexecuted; G0 NOT_ACCEPTED |

## Next bounded action

Review/freeze the [reference configuration](DEPLOYMENT_CONFIGURATION.md) and its
remaining model/image/backend/feature inputs. Then separately authorize a small
Next-native qualification/observer increment that preserves graph/DBO/EPLB
semantics. Do not start by rebuilding a generic collector or rerunning old OLMoE
qualification. See [open questions](OPEN_QUESTIONS.md).

The existing dirty Qwen migration is not Next readiness: seven tracked Python
files plus six untracked Qwen/test files were present before this task. Their
hashes are in [PREEXISTING_STATE](archive/PREEXISTING_STATE.json). They are excluded
from this documentation commit and must not be treated as accepted implementation.

## Updating this checkpoint

For each result, append the run/attempt, configuration and source identity, artifact
hash/path, observed scope, failed attempts, unknowns, interpretation and next action.
Keep this table synchronized with the evidence and decision registers. A forecast
or approved plan does not change execution status. Do not update archived originals.

## 2026-11-30 — native observation checkpoint

| Area | Updated scope |
|---|---|
| Active infrastructure | H200/OpenShift, four-GPU Stage 1 and six active/eight possibly reserved Stage 2; R11 supersedes historical H100 allocation |
| Native observation | Implemented V1 standalone capturer, two-ubatch identity, effective expert maps, EPLB/FP8/shared/dependency and hybrid-state hooks; CPU/source tests only |
| Immutable build | Minimal context assembled and hashed locally; strict native patch pre/post hashes; image build, native imports, derived digest and SBOM not executed |
| Physical qualification | No H200/GPU/cluster execution; next action is reviewed Linux image build/site inputs then bounded Q0–Q5 observation qualification |
| Full E0-A/B discovery | Code/calendar retained, not executed; physical mechanism and observer-perturbation gates remain |
| Approval | M1-002 IN_PROGRESS; M1-007 physical Q unexecuted; G0 NOT_ACCEPTED; no SLO/FD-001/spending approval |

Evidence: [native validation receipts](native-observation-validation/README.md).
Commands and explicit unknowns: [native qualification](NATIVE_OBSERVATION_QUALIFICATION.md).
No historical OLMoE/Hosted/Real result or unresolved ~300 ms finding is replaced.

## 2026-11-30 — four-H200 external operator handoff

The [operator quick start](../../../deploy/openshift/h200/OPERATOR.md) provides a
single generated site template and a restartable Stage 1 procedure for preflight,
standup, physical review, capacity range, E0-A/B and collection/cleanup. Each live
step consumes its own reviewed checkpoint and prior evidence hashes. An
interrupted traffic step is retained and never replayed in the same workspace.
Archive integrity and descriptive analysis can run entirely offline. Stage 1
execution and scientific validity still depend on approved infrastructure inputs
and actual H200 evidence. Prior milestones, failed attempts and approvals stand.

## 2026-12-05 — Kaggle persisted-state diagnostic prepared

[The isolated T4 ×2 experiment](../../../next_persistence/README.md) uses the
pinned vLLM release and real tiny Qwen3-Next prefill. It gates continuation on
native filesystem-store receipts, complete producer exit, fresh rank-local
restore, matching output and an empty-store recomputation control. This qualifies
only T4 FP16 state persistence if it passes on Kaggle. The H200 procedure and
existing physical approval gates are unchanged. No physical result is recorded here.

## 2026-12-05 — T4 prefix persistence verified, zero-recompute follow-up prepared

The preserved T4 archive `next-persistence-20261205T091857Z-3057cb19.zip`
(`75611fa4c63d2999aa62f6708583e486ecd23df4de59a4a56bf92fc2c3da16a4`,
experiment `b0cf63a2ff9b26faa260326210f8accb3b4c2b60`) passed all four
cases. Both owners recovered attention KV and three GDN groups in fresh
processes. Reference and restore sampled outputs matched. The empty-store
control recomputed all original inputs. The restored runs still computed 1
or 543 original prompt tokens. This is bounded prefix reuse.

The [isolated follow-up](../../../next_persistence/README.md#complete-original-prefix-restore-diagnostic)
holds the archived prompts fixed and independently varies native hash granularity
and reuse of the producer's first sampled token. Exact prompt-end writes, process
separation, native loads, applied original work and worker classification are
tracked separately. Local tests do not qualify the new GPU variants. The
H200/OpenShift implementation and its physical gates are unchanged.

## 2026-12-05 — T4 C variant writes full state and falls back to prefix reuse

`next-persistence-20261205T103634Z-cb068081.zip`
(`a706bc22fee87e3878f9ff987f5bdddc35ff92b858d6da2b5c63b7fff1ee66b3`,
experiment `92e3f7df516ba098949a0e03c53eb3e6b0edda05`) persisted all
four prompt-end cache groups for each of the four cases. Restore used
544 tokens on both DP owners and recomputed 1 or 543 original tokens.
Y1 and Y2–Y8 matched, and the first consumer query used GDN prefill.
The original report misclassified appended requests as baseline. The
corrected offline report preserves FAIL on the physical criterion.

Pinned-source replay identifies an asynchronous partial-tail lookup fallback
to a ready shorter prefix. The archived trace did not record the actual
per-key lookup states. The next engineering gate is a review of the native
lookup policy for an exact required boundary and its pending/miss behavior,
followed by per-key observation in a bounded C rerun. No implementation or
qualification status for H200 follows from this result.

## 2026-12-05 — Bounded external strict restore prepared

The owner narrowed the experiment to load admission and a bounded process
timeout. The external `StrictOffloadingConnector` defers sub-boundary native
matches only for opt-in C restore requests, preserving native I/O and the
ordinary empty-store control. Per-key lookup changes and exact-boundary
acceptance join the existing worker and transfer evidence. The previous C
failure remains recorded. The next physical gate is a single strict C run
with the frozen prompts and both DP owners, as described in the
[Kaggle procedure](../../../next_persistence/README.md#bounded-strict-c-experiment).

## 2026-12-05 — T4 strict C zero original-prompt recomputation verified

The physical archive `next-persistence-20261205T111818Z-5ecfc8a7.zip`
(`5ab31fd14726ba1f595a2be08fe102e61cce63633307f6f8df79da32dec5f0f6`)
passed all four frozen cases on both DP owners. The strict connector
deferred a ready 544-token match twice, waited for all four prompt-end
keys, and accepted the complete 545- or 1,087-token match. A fresh process
loaded the native attention and GDN state before its first grant. It
processed Y1 with GDN decode metadata and computed zero original prompt
tokens. Y2–Y8 matched the uninterrupted reference; the ordinary empty
store control recomputed all original inputs. All sessions exited cleanly.

Local audit verified 58 ZIP manifest entries, 10 experiment source hashes
and 24 pinned vLLM source hashes. [Run scope and provenance](../../../next_persistence/README.md#2026-12-05-physical-strict-c-result).
This qualifies the bounded T4 functional case. The restored work starts
as a new request, and no H200 physical gate or experimental approval changes.

## 2026-12-05 — Single-node temporal H200 candidate

The new [temporal operator path](../../../deploy/openshift/h200/TEMPORAL.md)
uses P(EP2) to seal prompt-end state and references, then D1(EP2) and D2(EP2)
on the same node after verified P termination. The H200 FP8 model pin and
native execution flags are preserved. The candidate uses filesystem state and
private rank endpoints instead of the separate historical NIXL path.

CPU preparation now covers immutable UltraChat selection, state-file sealing,
all-rank restore evidence, unique open-loop calendars, D1-only discovery and a
scripted new-request D2 intervention. The first physical gate is a bounded
four-rank H200 qualification. It requires native model/kernel and observer
evidence plus exact restore/Y1/zero-recompute joins. H200 has not been
executed. The old NIXL protocol, prior evidence and approval states stand.

## 2026-12-06 — External operator handoff

The [root handoff](../../../HANDOFF.md) is the entry point for the one-node
temporal experiment. It separates site preparation, minimal physical qualification,
discovery and later matched D2 runs, and routes operators to the versioned commands.
The temporal implementation baseline is `8a64c60d020592a71a6f6971625ae240a870c1ff`.
The next execution gate is a separately authorized six-prompt preparation and
four-rank H200 qualification. No physical result or approval is added here.
