# Stage 1 mechanistic state and transition contract

Version 0.1 · 2026-11-20 · **OFFLINE_STAGE1_DELIVERED_FOR_REVIEW**.

The owner approved execution of the five offline Stage 1 tasks. Deterministic physical rules are the starting point; stochastic transitions are not mandatory. Wrong request ownership, allocation decisions or causal transitions are modeling failures even if aggregate values agree. This contract does not approve a GPU run, runtime instrumentation, a calibration release or a milestone promotion.

[Two-GPU measurement plan](STAGE1_EP2_MEASUREMENT_PLAN.md) · [Machine-readable mapping and validation](artifacts/stage1-mechanistic-20261120/README.md) · [Prior reasoning](MOE_CAUSAL_REFERENCE.md).

## 1 Initial validity domain and boundaries

The initial component is one real Qwen3-30B-A3B BF16 TP1/PP1/PCP1/DCP1/DP2/EP2 group on two compatible same-node GPUs. The source candidate is vLLM 0.31.0 `db9527a46873454610df6dbedf79a36d6bf1a7f6`, model/tokenizer `ad44e777bcd18fa416d9da3bd8f70d33ebb85d39`, DeepEP legacy HT `d4f41e4e93602a15e95f55f6ee8df8f1aaa0e4bb`. Immutable built images, driver/library versions and physical allocation remain required inputs.

Freeze graph NONE, DBO/EPLB/APC off, no speculative decoding, no offload, no P/D connector and no EPP for the first component experiment. Record effective async-scheduling and worker settings rather than assuming they are disabled. Exactly two independent request/KV owners cooperate in one EP world. Prefill and decode occur inside the same group; a decode-only analysis window needs its actual prepared-context state, not an assumed empty system.

These are bounded experiment choices, not a universal MoE model. Starting with one group does not qualify NIXL, E1, cross-group contention, EP-width changes or a different model/backend. Two to four to six GPUs first tests composition of EP2 groups, not EP2-to-EP4/EP8 generalization.

| Category | Meaning in this contract | Exclusions |
|---|---|---|
| State z | Request ownership and lifecycle, queue ordering, progress frontiers, live KV refs, outstanding batch/work and group participation | A metric is not state merely because exported |
| External input u | Actual arrivals/attempts, prompt/token materials, sampling/stop policy, declared rank assignments and later intervention commands | Future realized output lengths or measured future expert routing are not prospective inputs |
| Configuration theta | Model geometry/dtype, software rules, expert placement, physical capacities, topology and feature settings | Capacities are measured/configured, not free fitting knobs |
| Physical cost parameters eta | Shape-dependent kernel/host/communication cost laws in the qualified domain | No unexplained per-GPU-count correction factor |
| Decisions and derived observations | Allocation attempt/result, grants, queue counts, occupancy fraction, critical-path analysis | Non-deferred waiting is not a KV-shortage cause |
| Outcomes y | Progress, terminal outcomes, serving timing and later frozen joint-SLO goodput | Terminal agreement cannot excuse wrong intermediate ownership |
| Provenance | Run/attempt/core/rank/clock/source/phase identities | A supplied label alone does not establish authoritative provenance |

A compact model may grow with request/rank count while reusing local rules. It need not be a fixed-size vector of scalars.

## 2 Determinism hidden information and variability

Start with `next state = T(current state, event, inputs; theta)` for allocation, grants, lifecycle and ownership rules. The event calendar may include completion times supplied by a physical cost model. No random transition is introduced solely because measurements are incomplete.

Maintain three distinct explanations for a mismatch:

1. **Deterministic transition disagreement:** corresponding known state and decision conditions produce different grants, ownership or event outcomes.
2. **Hidden or omitted information:** different past work, prompt-dependent gating, in-flight operations or cache state is not represented/observed.
3. **Residual physical variability:** repeated qualified conditions retain variable timings after known differences and measurement effects are examined.

A residual is not proof of irreducible randomness: omitted state or nondeterministic execution can remain. A deterministic duration function is a candidate. Interval-valued predictions or a conditional distribution may later be justified by evidence. Do not assume iid noise; do not use random draws to hide a missing dependency. Operation age or a bounded history may be needed, without reproducing a complete CUDA graph.

## 3 Minimum representation and transition map

The complete field-by-field map is [STATE_MAP.json](artifacts/stage1-mechanistic-20261120/STATE_MAP.json). Every candidate records its role, future effect, redundancy, observation availability, BLIS representation, omission risk and first-experiment priority.

The first representation keeps per-request identity/owner/phase, local waiting/running membership, progress, allocated KV ownership and pending chosen work. Local queue order matters when deciding admission. Per-rank counts are derived views. Track submitted/in-flight versus output-applied progress separately: native `num_computed_tokens` can be optimistic under async execution. It is not an independently observed GPU-completion counter.

A scheduled batch and token grants are decision outputs. They become pending-work state until the relevant completion/application boundary. Expert placement is fixed configuration with EPLB off. Expert counts are the work demand produced by actual gating, not an always-known state variable before gating. A critical path is inferred from dependencies, not an independent boolean state.

| Transition | Required evidence and dependency | What does not follow |
|---|---|---|
| Arrive/queue | Actual offer/acceptance and request-to-rank join | A planned offer proves server acceptance |
| Scheduler decision | Owner populations, ordering/readiness, remaining budget and actual branch | Running membership proves positive work |
| Allocation | Request, required/available/headroom and authoritative outcome | High usage proves an attempted failure |
| Grant/submit | Per-request positive grants and corresponding worker submission | Grant proves physical GPU execution |
| Expert execution | Actual participating ranks, dispatch/combine and necessary arrival dependencies | Expert count skew proves critical-path loss |
| Output application | Submitted work associated with returned/accepted output | Optimistic scheduler progress proves completed output |
| Terminal/release | Engine terminal, client terminal and physical ownership cleanup kept distinct | Client callback time proves post-free state |
| Later P/D | Source hold, destination allocation, payload completion, receive consumption, first grant and release | Transfer DONE equals scheduler admission |
| Later E1 | Immutable authority capture, complete candidates, selected binding, dispatch and terminal | Command success proves D2 executed |

The causal chain has feedback: admission shapes batches; execution duration affects residence; release changes future admission. It is neither a purely serial pipeline nor a monotone pressure-to-goodput law. Root condition, current binding constraint and D2-relievable dependency remain separate hypotheses.

## 4 Real system to BLIS mapping

BLIS explicitly stores request progress, queues, grants and KV ownership and separates batch formation from duration pricing. Its DPGroup uses a shared step derived from rank prices, with dummy/padding support. This is reusable machinery, not proof that the reduced EP dependency model is physically sufficient.

Two important conditional inputs must remain visible:

- BLIS `Request.OutputTokens` is supplied in advance. Replay with the recorded stop length is **conditional replay**. Independent prediction needs an approved known-length generation contract or a separately tested stop/length model; it cannot silently borrow held-out realized lengths.
- Expert imbalance can come from an external routing profile. Using measured future routing to price a step tests a conditional cost component. It does not establish prospective routing or full serving prediction.

The kernel adapter selects a NoOverlap cost and the group advances using rank costs. Inspect their target coverage rather than presuming all layer/stream dependencies are preserved. Rank-count/hardware-specific DeepEP coefficients and explicit fallbacks are not interchangeable empirical qualification. The existing native observer is a bounded capability, not a universal exporter; it can refuse streaming/adapter/agentic requests. No capability is expanded here.

## 5 Observation identity and semantic alignment

Each authoritative observation needs source producer, run and attempt namespace, group/rank/engine incarnation, phase, local sequence, clock domain/unit and effective time or uncertainty interval. Publication/fetch time is separate from the producer event. Preserve original wire IDs alongside the canonical experiment key and the evidence supporting each join. Never join different endpoints by matching transfer numbers alone.

Align by causal or semantic anchors: scheduler-decision completion, submission, output application and terminal. DP_DECISION, POST_FINISH and TRANSFER_ONLY keep their accepted native meanings. A POST_FINISH value cannot be visible before its effective modeled completion. No pre-decision snapshot is claimed by the existing API.

There is no universal atomic real DP snapshot. Preserve per-rank events and validated collective relations as a partial order. Equal timestamps or local step numbers do not establish correspondence. No collection-time global GPU synchronization is added to manufacture coherence. Cross-clock subtraction requires established alignment/error; otherwise compare local intervals and happens-before only.

The bounded episode schema uses verified normalized microseconds or null. Keep raw units/intervals in the original receipt; do not turn an uncertain interval into an invented point. The validator does not implement interval alignment or time-integrated trajectory statistics.

Missing fields are UNOBSERVED, unsupported phases are UNSUPPORTED and ambiguous joins are UNVERIFIED. None become zero, false or success. A clock interval overlapping another does not establish an ordering violation.

## 6 Comparison protocol

Use an error vector, with a hard structural gate ahead of numeric timing summaries.

1. **Identity and conservation:** immutable request-to-rank ownership in this fixed-binding domain, valid live refs, no duplicate request population, no unexplained allocations, positive grants only to declared active owners, and coherent source phases. Terminal plus active conservation applies only to the declared accepted cohort and complete lifecycle coverage.
2. **Discrete state:** compare canonical request membership and queue order where authoritative order is available. Compare allocated refs by request/rank and block multiplicity, not raw physical block numbers. Physical block IDs may be permuted between systems. An aggregate match with wrong owners fails.
3. **Decision/event agreement:** compare corresponding allocation outcomes, positive-token grant vectors and observed transition types. An impossible observed causal order fails; unconstrained concurrent events are not forced into one total order.
4. **Physical quantities:** retain block/token/request units and report per-component absolute and capacity-normalized discrepancies. Do not sum heterogeneous errors into an arbitrary weighted score. Headroom is not another allocation pool; cached/live/free categories must use the actual allocator semantics.
5. **Timing:** compare local duration/latency errors with uncertainty and repeat variability. Native CPU iteration elapsed is not GPU kernel duration. Keep diagnostic/profiled and unprofiled performance runs separate.
6. **Trajectory:** compare on the common input-anchored horizon, retain missing-event/coverage rates, cumulative progress differences, residence/occupancy area and long-run drift. Do not realign each run to an observed relief time or warp away errors.

For an observed scalar f and predeclared physical scale s, a descriptive time-integrated error is `integral |f_sim(t)-f_real(t)| dt / (H*s)`. Use it only with compatible clocks/coverage, retain raw error and do not treat it as a combined acceptance score. Small timing errors can amplify through discrete scheduling, so long-run drift alone does not diagnose the source.

Separate **conditioned one-step/component replay** from **free rollout using only initial state and permitted inputs**. The first localizes cost/transition errors; the second tests whether the representation closes sufficiently under its declared inputs. Reconditioning every step on real future state cannot validate a rollout.

Representation, dynamics and intervention-response errors overlap. A systematic residual explained by excluded history/content motivates state augmentation; a component mismatch with known corresponding state motivates transition/cost correction; a failure only in composition motivates dependency/resource investigation. None is identifiable from a single terminal metric.

## 7 Sufficiency tests and falsification

Use controlled repeated baseline episodes before interpreting variability. Compare matched-length different content, different rank ownership and different histories reaching similar summaries. Do not claim these variations isolate one mechanism. Expert routing is measured as a response unless an independently approved intervention actually controls it.

Test whether an omitted variable improves prediction of next-event type, grant, progress or completion on independent conditions after permitted state/input differences are accounted for. Approximate matching is not equality of full states. Token-count imbalance, work imbalance, timing imbalance and critical-path contribution remain distinct. Add a variable only for a demonstrated explanatory/predictive gain; no predefined bottleneck taxonomy.

If a fully detailed state becomes necessary to explain every event, narrow the claim before building a second execution engine. A request/KV model with a conditional group-service law is a legitimate simpler alternative. BLIS is not required to win.

## 8 Five offline deliverables and status

| Approved task | Concrete output | Offline completion boundary |
|---|---|---|
| Domain and boundaries | Sections 1–2 and STATE_MAP | Determinism/hidden information/variability separated; no mandatory stochastic kernel |
| Real-to-BLIS state/transitions | Sections 3–4, STATE_MAP and SOURCE_RECEIPT | Selected exact code references and gaps; no physical equivalence claim |
| Observation and alignment | Section 5, episode schema and synthetic examples | Identity/clock/phase requirements executable on limited offline receipts; no producer installed |
| Comparison protocol | Section 6 and bounded validator/negative controls | Ownership/decision/order failures cannot be averaged away; no numeric accuracy threshold chosen |
| Minimum EP2 experiment | Measurement plan and nullable run manifest | Clear first-run inputs, collection levels and blockers; no deployment or GPU release |

The validator supports a deliberately small no-prefix-sharing/no-PD normal-lifecycle example domain. It does not cover rejected/cancelled/preempted requests or certify complete client-offer accounting; those outcomes still belong in the physical client ledger. Partial producer/phase coverage cannot be upgraded by this checker. It demonstrates the comparison contract and reports unsupported/unknown coverage; it is not a general serving verifier or proof of real receipt authenticity. Validation outcomes and all local attempts are retained in the artifact directory.

## 9 Existing gates and next action

Existing PREREGISTRATION, ROADMAP, TASKS, DECISIONS, raw logs and milestone statuses are unchanged. The new six-stage direction places two-GPU calibration before four/six-GPU composition, while the canonical M1-007 prerequisite requires six-GPU qualification before C. This is an explicit **OPEN_CALIBRATION_PREREQUISITE_CONFLICT**: the owner must approve a scoped component-calibration distinction or amend the dependency before Stage 3. It is not a reason to invent a six-GPU prerequisite for a separately authorized two-GPU functional/observation diagnostic.

Stage 1 approval does not accept G0 or spending. Named two-GPU execution approval and its applicable G0 decision/dated exception remain necessary. Qualification data are excluded from performance fitting; future component training and independent holdout need prospective lineage. No SLO, knee, margin, seed range or statistical budget is silently selected here.

After review, the smallest next task is a capped two-GPU collection adapter/episode using existing rank endpoints and private profiler controls, plus only the bounded missing scheduler export if a requested decision claim needs it. Full P/D joins, NIXL collection, D2 readiness, policy and simulator extensions are deferred.
