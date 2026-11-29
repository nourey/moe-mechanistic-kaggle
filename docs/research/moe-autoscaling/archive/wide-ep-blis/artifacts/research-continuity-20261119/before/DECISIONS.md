# Architecture decision log

**Revision:** 8 · **Updated:** 2026-11-01 · **Approval:** M0-001..003 bounded scopes completed; M0-004 remains approval-dependent; M0-005 planning/documentation only approved. Architecture acceptance, G0, implementation and M1 execution remain unapproved.

All choices below are **PROPOSED**. They are recommendations for external review, not implementation approval. No backend, GPU topology, budget, or experiment has been selected as accepted.

Statuses: **PROPOSED**, **ACCEPTED**, **REJECTED**, **SUPERSEDED**. Acceptance requires an explicit human approval reference, date and scope. A superseding entry links both directions and preserves the original evidence. Technical review and task completion do not automatically change decision status. See [ROADMAP.md](ROADMAP.md) for gates and [EVIDENCE.md](EVIDENCE.md) for claim boundaries.

## AD-001 — Engine family

- **Date/status:** 2026-10-30 / PROPOSED.
- **Question:** Which BLIS engine representation can support the first MoE P/D experiment without an excessive port?
- **Alternatives:** compatibility 0.29; compatibility 0.31; new core 0.32 with explicit P/D/external-rank integration; defer BLIS and use the simpler model.
- **Evidence:** E-M0-001 through E-M0-005 freshly reconfirm selectors, rank-view handoff and core refusals. Executed 0.29 TP4×DP2/EP 1P1D tests establish logical completion/conservation/replay. Executed 0.31 P/D coverage is DP1 offload replay equivalence, not the same DP2 contract. Core 0.32 DP and NIXL component tests pass separately but do not remove runtime P/D/external-rank refusals.
- **Proposed choice:** start with **compatibility 0.31 for the proposed Qwen/H100 physical pairing** (E-M2-001 through E-M2-006); retain the existing **0.29 TP4×DP2/EP 1P1D fixture as the executable software regression control**. Exact Qwen/0.31/TP1/DP2 P/D and static 1P2D remain unexecuted and require an approved fixture/qualification increment. Final selection remains M0-004 plus explicit approval.
- **Trade-offs:** compatibility already has role-specific construction, host handoff and per-rank views, so it requires less runtime integration. It still needs a correctly sized static 1P2D scenario, combined topology assertions and physical calibration. Both paths already use engine.Engine/EngineDriver; core migration is not justified merely to obtain a common driver. Core offers direct 0.32 behavioral golden coverage but needs faithful connector/per-pool/external-rank integration.
- **Reconsider if:** selected GPU features require core-only behavior, compatibility mismatches materially affect queues/KV/transfers, or upstream implements the missing path.
- **Resolution prerequisite:** M0-001 supplies bounded evidence/recommendation; final selection requires M0-004. Status remains PROPOSED; no backend choice is accepted by the preflight.

## AD-002 — Exact vLLM and backend stack

- **Date/status:** 2026-10-30 / PROPOSED.
- **Question:** Which exact engine/backend/image versions define the first fidelity claim?
- **Alternatives:** align GPU vLLM to a supported compatibility version; port simulation to the desired GPU version; accept a documented mismatch only if bounded by evidence.
- **Evidence:** E-M0-001, E-M0-003 and E-M0-004 reconfirm current selector 0.29/0.31/core 0.32 and guide 0.30 at llm-d `abffd56119e27c412be15a0e8ae34bd7b25eb322`. Shipped package v0.32.0 is not the scenario engine version. Core pricing still discloses 0.31 assumptions. The 0.29 reference fixture is a software control, not GPU-version equivalence.
- **Proposed choice:** **real vLLM 0.31.0** source `db9527a46873454610df6dbedf79a36d6bf1a7f6` paired with V-SHIP `99d3fd73d0814bfcb54ff263d7f79accbaccba2e`, scenario `engine_version: "0.31.0"`, kernel K. Use the same real release/cache format on P,D1,D2: NIXL metadata protocols differ (.29=9, .30=11, .31=13). Do not relabel guide 0.30 or mix real versions. Pin image digest, CUDA/driver, attention backend, DeepEP/NIXL and EPP/sidecar at G0; those artifacts remain TBD. Explicit DeepEP HT implies graphs NONE at DP2; default allgather/reduce-scatter is a distinct genuine-EP alternative. E-M2-003/005 record source support, missing exact execution and EP2 coefficients. **This pairing is PROPOSED, runtime-unqualified and unapproved.**
- **Trade-offs:** a supported pilot may differ from production; that is a separate fidelity domain and requires later target validation.
- **Reconsider if:** pin changes, backend/graph/quantization changes, newly required features are refused, or differences exceed error budgets.
- **Resolution prerequisite:** M0-001 through M0-004; record version-specific exclusions, not a union of repository features.

**M0-004 refinement (E-M4-001):** FD-001 conditionally selects this source pair, not installed artifacts. G0 freezes exact input/base-image/build/config pins and approved patch scope; reviewed derived B′/V′/K′/F′ source/build/image/config digests are frozen before their evidentiary use. No experiment uses a floating image, and future output artifacts are not falsely required before authorizing their bounded construction. Actual .31 target execution/fit remains M1 qualification, not an AD-002 approval fact.

## AD-003 — First model and GPU topology

- **Date/status:** 2026-10-30 / PROPOSED.
- **Question:** What is the smallest genuine MoE/EP P/D experiment with identifiable behavior?
- **Alternatives:** TP1/PP1/DP2 with EP spanning the two devices per group; a wider memory-fit MoE group; actual guide DP16; dense-model mechanics only.
- **Evidence:** E-M2-001 through E-M2-006 pin original Qwen3-30B-A3B revision `ad44e777bcd18fa416d9da3bd8f70d33ebb85d39`, exact BF16 tensor geometry, weight floor 29.87051 GiB/GPU and KV 96 KiB/token/owning rank. Example16-GiB KV +1-GiB intra-node HT buffer leaves 20.44063 GiB for all other residuals inside an illustrative .85×79.1895752-GiB reference budget. Residuals are unmeasured, not proven below that threshold. Existing control is TP4×DP2/GB200; guide is16 GPUs/group. Neither establishes this fit.
- **Proposed choice:** original **Qwen3-30B-A3B BF16, six H10080GB SXM-class allocated devices**, P+D1+D2 each TP1/PP1/DP2/EP2, identical D settings, D2 allocated/resident in both warm arms. Initially propose max length 8192, batched tokens 2048 with chunked prefill, scheduler max sequences 32, BF16 KV/block16, planned KV≥16 GiB/rank subject to actual auto profiling; compatibility refuses explicit manual KV bytes and measured/kernel blocks must be reconciled in later approved work; no quant/offload/speculation/EPLB and APC off for transfer proof. **Physical topology remains unselected.** Evaluate one-host, three-host and packed-D two-host layouts against actual availability and the research bottleneck (E-M3-005). Earlier separate-host preference based on present BLIS locality is withdrawn: adapt representation to the chosen experiment or bound the claim explicitly. Availability/SKU/topology remain unknown. **Memory fit and simultaneous residency are conditional, not validated GPU behavior.**
- **Trade-offs:** six allocated GPUs are the device floor for three concurrent DP2 groups, not a guaranteed available host inventory or cheapest rental unit. EP overlaps DP×TP. The pilot preserves genuine expert exchange, rank synchronization, per-rank KV, P/D handoff and independent D supply; it cannot establish DeepSeek/MLA, wide/cross-node EP or cold lifecycle fidelity. Reducing KV/batching changes the measured domain; a smaller model does not reduce this device floor. H200 or twelve-GPU TP2/EP4 alternatives require new hardware/parallelism calibration.
- **Reconsider if:** weights/KV do not fit, width-two EP/backend is unsupported, P/D cannot run, or the pilot removes the target-relevant bottleneck.
- **Resolution prerequisite:** M0-002, M0-003, M0-004; actual usable KV capacity confirmed under M1.

## AD-004 — Warm activation before dynamic construction

- **Date/status:** 2026-10-30 / PROPOSED.
- **Question:** Which capacity intervention provides the earliest meaningful falsifier?
- **Alternatives:** preinitialized group eligibility; dynamic construction and loading; immediate full autoscaler; throughput multiplier or recorded-metric replay.
- **Evidence:** E-SRC-003 through E-SRC-007 and E-M3-001/002/003/005. P/D readiness currently covers singleton endpoints; existing IsRoutable is also checked on bound transfers, so it cannot safely substitute for a new-admission eligibility predicate. Real .31 supervisor checks all local children, which can cover a complete single-pod DP2 group, but does not provide EPP admission/epoch coordination.
- **Proposed choice:** preconstruct P/D1/D2; add explicit manifest group/incarnation→rank→endpoint mapping. Keep allocation, initialization, all-member readiness, discovery and new-admission eligibility distinct. Publish a complete D2 candidate-set epoch at effectiveτ with no partial decision-visible membership, preserving old bindings, queues and KV/transfer ownership. Use one declared routing authority or acknowledgment fence for real replicas and measure adoption skew; Kubernetes API-write time is not automaticallyτ. Validate causal response before cold lifecycle work. No group gate has been implemented.
- **Trade-offs:** isolates dispatchable capacity and avoids provisioning confounds, but establishes no allocation savings, cold-start or reclamation fidelity.
- **Reconsider if:** the real endpoint gate changes other state materially or cannot be reproduced; then model/measure those effects explicitly.
- **Resolution prerequisite:** M0-003, M0-004, M2a task scope approval; no activation implementation has begun.

**M0-004 refinement (E-M4-002):** real gate preparation/qualification is explicitly owned by new M1-007 before M1-003. Simulator group activation remains M2a. Qualification uses separate Q-FUNCTIONAL data and establishes functionality/causal ordering only; it cannot train or score warm-capacity effects. A single authority still needs captured epochs, complete cached membership and authoritative acknowledgment; ordinary endpoint discovery/annotation updates are not the gate.

## AD-005 — Embedded versus external EPP and endpoint mode

- **Date/status:** 2026-10-30 / PROPOSED.
- **Question:** How much real routing code and deployment behavior should the first experiment include?
- **Alternatives:** built-in router; pinned embedded EPP fork; external EPP with serving adapters; internal/hybrid versus external-rank DP routing.
- **Evidence:** E-SRC-006, E-SRC-007, E-SRC-012 and E-M0-002/003/005, E-M2-004/005. Embedded EPP uses virtual HTTP and a pinned fork. Compatibility P/D forces independently routed ranks; per-endpoint readiness is not group readiness. Generic external endpoint/lockstep CPU tests passed, but combined P/D+DP+two-D topology/eligibility remains untested. Core external DP is refused. Real .31 multi-port supervisor can spawn two external-rank children in one two-GPU pod; pure-external local size 2 alone is invalid. Six rank HTTP endpoints and rank-specific NIXL side channels need correct group namespaces/ports and routable hosts; vLLM launcher support does not establish EPP discovery.
- **Proposed choice:** pin compatible embedded EPP and externally routed rank endpoints for the first supported P/D pilot; add a group admission barrier above all member endpoints. E-M3-001/004 define canonical identity and observation joins, deduplication, units and publication clocks. Use actual returned P engine/request/address metadata for NIXL, not inferred rank/port identity. EPP inflight requests and estimated tokens are separate metrics; no native group-eligibility metric is assumed. R=`e8d54cdbdb3c5edb58ebfd362564d9679cea544e` and embedded F=`3ee50d490cd99a5c7c1046b2171f4602e4c133b2` are source-audit pins, not matching image acceptance. Exact EPP/sidecar/plugin/collector configuration remains for M0-004. External EPP remains conditional.
- **Trade-offs:** fast real-code reuse, but not the guide's floating latest artifact or a deployed router's discovery timing by default. Internal LB is a distinct implementation claim.
- **Reconsider if:** measured routing/adoption differs materially, the needed config cannot be ingested, or external deployment behavior changes policy outcomes.
- **Resolution prerequisite:** M0-003, M0-004 and a pinned compatibility record; external bridge separately reviewed in M6.

**M0-004 conditional recipe:** propose one real EPP process and NIXLv2 sidecar from the same reviewed **F-derived source** as the embedded EPP, using Real versus hosted runtime; F base `3ee50d490cd99a5c7c1046b2171f4602e4c133b2`. R remains an inspected upstream alternative, not a matching image. Initial recipe is always P/D with external rank endpoints and fixed independent per-role cyclic routing, excluding load/prefix/capacity-based routing and cross-revision/HA behavior. A new shared group-admission screen/manual commit acknowledgment and any role-scoped picker adaptation are proposed M1-007 work. Restrict the screen/filter composition or validate complete groups after composition; test both Real/hosted profile orders and cursor independence. Current F shared picker state and Hosted-only sorting do not prove parity. Exact recipe/build/image pins and human approval remain open.

## AD-006 — Standalone simulation and Kind

- **Date/status:** 2026-10-30 / PROPOSED.
- **Question:** Should actual Kubernetes controllers be in the first inference-model loop?
- **Alternatives:** standalone DES; live Kind closed loop; separate inference and control-plane conformance experiments.
- **Evidence:** E-SRC-007, E-SRC-013, E-SRC-014, E-SRC-015, E-SRC-016. Controller mechanics exist, but current simulation transport is virtual and metric/group units need work. Mechanics fixtures do not establish physical inference behavior.
- **Proposed choice:** fast standalone model with embedded EPP; separate Kind conformance scenario. Build a live bridge only if actual timing/actuation changes a decision; begin at 1× wall-clock pacing.
- **Trade-offs:** separate evidence is easier to interpret and faster, but does not initially claim an end-to-end real-controller simulator. Real Prometheus/HPA timers cannot remain unscaled in an accelerated loop without distortion.
- **Reconsider if:** HPA stabilization, reconciliation or endpoint adoption cannot be represented adequately or changes a held-out ranking.
- **Resolution prerequisite:** M0-004 for initial architecture; M6-001 plus explicit approval before any bridge.

## AD-007 — BLIS versus simpler calibrated capacity model

- **Date/status:** 2026-10-30 / PROPOSED.
- **Question:** Does BLIS add enough validated decision value to justify maintaining it?
- **Alternatives:** extend BLIS; state-dependent P/D queue/KV/shared-transfer model; limited offline counterfactual; direct GPU policy calibration; BLIS inference with simple group actuator.
- **Evidence:** E-SRC-008, E-SRC-009, E-SRC-010, E-SRC-011 and E-REP-001. Detailed equations exist but communication approximations and partial validation remain. No held-out target intervention was established.
- **Proposed choice:** build a modest simpler baseline using the same calibration data, freeze both before treatment, and decide at G3. Prefer the simpler model if it meets the same decision budgets and BLIS adds no demonstrated value; retain direct GPU validation in either path.
- **Trade-offs:** BLIS can explain batching/KV/rank effects; the simpler model is cheaper and potentially easier to identify, but may miss those effects. Offline telemetry replay cannot supply changed-state counterfactuals.
- **Reconsider if:** one model fails a discriminating holdout, maintenance cost changes, or later policy actions require mechanisms the simpler model lacks.
- **Resolution prerequisite:** M1-005, M3-003, M3-004. No winning model selected.

## AD-008 — Estimands, budgets and data separation

- **Date/status:** 2026-10-30 / PROPOSED.
- **Question:** What constitutes decision-quality fidelity, and how is leakage prevented?
- **Alternatives:** pooled throughput/latency MAPE; absolute outcomes only; paired causal effects plus trajectories, complete accounting and uncertainty.
- **Evidence:** E-SRC-008, E-SRC-011 and E-REP-001; upstream aggregate tooling has provenance/coverage caveats and all published anchors are partial.
- **Proposed choice:** predeclare paired warm-capacity estimands, SLOs, economically useful effect sizes, error/precision budgets and partitions in M0-005. Reserve evidentiary two-eligible-D performance outcomes from initial fitting. M1-007 Q-FUNCTIONAL probes may enable D2 solely to qualify the gate; their whole runs are permanently excluded from fitting, static/intervention scoring, budget tuning and performance-based workload selection. Functional repairs/settings require versioned requalification and fresh frozen partitions, never relabeling observed runs as fresh holdout. E-M3-003/004 separate client-parent outcomes from stages/attempts/handles, including SSE errors after HTTP200 and native request_success error/abort observations. M1 must capture/verify raw scheduler classification and physical observations plus any existing EPP-input visibility; M5 extends policy publication, aggregation and delays without inventing semantics or granting raw-state look-ahead. Illustrative budgets require approval.
- **Trade-offs:** requires more disciplined records and repeated runs but avoids survivor bias, before/after confounds and treatment fitting. Insufficient precision yields an inconclusive result.
- **Reconsider if:** SLOs, economic margins, workload family, action domain or instrumentation change. Previously observed holdouts cannot silently become fresh validation.
- **Resolution prerequisite:** M0-005 and gate review before data/model tuning.

**Historical unaccepted M0-005 v0.1.0 draft (E-M5-001..003; superseded by v0.2.0):** [PREREGISTRATION.md](PREREGISTRATION.md) v0.1.0 defines intent-anchored matched all-resident C/T cohorts, deadline-observed joint-SLO goodput, failures/unfinished accounting, Q/C/S/I/PT/PF ownership, fixed evaluation/seed/freeze rules and independent baseline comparison. Proposal: useful gain=.20×a named frozen one-D engineering reference, effect discrepancy≤half that margin and combined precision≤quarter; real SLOs/reference floor/harm/physical margins and inferential validity remain approval inputs. Both absolute levels and causal effects must pass; no broad-interval or average-only equivalence. Shared decision metrics judge both models; extra layer/step physics checks constrain BLIS alone. Q data never fits/tunes performance; separate zero-inference C-CTRL probes identify only idle control components. Actual manifests/predictions are not materialized or frozen. Design audits support these principles; final written-protocol statistical/approval signoff remains pending. AD-008 remains PROPOSED.

**Historical2026-10-31 unaccepted v0.2.0 reconciliation (E-M5-004..006):** [PREREGISTRATION.md](PREREGISTRATION.md) v0.2.0 separates sender delivery validity from serving failure; fixed cohort/denominator from SLO and ascertainment deadlines; known noncompliance from censored unknowns. Both GPU and model classifications use the same frozen usefulness margin; nonsignificance never establishes ineffectiveness. The20% reference fraction, physical/effect budgets and12–40 counts remain illustrative. C-only prospective precision must fit approved GPU-hour limits; no adequate n is known. [RESOURCE_WORKSHEET.md](RESOURCE_WORKSHEET.md) and [G0_DECISION_PACKET.md](G0_DECISION_PACKET.md) specify conditional costs, exact owner choices, missing pins and distinct construction/qualification gates. No AD has been accepted. Owner direction approval and final statistical signoff remain pending; a new independent-review attempt hit usage limits. Source/CPU feasibility is not target GPU evidence.

**Current2026-11-01 review amendments (E-M5-007..009):** v0.3.0 withdraws the .98×planned-rate C-search stability proposal. A future operational rule uses actual submitted arrivals, terminal/backlog conservation, fully followed arrival cohorts, fixed information/horizon requirements, simultaneous search-risk control and a third UNRESOLVED label; all numeric tolerances/risks remain approval inputs. Positive I-D additionally needs C-only headroom/shared-resource/sensitivity/precision screening;1.10mu offered with u≈.18mu and GP_C≈mu cannot deliver >u merely by removing D pressure. Core-first RQ/RC1/RC2/RS/RI spending is proposed; full-server/idle/unused allocation is charged. No sample count or legacy forecast proves precision. Actual budgets, CI validity, SLOs, usefulness/harm/error margins and final domain remain unapproved. AD-008 remains PROPOSED.

## AD-009 — Dynamic lifecycle and claim expansion

- **Date/status:** 2026-10-30 / PROPOSED.
- **Question:** When should lifecycle, policy, and production-scale investments begin?
- **Alternatives:** build all features first; gate investment on M3; abandon simulation after any missing feature.
- **Evidence:** E-SRC-003, E-SRC-004, E-SRC-005, E-SRC-010, E-SRC-012 and the research verdict; feature gaps are distinct from unidentifiable target effects.
- **Proposed choice:** M4+ implementation only after G3 supports continued BLIS investment and the next bounded scope is approved. GPU-time savings require actual allocation/lifecycle validation. M7 expands each mechanism/claim only with target-relevant evidence.
- **Trade-offs:** delays broad infrastructure but exposes physical failures early; a bounded failure can lead to model revision or a simpler model without declaring all simulation impossible.
- **Reconsider if:** a narrower alternative can answer the decision, an upstream change removes work, or target hardware is unavailable.
- **Resolution prerequisite:** M3-004 and later gate-specific reviews; no future work authorized.

## M0-004 decision and approval-readiness table

Every status remains PROPOSED. “Ready” means a bounded design facet is defensible for explicit human approval now, not that permission has been received or an implementation/GPU claim validated. Partial approval must name the facet; it does not silently accept the unresolved remainder of an AD entry.

| Decision | Proposed disposition / rationale | Human approval boundary |
|---|---|---|
| AD-001 | Compatibility family for first bounded domain; .29 control retained; avoid unapproved core P/D port | Ready for direction approval. Exact target fixture and physical fidelity remain unvalidated |
| AD-002 | Real .31 source / compat .31 source pair, immutable baseline→derived manifest stages | Source pair may receive conditional direction approval; full artifact/config bundle remains PROPOSED pending input pin closure/G0 and later qualification |
| AD-003 | Qwen BF16, three independent TP1/PP1/DP2/EP2 groups and six allocated devices | Logical/model hypothesis may receive conditional approval; layout/access/SKU/fit remain open. No topology selected for simulator convenience |
| AD-004 | Warm complete-group admission, preserve existing bindings/state, charge idle D2 | Ready for mechanism-boundary approval. Real mechanism must pass M1-007 before calibration; simulator activation remains M2a |
| AD-005 | Single real F-derived authority + matching embedded source; explicit epoch acknowledgment, restricted composition, fixed per-role routing | Authority/contract direction can be approved conditionally. Exact plugin/control/picker/build/image/config and qualified Real/hosted parity remain PROPOSED; no existing gate claimed |
| AD-006 | Standalone inference study; defer optional Kind bridge | Ready for initial scope approval; no Kind implementation authorized |
| AD-007 | Fair simpler-model comparison on the same permitted data | Ready for comparison principle approval; no winner/performance evidence established |
| AD-008 | Q separation, M1 raw semantics, M5 policy visibility, later paired heldouts | Separation principles ready; actual SLOs, estimands, error/precision budgets and final partitions remain PROPOSED until M0-005 review |
| AD-009 | Broader lifecycle/policy/target-scale work only after relevant gates and explicit scope | Ready for investment-boundary approval; no future gate passed |

See [FD-001 and bounded M1 brief](ROADMAP.md#fd-001) for included/excluded behaviors and source/qualification stop conditions. M0-004 packet delivery does not accept any row. G0 remains NOT ACCEPTED.

## Approval/change record

No architecture approval has been recorded. On 2026-10-30, the user explicitly approved **M0-001 only** in “Execute M0-001 — BLIS Backend and Version Compatibility Preflight”: current source verification, narrow existing CPU tests, four project-record updates, then stop for review. It excludes M0-002, feature implementation, GPU experiments, PRs, commits and pushes. AD-001/002 were refined from its results; all nine decisions remain PROPOSED.

M0-001 completed its source/CPU preflight and independent review (E-M0-001 through E-M0-006). Its VALIDATED task status confirms only that bounded investigation. It does not accept AD-001/AD-002 or authorize M0-002.

On 2026-10-30, the user separately approved **M0-002 only** in “Execute M0-002 — Model, Hardware and Memory Feasibility”: bounded source feasibility research, arithmetic, qualification planning and four-record updates; no implementation, GPU experiments, commits/pushes/PRs or subsequent tasks. The user confirmed hardware availability/topology is unknown and requested evaluation of both layouts. AD-001/002/003/005 now incorporate that research; all nine decisions remain PROPOSED. Completion/review of this research does not authorize M0-003 or accept the proposed GPU stack.

On 2026-10-31, the user separately approved **M0-003 only** in the pasted “Execute M0-003 — Endpoint, Transfer and Group-Observation Contracts”: read-only source investigation, documentation and optional narrow existing CPU tests. E-M3-001 through E-M3-006 support identity, admission, transfer and observation proposals, including limitations. AD-003's topology convenience preference is withdrawn; all layouts remain candidates. AD-004/005/008 incorporate the contract findings. All nine decisions remain PROPOSED; no M0-004, implementation or GPU approval is inferred.

On 2026-10-31, the user separately approved **M0-004 research only** in “Execute M0-004 — Bounded Fidelity Domain Review”: repair the real-gate prerequisite and M1/M5 metric boundary, reconcile a conditional domain, prepare a bounded M1 brief and update these records. No architecture decision was approved by that instruction. E-M4-001 through E-M4-003 and independent source/design review support this proposal. Human acceptance, input-manifest completion, M0-005 preregistration and final G0 remain open; no subsequent task or implementation began.

On 2026-10-31, the user approved **M0-005 bounded research/documentation only** in “Execute M0-005 — Preregister Experimental Estimands, Data Partitions and Fidelity Budgets”. The user reported positive preliminary architectural review while explicitly preserving pending formal architecture approval, immutable stack closure and G0 acceptance. Protocol/templates are drafts; SLOs/budgets/statistical validity, final manifests and human decisions remain pending. No AD status changes, M1 execution, GPU experiment or final G0 acceptance are authorized by this instruction.

For later approval, append decision IDs; explicit human date/reference/scope; selected immutable configuration; accepted exclusions/budgets; permitted task(s); required review; reconsideration triggers. Do not infer architecture acceptance or subsequent-task approval from preflight completion.

On 2026-10-31, “M0-005 Final Review — Resolve Protocol Ambiguities and Prepare G0 Decision Packet” authorized bounded reconciliation/documentation only. The user accepted the overall methodology as a sound direction while explicitly withholding protocol/architecture/G0 acceptance. v0.2.0 and schema2 supersede only unaccepted draft proposals; pre-review v0.1.0/revision6 files/hashes are preserved. The six O1–O6 owner decisions, missing immutable inputs and independent final signoff remain open. G0 NOT_ACCEPTED; M0-004/M0-005 IN_PROGRESS; all9 ADs PROPOSED. No construction, fitting, GPU action or subsequent task was executed.

## CP-001 — Separate CPU-construction amendment proposal

- **Date/status:** 2026-11-01 / PROPOSED_NOT_APPROVED. This is a scoped gate-change proposal, not a tenth accepted architecture decision.
- **Active rule retained:** full G0/input approval and explicit scope precede implementation. No owner instruction has accepted a CPU exception; the current request permits documentation/read-only source work only.
- **Proposed change:** a separately dated owner authorization could permit only the M1-001 compatibility .31 Qwen P+D1 fixture/.29 control, rank/resource/inert-D2 ledger and explicit KV-input interface in the [six-file inference-sim lane](ROADMAP.md#cpu-construction-files), with pinned CPU inputs/toolchain and≤5engineer-days/40hours including future logical tests/review. Full protocol numbers, hardware/image closure and GPU approval would not be entry inputs for that limited construction facet; they remain mandatory for full G0/physical study.
- **Ownership:** M1-001 implements configuration/input/ledger; M1-002 reuses/verifies existing source hold/D reservation machinery first and owns any required normal P pin→notify→release/D reserve→load→run and raw classifier changes plus correlated capture. M1-001 cannot claim those physics gaps closed. M1-002 has its own future scope. Real admission qualification stays M1-007; simulator D2 activation stays M2a.
- **Stop:** any unlisted file, dependency/schema/CLI/core/scheduler/transfer/routing or heterogeneous-KV extension, unpreserved provenance or effort overrun returns to scope approval. Passing narrow logical tests would not pass G0/G1 or qualify real GPU behavior. No tests are authorized or executed in this revision.
- **Related decisions:** AD-001/002/003/005/008 remain PROPOSED. Accepting a future narrow construction facet must name the facet and does not silently accept the remainder. See [G0 decision packet](G0_DECISION_PACKET.md#cp-001) for minimal inputs, exact lane, requested owner permission and full-G0 blockers.

On2026-11-01, the user reports independent roadmap review completed and requests six groups of revisions while explicitly authorizing only planning documents/read-only source inspection. These revisions do not accept CP-001, architecture, numeric thresholds, any study budget, full G0 or M1 execution. All prior approval/evidence records are preserved; the completed-review report and requested changes replace the stale assumption that no external review occurred, without inventing review text or formal acceptance. M0-004/M0-005 remain IN_PROGRESS and every AD PROPOSED. Full M1 effort is now a proposed8–16engineer-weeks including integration contingency; historical3–6weeks and derived aggregates are not current commitments.
