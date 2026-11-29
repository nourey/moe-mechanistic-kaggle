# Wide-EP BLIS research continuity handoff

Revision 1 · 2026-11-19 · Issue [llm-d-autoscaling #1525](https://github.com/llm-d/llm-d-autoscaling/issues/1525).

**Read this first.** This checkpoint preserves research reasoning and existing evidence. It authorizes documentation only. No serving implementation, new tests, GPU run, calibration, commit or external write was performed. The [measurement contract](PD1_GPU_MEASUREMENT_CONTRACT.md) is **v0.1 DRAFT_PENDING_REVIEW**, not an execution release.

## Scientific question and physical problem

Can we understand and eventually predict the marginal SLO-compliant goodput benefit of allowing new decode bindings onto another complete, already resident Wide-EP MoE group?

The physical problem is to distinguish local inability to admit/grant work from slow progression of admitted work through a coupled EP execution path, while retaining remote-KV dependencies and their feedback. Pressure, a currently binding constraint, its initiating condition and a D2-relievable dependency are different claims. A local allocation refusal does not establish a system capacity limitation. A long GPU operation need not determine completion. Temporal precedence alone does not exclude a common workload cause.

BLIS is a candidate instrument. Its complexity is not a contribution by itself. A simpler rank-aware/service-rate/work-rate model is an acceptable winner. Detailed explanatory profiling is legitimate at this stage; designing a cheap online KEDA signal is deferred. Read [the causal reference](MOE_CAUSAL_REFERENCE.md) for mechanisms, alternatives, falsification and source locations.

## Current evidence and approval boundary

| Item | Retained result | Boundary |
|---|---|---|
| M0-001/002/003; M1-001 | Existing bounded VALIDATED scopes | No expansion of their acceptance |
| M0-004/M0-005; M1-002 | IN_PROGRESS | FD-001, preregistration inputs and AD decisions remain open |
| CP-002, accounting repair, CP-003, native drain, host linkage and terminal receipts | Earlier scoped CPU dispositions retained in [EVIDENCE](EVIDENCE.md) | Mechanism/fixture evidence, not physical parity; terminal-export independent-review caveat remains |
| Hosted intervention E-M1-012 | Six simulated engines; 8/8 completions in each arm; D2 dispatch 0/4; old D1 bindings preserved | Synthetic witnesses and simulation time |
| Broad Hosted regressions | 577 PASS / 1 FAIL / 2 SKIP | Baseline-reproducible `TestINV1_NoInlineClusterConservationSums` and unresolved warning variation retained |
| Real runner E-M1-013/014 | Controlled-discovery E0 and NO_CHANGE; injected CPU treatment in earlier tests | Production ENABLE_D2 remains `LIVE_READINESS_UNAVAILABLE`; no Real physical E1 |
| Native producer E-M1-015 | 20/20 Linux ARM64 CPU tests and separate native ZeroMQ utility probe | Identity/utility response; no model/EP2/GPU readiness proof |
| Kaggle E-M1-016 | Two T4s; small-model FP16 P/D; one completed READ, 29,360,128 bytes, zero new transfer/notification errors, HTTP 200 and eight tokens | UCX payload lane unresolved; no target EP2, C/S/I or physical Q qualification; do not repeat merely to resolve lane |
| Four-GPU preparation | Existing recheck reports 12 local tests, eight rendered resources, four GPU requests, 38 RenderPlans templates/zero errors | Offline; actual GPU trace/log formats and deployment unqualified |
| M1-007 | IN_PROGRESS for bounded CPU preparation | Full six-rank physical acceptance unexecuted |
| G0 and GPU release | NOT_ACCEPTED; no Q/M/C/S/I target GPU execution | SLOs, thresholds, hardware, spend and named release not inferred from this checkpoint |

The small Kaggle GPU diagnostic is completed evidence; statements that target Q/C/S/I are unexecuted do not deny that diagnostic. [E-M1-016](EVIDENCE.md#e-m1-016) and [offline recheck](artifacts/pd1-4gpu-recheck-20261110/RESULT.md) retain their exact scopes.

## Evolution of the research

The following are historical assistant analyses, not independently accepted physical results. Their final messages were exported directly from the existing Codex thread; no reasoning/tool transcripts were copied. Original requester attachments and message IDs/timestamps are retained in the [preservation index](artifacts/research-continuity-20261119/INDEX.md).

| Record | Question and retained change in reasoning |
|---|---|
| [Design review](artifacts/research-continuity-20261119/reports/00-design-review.md) | Require a strong work-rate/rank-aware comparator. Four-GPU static rank effects cannot establish marginal D2 benefit. Predictive scaling is distinct from Wide-EP metric correction. |
| [Round 1](artifacts/research-continuity-20261119/reports/01-causal-mechanisms.md) | Distinguish DP request/KV ownership from shared expert computation; develop conditional mechanisms instead of assuming pressure implies benefit. |
| [Round 2](artifacts/research-continuity-20261119/reports/02-causal-discrimination.md) | Slow execution need not increase occupancy. Native iteration elapsed is not GPU duration. Current graph-NONE smoke excludes graph-driven DP padding. Tentative mechanism families were discussed, not accepted. |
| [Round 3](artifacts/research-continuity-20261119/reports/03-evidence-levels.md) | Reject a forced taxonomy; distinguish decision, physical dependency, capacity and intervention evidence. D2 is a compound intervention, not an isolating instrument for KV. |
| [Round 4](artifacts/research-continuity-20261119/reports/04-measurement-feasibility.md) | Audit actual exports: direct-rank profiles precede P/D pair checks, smoke is non-streaming, identities have distinct namespaces and release-path logs are not post-free receipts. |
| [Contract v0.1](artifacts/research-continuity-20261119/reports/05-measurement-contract-v0.1.md) | Separate Q, bounded diagnostic M and unprofiled M; identify three small measurement gaps. Preserve draft status and unresolved metric/approval choices. |

Raw reports retain their then-current conclusions, including narrowed recommendations. The current lens is physical mechanism -> evidence -> competing explanation -> discrimination -> possible intervention effect. No scenario classifier or mandatory bottleneck family is accepted.

## Stages and data lineage

| Stage | Purpose and permitted inference | Current boundary |
|---|---|---|
| Q-PD1, four GPUs | Initial physical P/D, EP2/HT, four rank-pair READ and terminal qualification | Existing candidate; unexecuted. This shorthand does not replace M1-007. |
| Full Q / M1-007, six GPUs | Resident P/D1/D2; all eight P-rank to D-rank paths; real complete-group admission and old-binding qualification | Canonical pre-calibration prerequisite remains until explicitly amended |
| M, P+D1 | Proposed physical characterization: correlated decisions, execution, transfer and client outcomes; diagnostic profiling separated from performance | New descriptive stage label, not a new approved milestone, seed range or GPU release |
| C | Estimate physical parameters using approved D1-only training lineage | Q observations never fit/tune performance; fixed capacities/config are measured inputs, not free fit parameters |
| S | Freeze model; validate on independent D1 workload lineage | A failed/refitted holdout cannot be relabelled fresh validation |
| Signal discovery | After physical credibility, explore a bounded set using permitted calibration information | No untouched S/I reuse or retrospective/oracle input presented as prospective availability |
| I, six GPUs | Matched all-resident E0/E1; delta G(H) and comparison with strong simpler models | Model, margins, predictions, SLO and inputs freeze before treatment outcomes |
| Later policy | KEDA/HPA/DSRS/LWS, cold/warm operation, drain, scale-down and cost | Separate scope; resident admission establishes none of these |

M data are exploratory unless prospectively assigned an approved training/reference role. Such data cannot later be called independent S/I. The historical preregistration still governs existing partitions; no new numeric M seed allocation is made here.

## Decisions, hypotheses and conflicts

Use the [dated continuity register](DECISIONS.md#research-continuity-register-2026-11-19). It separates owner direction, source facts, hypotheses, proposals, deferred work and narrowed assumptions without accepting AD-001..009.

The important unresolved reconciliations are: four-GPU Q-PD1 versus full M1-007 before C; the proposed M stage; scheduled-offer versus actual-send TTFT; chunk versus token TPOT and single-token handling; unapproved SLO/deadline/knee inputs; missing deployment pins and live readiness. Older approval text is historical and does not cancel later CPU acceptances.

## Upstream alignment

Read-only API receipts on 2026-11-19 show #1525 OPEN; #1610 merged on 2026-11-13 at `7b290a5e8640269a174c701258f857097f21e8f6`; #1530 CLOSED and NOT MERGED. The [API receipt](artifacts/research-continuity-20261119/UPSTREAM_STATE.json) preserves exact identities. A non-null `merge_commit_sha` with `merged=false` is not merge evidence.

The archived August #1530 state reports CPU Kind whole-group 1->2->1 mechanics and clean replay. Its then-OPEN PR statement is historical, not current. That WVA-era work does not select a production signal; do not revive deprecated WVA as the future driver. See [the archive locator](artifacts/research-continuity-20261119/INDEX.md#historical-mechanics).

Use the existing benchmark ecosystem, not a second harness. #1610 is a strong work-rate baseline; its NPD model/hardware coefficients, fallback lengths and SLO knee are not Qwen30B EP2 constants. Compare with target-calibrated rank-aware/service-rate alternatives under the same information/data budget. For a fixed two-rank population sum is twice mean; aggregation, units, stale series and engine incarnation matter. A max of per-rank quantiles is not a pooled request quantile.

Maintainer feedback supplied in the conversation calls for rank/expert imbalance, layout sensitivity, per-pool SLO knee, separate calibration/validation, fresh standups and increasing/decreasing staircase demand. These supplied discussion notes are not falsely attributed to a verified public comment. Fresh independent standups do not mean reload D2 at treatment: all groups remain resident within both arms. Request/rank/time-bin samples are not independent GPU run replicates.

## Current next action

1. Owner/external review of this continuity packet, its conflict register and contract v0.1.
2. If accepted, authorize a separate bounded **client request ledger + P/D identity correlation** increment, first checking existing inference-perf output fields. No duplicate workload engine.
3. Then separately scope bounded scheduler/KV diagnostic receipts and actual P/D-request-linked all-rank profiling. Full expert attribution is conditional on an observed ambiguity, not a prerequisite for every first measurement.
4. Continue immutable hardware/image/model/transport and O1-O6 input closure in parallel. Implementation approval, G0 and named GPU/spend release remain separate.

No action above is authorized for execution by this handoff.

## Coverage and loss-prevention audit

The checks below mean documentary coverage and evidence qualification, not physical PASS. The [ten-question cross-check](artifacts/research-continuity-20261119/COVERAGE_AUDIT.md) records all ten requested checks for each of the 22 topics.

| Topic | Canonical location | Status preserved |
|---|---|---|
| DP/EP semantics | [Architecture](MOE_CAUSAL_REFERENCE.md#architecture-and-active-path) | Source fact, no independent-server assumption |
| Expert routing/critical path | [Expert discrimination](MOE_CAUSAL_REFERENCE.md#causal-discrimination) | Token, work, time and critical-path claims separate |
| Scheduler/KV causality | [Discrimination](MOE_CAUSAL_REFERENCE.md#causal-discrimination) | Local allocation versus group capacity separate |
| Communication/late peer | [Discrimination](MOE_CAUSAL_REFERENCE.md#causal-discrimination) | Transport attribution unverified |
| P/D lifecycle | [Lifecycle](MOE_CAUSAL_REFERENCE.md#remote-kv-lifecycle) | Allocation, READ, receive, grant and release distinct |
| Coupled constraints | [Feedback](MOE_CAUSAL_REFERENCE.md#feedback-and-counterexamples) | Conditional/nonmonotonic; no forced root cause |
| D2 semantics | [Intervention](MOE_CAUSAL_REFERENCE.md#d2-intervention) | Same resident resources; no old binding migration |
| Scenario intuition | [Register](DECISIONS.md#research-continuity-register-2026-11-19) | Not accepted as taxonomy |
| BLIS mechanisms/limits | [Representation](MOE_CAUSAL_REFERENCE.md#blis-representation) | Representation != calibration != prediction != usefulness |
| Q/M/C/S/I | Stage table above | Full six-GPU gate retained; M proposed |
| Contract v0.1 | [Contract](PD1_GPU_MEASUREMENT_CONTRACT.md) | DRAFT_PENDING_REVIEW |
| Client timing/join | [Client ledger](PD1_GPU_MEASUREMENT_CONTRACT.md#client-ledger-and-outcomes) | Chunk/token and actual/scheduled time conflicts explicit |
| Diagnostic profiling | [Diagnostic](PD1_GPU_MEASUREMENT_CONTRACT.md#bounded-diagnostic-evidence) | Actual P/D job; no performance pooling |
| SLO-goodput/knee | [SLO rules](PD1_GPU_MEASUREMENT_CONTRACT.md#slo-knee-and-data-rules) | Limits/algorithm pending; unknown outcomes bounded |
| Calibration/validation | Stage table; contract BLIS mapping | Separate lineage; no Q fitting |
| Strong baselines | Upstream alignment above; AD-007 | No borrowed coefficients or assumed BLIS advantage |
| Hypotheses/falsification | Causal reference; continuity register | No target physical bottleneck inferred |
| Hardware/access | Contract release inputs; PD1_4GPU_SMOKE | Allocation/images/readiness unqualified |
| Existing results | E-M1-001..016 and evidence capsule | Failures, warnings and missing-fixture suites retained |
| Current gaps | Contract gap list; M1-002_REMAINING_GAPS | Proposed client ledger first; no implementation |
| Approval state | ROADMAP, TASKS, G0 worksheet | Milestones unchanged; G0 NOT_ACCEPTED |
| Preservation integrity | Capsule verification and source receipts | Existing nonresearch changes/history protected |

## Future-session onboarding

Run the v1 context loader for the active workspace, then read this file, [the continuity register](DECISIONS.md#research-continuity-register-2026-11-19), and [contract v0.1](PD1_GPU_MEASUREMENT_CONTRACT.md). Consult the causal reference only for the selected mechanism and the capsule for exact historical report text. Verify current repository paths/HEAD/dirty hashes against the source receipt before an approved edit. Do not infer implementation or GPU permission from this handoff. Ask for the narrowly scoped approval if it has not been supplied.

## Preservation qualification

The research directory was already **untracked** in Git on entry. These files are in the canonical repository location but are not committed/versioned by this task. No `git add`, commit, push or cleanup occurred. Pre-edit copies, exact final-message exports, selected raw evidence copies, source hashes, an incremental review diff and verification receipts provide a local recovery checkpoint. They do not guarantee off-machine backup; version-control/publication requires separate owner approval.
