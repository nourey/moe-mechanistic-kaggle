# Documentary coverage and loss-prevention audit

2026-11-19. **22 topics checked; this is documentary coverage, not empirical acceptance.** Every row points to a canonical explanation with rationale, source/claim boundary, competing explanations and next action. Unmeasured or contradictory evidence remains open. Links below are relative to this capsule.

The ten requested checks are: Q1 represented; Q2 evidence status; Q3 why it matters; Q4 competing explanation; Q5 D2/BLIS connection; Q6 exact source/provenance; Q7 preregistration/roadmap consistency or explicit conflict; Q8 no unperformed GPU validation; Q9 no hypothesis promoted to fact; Q10 next action is recoverable. None of these checks means the hypothesis is true.

## Q1–Q5: content, evidence and causal context

| Topic / Q1 location | Q2 evidence | Q3 reason | Q4 alternative | Q5 D2/BLIS |
|---|---|---|---|---|
| [DP/EP semantics](../../MOE_CAUSAL_REFERENCE.md#architecture-and-active-path) | SOURCE | Local ownership/shared execution | Queue-idle versus expert work | Independent D2 EP world |
| [Expert routing / critical path](../../MOE_CAUSAL_REFERENCE.md#causal-discrimination) | HYPOTHESIS | Count/work/time/path differ | Attention or late peer | May preserve D1 skew |
| [Scheduler / KV causality](../../MOE_CAUSAL_REFERENCE.md#scheduler-observations-and-their-limits) | SOURCE + OPEN | Allocation versus capacity | Execution/common workload cause | Admission can change shapes |
| [Communication / peer waiting](../../MOE_CAUSAL_REFERENCE.md#causal-discrimination) | HYPOTHESIS | Duration not bandwidth | Late compute/submission | Shared contention may persist |
| [P/D transfer lifecycle](../../MOE_CAUSAL_REFERENCE.md#remote-kv-lifecycle) | PARTIAL | READ/receive/grant/free distinct | Late consumption not payload | Hold/reservation propagation |
| [Coupled bottlenecks](../../MOE_CAUSAL_REFERENCE.md#feedback-and-counterexamples) | HYPOTHESIS | Nonlinear feedback | Common cause/multiple constraints | No linear scaling |
| [D2 intervention](../../MOE_CAUSAL_REFERENCE.md#d2-intervention) | CPU / PHYSICAL OPEN | Same resources/new bindings | Batch split/shared limit | Total versus mediator effect |
| [Scenario intuition](../../DECISIONS.md#research-continuity-register-2026-11-19) | NOT ACCEPTED | Mechanisms first | No fixed family classifier | Response families optional |
| [BLIS mechanisms / limitations](../../MOE_CAUSAL_REFERENCE.md#blis-representation) | SOURCE / UNCALIBRATED | Model ≠ physical accuracy | Equivalent simpler model | E0 fit can miss E1 |
| [Q/M/C/S/I stages](../../RESEARCH_HANDOFF.md#stages-and-data-lineage) | DRAFT | Claim/data separation | Early Q cannot prove capacity | I needs six resident GPUs |
| [Contract v0.1](../../PD1_GPU_MEASUREMENT_CONTRACT.md) | DRAFT_PENDING_REVIEW | Minimum useful evidence | Unsupported subclaims retained | No E1 in first M |
| [Client timing / identity](../../PD1_GPU_MEASUREMENT_CONTRACT.md#client-ledger-and-outcomes) | GAP | Offer/attempt/content/terminal | Chunks ≠ tokens | Joint SLO denominator |
| [Diagnostic profiling](../../PD1_GPU_MEASUREMENT_CONTRACT.md#bounded-diagnostic-evidence) | GAP | Actual P/D job needed | Direct-rank probes separate | Critical path can change |
| [SLO / knee](../../PD1_GPU_MEASUREMENT_CONTRACT.md#slo-knee-and-data-rules) | OWNER OPEN | Joint outcome / bracket | Stable queue not SLO knee | Delta goodput not queue drop |
| [Calibration / validation](../../RESEARCH_HANDOFF.md#stages-and-data-lineage) | UNEXECUTED | Independent lineage/freeze | Refit is not fresh holdout | No I leakage |
| [Simple baselines](../../RESEARCH_HANDOFF.md#upstream-alignment) | COMPARISON PROPOSED | Avoid complexity as result | Work-rate may suffice | Same info/data for delta |
| [Hypotheses / falsification](../../DECISIONS.md#research-continuity-register-2026-11-19) | OPEN | Distinguish evidence levels | Six rival mechanism rows | Relievable ≠ initiating |
| [Hardware / access](../../PD1_GPU_MEASUREMENT_CONTRACT.md#release-inputs) | BLOCKED | Physical domain must match | Kaggle not EP2 target | Four versus six GPUs |
| [Existing evidence / failures](../../RESEARCH_HANDOFF.md#current-evidence-and-approval-boundary) | BOUNDED RESULTS | Do not erase negative data | Warnings remain unresolved | CPU E1 not Real E1 |
| [Latest implementation gaps](../../PD1_GPU_MEASUREMENT_CONTRACT.md#smallest-proposed-measurement-changes) | PROPOSED | Fill exact missing joins | Reuse existing fields first | No new authority/framework |
| [Approval state](../../ROADMAP.md#current-state) | UNCHANGED | No implicit release | Preparation not permission | Full Q before C retained |
| [Provenance / preservation](../../RESEARCH_HANDOFF.md#preservation-qualification) | LOCAL CHECKPOINT | Recover reasoning and history | Reports not experiment proof | Prevent wrong calibration |

## Q6–Q10: provenance, consistency, boundaries and next action

| Topic | Q6 source | Q7 consistency/conflict | Q8 GPU boundary | Q9 claim boundary | Q10 next action |
|---|---|---|---|---|---|
| DP/EP semantics | vLLM core/fused-MoE | No change | No GPU proof | Source ≠ performance | Retain all-rank trace |
| Expert routing / critical path | Qwen/HT adapter | No new taxonomy | Not measured | No skew→capacity claim | Observe linked rank path |
| Scheduler / KV causality | Scheduler/KV manager | C09 | No physical refusal inferred | Nondeferred ≠ KV shortage | Bounded decision receipts |
| Communication / peer waiting | HT/DeepEP source | No change | No network result | Conditional claim | All-rank dependencies |
| P/D transfer lifecycle | NIXL worker/scheduler | C09 | Kaggle scope only | Free entry not post-free | Validate descriptor join |
| Coupled bottlenecks | Decision/execution sources | No change | No dominant cause found | Alternatives retained | Discriminate selected claim |
| D2 intervention | Authority/old-result path | No gate change | Hosted only | No cost/scale-down claim | Later six-GPU matched I |
| Scenario intuition | Reports R1–R3 | C03 | Not measured | Taxonomy not fact | Only revisit if useful |
| BLIS mechanisms / limitations | Native/host/kernel map | No change | No fit/validation | Representation only | Independent physical data |
| Q/M/C/S/I stages | Roadmap/TASKS/protocol | C02/C03 | All target stages unexecuted | No partition invented | Owner reconcile gate |
| Contract v0.1 | Original final export | C02–C06 | No run release | Not approved | External contract review |
| Client timing / identity | Current smoke/sidecar | C04/C05 | No GPU timing from client | Unknowns preserved | Ledger + P/D joins |
| Diagnostic profiling | Driver profile-before-pair | C09 | No target trace | Profiling ≠ performance | Request-linked all ranks |
| SLO / knee | PREREGISTRATION | C04–C06 | No capacity measured | No threshold selected | O1 and knee rule |
| Calibration / validation | Protocol/contract | C02/C03 | No calibration | Q data never fit | Prospective partition review |
| Simple baselines | Merged PR1610 receipt | C08 | No superiority measured | No imported coefficients | Target baseline specification |
| Hypotheses / falsification | Round exports/source map | No forced classes | No physical cause found | Generalizations narrowed | Select discriminating observation |
| Hardware / access | Resource/smoke candidate | C06 | No allocation assumed | Candidate not availability | Owner/infra pin release |
| Existing evidence / failures | 31 copies/archive hashes | C01/C08/C09 | Kaggle scope explicit | 577/1/2 retained | Review original bundles |
| Latest implementation gaps | Smoke / raw receipt audit | C09 | No implementation | No broad CPU expansion | Bounded ledger approval |
| Approval state | TASKS/G0/AD status | C01–C07 | G0 NOT_ACCEPTED | No FD001 acceptance | Owner decisions |
| Provenance / preservation | Before/reports/manifests | C07 | No rerun | Untracked disclosed | Owner review then backup |

Exact code revisions/hashes are in SOURCE_MANIFEST; report origins in REPORT_PROVENANCE. Links/hashes and unchanged historical task statuses are checked in AUDIT. C01–C09 are explicitly unresolved in DECISIONS. No exhaustive review of all historical files, producer implementations or current live infrastructure is claimed. Where the existing record cannot support a stronger physical claim, the canonical document records the limit instead of filling it from memory.
