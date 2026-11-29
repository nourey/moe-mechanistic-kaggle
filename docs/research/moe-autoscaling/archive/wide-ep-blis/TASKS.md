# Engineering tracker

**Revision:** 17 · **Updated:** 2026-11-19 · **Executed-evidence cutoff:** 2026-11-10 · **Documentation/source review:** 2026-11-19 · **Execution approval:** documentation preservation only.

M0-001/002/003 and bounded CPU M1-001 remain VALIDATED (4 tasks). M0-004/M0-005, M1-002 and M1-007 are IN_PROGRESS (4 tasks). The remaining 27 tasks retain TODO. M1-007 records separately scoped CPU work already executed. Its physical Q-FUNCTIONAL acceptance is open. Earlier CP, native drain and host-linkage dispositions retain their original scopes. G0 remains NOT_ACCEPTED and ADs remain PROPOSED. Q/C/S/I GPU experiments remain unexecuted.

## 2026-11-19 supplement — continuity before implementation

Read [the handoff](RESEARCH_HANDOFF.md), [causal reference](MOE_CAUSAL_REFERENCE.md), [contract v0.1](PD1_GPU_MEASUREMENT_CONTRACT.md) and [conflict register](DECISIONS.md#research-continuity-register-2026-11-19). E-R-001 preserves six historical report exports, original requests, selected existing receipts/logs and current source/upstream provenance. No test, simulator/serving edit, GPU run or calibration was performed. Counts and task statuses below are unchanged.

**Proposed next bounded task, not started:** client request ledger + P/D identity correlation, first inventorying reusable benchmark output fields. Preserve eligible scheduled offers/attempts, actual submission, chunks/count semantics, errors/unknown outcomes, endpoint/core/rank namespaces and causal joins. Follow with separately approved bounded scheduler/KV receipts and actual P/D-linked all-rank diagnostic profiling. These are candidates, not newly approved tasks or mandatory full expert instrumentation before every first measurement.

The contract's four-GPU Q-PD1 and descriptive M stage do not waive full six-GPU M1-007 before C or create an approved data partition. Actual-send and scheduled-offer TTFT remain distinct pending O1; no invented SLO, margin, deadline, knee or statistical budget. Continue immutable stack/hardware/access and O1–O6 closure in parallel. Stop for review of this preservation packet before implementation. G0 remains NOT_ACCEPTED; M1-002/M1-007 remain IN_PROGRESS.

## Status, priority, dependency and evidence rules

- **TODO:** not started under this roadmap. Prerequisites/approval may still be missing.
- **IN_PROGRESS:** an approved task is actively being performed; record owner, start date and scope reference.
- **BLOCKED:** an attempted task cannot progress; record the actual obstacle, attempted resolution and next action. Do not premark all conditional future tasks BLOCKED.
- **DONE:** the deliverable is complete and reviewed, its required local checks have actually run with recorded results, and acceptance criteria for delivery are met. Code written or test source present is insufficient. Name any remaining independent/physical validation.
- **VALIDATED:** the task's specified independent evidence is recorded and supports its bounded claim. CPU-only tasks can be validated by executed checks/review; GPU-dependent claims require the specified GPU evidence. A task does not inherit validation from its dependency or milestone title.
- **P0:** first falsification path; **P1:** conditional lifecycle/policy/target follow-on; **P2:** optional integration.
- **CPU:** source/design/test preparation, no GPU; **SIM:** executed BLIS/analysis on CPU; **SMALL_GPU:** selected small MoE/EP hardware; **WIDE_GPU:** target-width/multi-node hardware. Artifact-consuming SIM tasks need GPU data but not direct GPU access.
- Dependencies must reach VALIDATED for the claim relied on, unless explicitly marked a drafting/preparation dependency. Gate tasks also require the recorded human decision. CPU preparation may overlap collection; this is not permission to bypass a physical gate.
- **B0:** explicit task execution approval absent. It applies to tasks other than the specifically approved M0-001 through M0-005 bounded scopes. M4+ also require G3 continuation approval; Kind and target hardware work require their own scopes.
- Effort is engineering working time with approximately factor-two uncertainty; hardware/access/review waits are excluded. Milestone totals and re-estimation rules are in [ROADMAP.md](ROADMAP.md#milestones-dependencies-and-decision-gates). Do not sum overlapping task estimates as a schedule.

For each session, append commands/results/artifact IDs in [EVIDENCE.md](EVIDENCE.md), update statuses and ROADMAP Current State, and record changed files, existing commits or uncommitted digest, decisions, blockers and next task. Do not commit merely for tracking.

## M0 — Stack and fidelity-domain selection

<a id="m0-001"></a>

### M0-001 — Reconfirm the engine/version execution boundary

- **Status / priority / class / GPU:** VALIDATED / P0 / CPU / no.
- **Description:** inspect current immutable upstream revisions and build a backend-version/configuration matrix. Distinguish compatibility 0.29/0.31 from core 0.32; verify P/D, external DP, connector and engine factory paths. The user's M0-001 approval additionally permits narrowly scoped existing CPU tests; no feature port, dependency workaround, GPU experiment or subsequent task.
- **Dependencies:** none; explicitly approved by the user on 2026-10-30 in the message titled “Execute M0-001 — BLIS Backend and Version Compatibility Preflight”. Owner: ROOT; bounded source audits delegated read-only; ROOT owns test execution and documentation.
- **Targets:** `inference-sim/inference-sim`: `cmd/engine_driver_build.go`, relevant ranges of `cmd/engine_build.go`, `cmd/kernel_pd_dp_test.go`, its scenario; `blis-vllm`: runtime `core/vllm/engine.go` and selected compatibility factory.
- **Deliverable:** E-M0-001 through E-M0-006 and the backend matrix in EVIDENCE.md; raw logs/commands in artifacts/m0-001-20261030/. AD-001/AD-002 propose compatibility and the executed 0.29 software control, without accepting the real GPU stack.
- **Acceptance:** no capability union across versions; fixture TP4×DP2/EP and unverified TP1/DP2/EP2 kept distinct; guide 0.30 mismatch explicit; smallest supported route and unsupported mechanisms identified.
- **Required tests / validation:** fresh source-to-claim audit, narrow existing CPU tests where practical, and independent review. Record commands/results or actual execution blockers; no prior inspection is relabeled as a passed test. An unresolved path remains unresolved.
- **Evidence / blockers / effort:** fresh E-M0-001 through E-M0-006; 17 selected existing CPU tests passed at recorded SHAs using exact Go 1.27.2 and read-only dependencies. Setup failures/retry retained. Independent source/log and final record reviews found no remaining actionable issue. B0 cleared only for M0-001; no unresolved preflight blocker / original estimate 1–2 days, not an elapsed-time claim.

Acceptance progress:

- [x] Current immutable revisions and supported scenario engine versions rechecked.
- [x] Compatibility/core factories, MoE/DP/EP, P/D, rank routing and transfers traced; no union across versions.
- [x] Exact 0.29 TP4×DP2/EP control distinguished from 0.31 DP1 replay, TP1/DP2/EP2 and static 1P2D gaps.
- [x] Static two-D capacity blocker and guide 0.30 mismatch explicit; lowest-integration path proposed.
- [x] Existing CPU tests executed/scoped; raw success/setup-failure evidence and unchanged-source check retained.
- [x] Independent source/test challenge and final cross-file/log-hash consistency review reconciled; no actionable findings remain.

Completion status is VALIDATED only for the acceptance criteria of this preflight, not configuration/physical fidelity. Remaining gaps are later work: no accepted GPU stack, no 0.31 combined DP2 P/D or static 1P2D execution, no GPU timing/causal validation or group activation. At the M0-001 stop, M0-002 was prerequisite-ready but unapproved; its subsequent approval and bounded result are recorded below.

<a id="m0-002"></a>

### M0-002 — Bound model, hardware and memory feasibility

- **Status / priority / class / GPU:** VALIDATED / P0 / CPU / no GPU access or experiments; actual residency/KV confirmation belongs to M1.
- **Description:** choose candidate genuine MoE checkpoints/quantization and inventory available GPUs, memory/fabric, placement, TP/PP/DP/EP and P/D counts. Estimate fit without calling it a deployed configuration.
- **Dependencies:** M0-001 VALIDATED. User approved M0-002 only on 2026-10-30 in “Execute M0-002 — Model, Hardware and Memory Feasibility”; source research, arithmetic and record updates only. Owner ROOT; model, version/topology and BLIS source audits delegated read-only.
- **Targets:** selected BLIS scenario/catalog and GPU deployment configuration; guide `guides/wide-ep`; kernel memory/KV sizing modules. Exact model/catalog files are selected here, not presumed present.
- **Deliverable:** E-M2-001 through E-M2-007; pinned model/topology/version comparison, [memory worksheet](artifacts/m0-002-20261030/memory-worksheet.json), [calculation provenance](artifacts/m0-002-20261030/calculation-notes.txt), minimum future GPU qualification/failure plan and AD-001/002/003/005 proposals.
- **Acceptance:** group GPU formula correct; D2 allocated in both warm arms; identical D configurations; expected usable KV and fit uncertainty stated; six-GPU pilot conditional, guide baseline/second-D budget kept separate.
- **Required tests / validation:** arithmetic/config review and supported-backend checks; validate estimates against real startup logs under M1-003 before physical claims.
- **Evidence / blockers / effort:** exact 16-shard BF16 metadata arithmetic and config/source checks completed without error; independent numeric/source and final record review reproduced weights 29.87051 GiB/rank and KV 96 KiB/token. Documentation integrity checks passed. No new BLIS/vLLM tests or GPU runs. Hardware availability/topology remains unknown by user confirmation; actual P/D peaks/KV and exact .31 DP2 P/D/1P2D execution are unqualified. Explicit manual KV bytes are refused by compatibility; auto sizing needs later measured-block reconciliation / original 1–2 days estimate, not elapsed time.

Acceptance progress:

- [x] Actual model/checkpoint geometry pinned; replicated versus expert weights and own-rank KV derived from tensor metadata/config.
- [x] GPU formula `TP×PP×DP=2` per group; EP overlaps rather than multiplies; D1/D2 remain independent identical DP2/EP2 groups.
- [x] D2's two devices, weights and cache remain allocated in both warm arms; no allocation-saving claim.
- [x] Planned usable KV, context/batch limits, block rounding and unknown memory residuals stated; stress reserves are not measured bounds or proof of fit.
- [x] Single-host and multi-host mappings evaluated, user-confirmed availability unknown; current BLIS same-node P/D limitation and possible packed-D inventory explicit.
- [x] .29 software control, guide .30, proposed real .31/compat .31 and refused core .32 P/D kept separate; actual CPU coverage, unexecuted exact target and refused explicit KV capacity named.
- [x] Minimum functional residency/EP/routing/remote-KV/accounting checks specified; physical/performance/held-out evidence deferred to approved M1 work.
- [x] Final independent record/worksheet review and cross-file/artifact integrity check reconciled; exact selector, scheduler-cap and topology wording corrected.

**Completion status: VALIDATED for the documented bounded research acceptance only.** Memory fit, GPU execution, selected image/backend and performance fidelity remain unvalidated. At that stop, M0-003 was prerequisite-ready but unapproved; its subsequent separate approval/result is recorded below.

<a id="m0-003"></a>

### M0-003 — Specify endpoint, transfer and group observation contracts

- **Status / priority / class / GPU:** VALIDATED / P0 / CPU / no.
- **Description:** specify group/rank/endpoint IDs, role/revision labels, actual EPP/LB mode, P→D binding, transfer behavior, group readiness and eligibility. Define raw versus published/policy-visible observations.
- **Dependencies:** M0-001, M0-002. Explicit user approval 2026-10-31 in pasted “Execute M0-003 — Endpoint, Transfer and Group-Observation Contracts”; ROOT owns canonical documentation, read-only specialist audits support source research.
- **Targets:** BLIS `sim/cluster/dp_replica.go`, `sim/llmd/gateway.go`, `sim/llmd/server.go`, `sim/cluster/pd_events.go`; selected real EPP/deployment configuration.
- **Deliverable:** E-M3-001 through E-M3-006 in EVIDENCE: identity/endpoint mapping, readiness/admission epochs, real-versus-BLIS KV state machine, exact metric/publication matrix, warm invariants, topology sensitivity and future impact inventory; updated ROADMAP/AD-003/004/005/008. Only future test examples are specified; no new simulator scenario or feature implemented.
- **Acceptance:** P/D singleton `EndpointRanks` limitation covered; all-group barrier dominates endpoints; loaded/Ready/eligible/serving distinct; no old binding/KV migration; metric units and publication delays defined.
- **Required tests / validation:** source trace and contract review; explicit positive/negative examples for partial readiness, duplicate scrape series and in-flight transfer at activation.
- **Evidence / blockers / effort:** E-M3-001 through E-M3-006; five existing CPU tests passed, two pre-compilation launcher failures preserved; post-test B941/V1514 source files unchanged. Independent source challenge completed and findings incorporated; BLIS source-to-written-contract review and ROOT cross-record/artifact checks reconciled. Full written-packet independent external review remains pending, not claimed. Actual image/plugin pins, implemented admission/epoch, reason-metric/running/KV parity, real lease/abort/retry behavior and topology remain unqualified; B0 cleared only for this source research / original 1–2 days estimate, not elapsed time.

Acceptance progress:

- [x] Six rank endpoints mapped to three independent group/incarnation identities; P/D singleton EndpointRanks limitation explicit (E-M3-001/002).
- [x] Allocation/load/init/all-member-ready/discovered/eligible/first-dispatch/complete distinct; local supervisor health credited only within its coverage (E-M3-002).
- [x] Complete membership/epoch barrier dominates new admission; independent of IsRoutable and existing-work execution; distributed adoption not assumed instantaneous (E-M3-002).
- [x] Old binding/KV/backlog preservation and reservation/failure ownership specified; FCFS/retry/lease/abort/content/timing gaps explicit (E-M3-003/005).
- [x] Exact native metric names, missing observations, request/token/step/handle units, dedup and publication/collection lags defined; reason parity explicitly missing (E-M3-004).
- [x] Positive/negative examples cover partial readiness, duplicate series and D1-bound transfer crossing activation; CPU versus GPU tests separated (E-M3-004/005).
- [x] Layouts A/B/C assessed without topology convenience selection; later change surfaces and M0-004 unresolved decisions recorded (E-M3-005/006).
- [x] BLIS source-to-written-contract review, source-challenge findings and ROOT cross-record/artifact checks reconciled; cache/publication and singleton-label caveats explicit.

**Completion status: VALIDATED for bounded source/contract definition and the documented CPU checks only.** All documented task acceptance criteria are met; full independent external packet review is still requested and does not imply architecture acceptance. No claim of implemented group activation, actual GPU/NIXL correctness, memory fit or performance fidelity follows from this research. **Historical status at the M0-003 close-out, before later authorization:** “M0-004 remains TODO/unapproved and has not started.” This sentence is retained as history; **current M0-004 is IN_PROGRESS**, as recorded in its task below and ROADMAP. It is not a current TODO claim.

<a id="m0-004"></a>

### M0-004 — Review and select the bounded fidelity domain

- **Status / priority / class / GPU:** IN_PROGRESS / P0 / CPU / no.
- **Description:** reconcile M0 findings and external review; choose exact backend/GPU versions, model/topology, routing and transfer contract, unsupported features, budget and allowed first implementation increment.
- **Dependencies:** M0-001, M0-002, M0-003. User approval2026-10-31 in “Execute M0-004 — Bounded Fidelity Domain Review” authorizes documentation/source inspection only. ROOT owns records; independent read-only gate review supports reconciliation.
- **Targets:** these four documents; exact source/image/configuration manifest identified by the selection.
- **Deliverable:** proposed [FD-001 domain and bounded M1 brief](ROADMAP.md#fd-001), decision/approval table, required pin inventory and E-M4-001 through E-M4-003. Human review and acceptance remain pending; packet delivery does not grant implementation permission.
- **Acceptance:** representability supported; all material mismatches bounded or excluded; no implicit core-P/D port or floating artifact; external review disposition and explicit human approval references recorded. Rejected options remain preserved.
- **Required tests / validation:** independent feasibility review and manifest completeness check; no GPU run inferred from acceptance.
- **Evidence / blockers / effort:** E-M4-001 through E-M4-003 reconcile prior preflights and fresh bounded F source inspection; independent gate/leakage review completed. M1-007 prerequisite and M1/M5 ownership repaired. Human acceptance, required input pins, physical layout/access and exact recipe remain unresolved; B0 cleared only for this review / original 0.5–1.5 days plus review estimate.

Review acceptance progress:

- [x] Prior source/CPU findings reconciled without claiming exact target/GPU success.
- [x] Conditional domain, included/excluded behavior, single-authority gate and missing manifest pins stated.
- [x] Real qualification prerequisite added before calibration; Q-FUNCTIONAL segregated from fitting/heldouts.
- [x] Raw M1 classifier/physical observations separated from M5 policy interface, with existing-EPP-input exception.
- [x] Bounded M1 brief and architecture approval table prepared; independent source/design challenge reconciled.
- [ ] Human domain/brief approval and complete required input-manifest acceptance recorded.

**Status: IN_PROGRESS — research packet ready for review.** Original human-approval/manifest acceptance is not satisfied by document delivery; do not mark DONE/VALIDATED or G0 passed. At that stop no subsequent task was approved; the later M0-005 drafting approval below does not accept this architecture or authorize M1. **Separate subsequent gate, not an M0-004 completion dependency:** final G0 review follows M0-005 preregistration and explicit named execution scope. M0-004 does not depend on that future gate, avoiding a cycle through M0-005.

<a id="m0-005"></a>

### M0-005 — Preregister estimands, data splits and error budgets

- **Status / priority / class / GPU:** IN_PROGRESS / P0 / CPU / no.
- **Description:** fix warm-capacity causal question, SLO definitions, complete request/window accounting, useful-effect margins, precision/uncertainty budgets, measurement schema and calibration/static/intervention/policy partitions.
- **Dependencies:** M0-004 for final validation; M0-002/M0-003 suffice for drafting. User separately approved bounded M0-005 planning/documentation on 2026-10-31; this does not accept FD-001/ADs or execute M1. ROOT owns protocol/records; read-only statistical/design audits support independent review.
- **Targets:** [PREREGISTRATION.md](PREREGISTRATION.md), four data-only manifest templates, [G0_DECISION_PACKET.md](G0_DECISION_PACKET.md), [RESOURCE_WORKSHEET.md](RESOURCE_WORKSHEET.md), ROADMAP validation/matrix, DECISIONS AD-008 and EVIDENCE. No analysis/collection implementation is selected or executed by this task.
- **Deliverable:** draft `wide-ep-fd001-prereg-v0.3.0` (unaccepted v0.1.0/v0.2.0 preserved), estimands/windows/deadline accounting, quantitative decision-margin proposals, six-part partition protocol including Q-FUNCTIONAL and idle C-CTRL exception, control/treatment execution and freeze/analysis/stop rules; JSON protocol-approval/partition/run/prediction templates remain schema2/v0.2.0 drafts; migration of new search/reachability/stage fields is pending before v0.3.0 freeze. Required human choices and actual manifests remain unfrozen.
- **Acceptance:** budgets justified by decisions rather than arbitrary MAPE; all two-eligible-D performance outcomes held out initially, with separate Q-FUNCTIONAL runs permanently excluded from fitting/static/intervention scoring; before/after comparison rejected; repeat/precision and nonconforming-run/failure versus inconclusive rules defined. G0 explicitly reviews approved domain/brief, complete immutable input pins, preregistration and named execution scope; runtime qualification is not inferred.
- **Required tests / validation:** synthetic accounting/effect examples or reviewed calculations; no treatment observations used to select budgets. Record an independent review supporting AD-008 before collection/tuning.
- **Evidence / blockers / effort:** E-M5-001 through E-M5-009, independent statistical/partition design audits and reviewed synthetic arithmetic; no GPU/engine/implementation work. B0 cleared only for drafting. Actual SLOs, meaningful/harm/physical margins, CI validity and feasible replication, source/corpus/generator/pin closure and formal approvals remain unresolved / original 1–2 days estimate.

Acceptance progress:

- [x] Exact primary/secondary estimands, common intent windows, per-offer deadlines, failures/censoring and distinct parent/stage/attempt/handle accounting specified.
- [x] Quantitative error/precision proposals tied to meaningful engineering differences, with separate physical, effect, classification and inconclusive gates; no accepted values invented.
- [x] Q/C/S/I/PT/PF ownership, lineage/seed rules, prospective C-only rate/reference selection and immutable freeze stages specified; Q/two-D capacity leakage forbidden.
- [x] Matched open-loop protocol, readiness/epoch/binding, randomization, fixed replication and uncertainty rules prepared; positive/negative contrasts and simpler-model fairness included.
- [x] Independent design reviews and synthetic calculations recorded. Historical draft-verification attempts hit a usage limit. The owner now reports independent review completed and supplies revisions (2026-11-01); these are recorded, without inventing final numeric/protocol approval.
- [x] Versioned draft/data-only templates and local document/JSON/arithmetic checks produced without executing M1.
- [x] Final reconciliation separates offered versus submitted work/causes, delivery validity, logical SLO deadlines versus follow-up, definitive failures/unfinished versus censored unknowns and non-significance versus ineffective scaling; v0.2.0 supersession explicit (E-M5-004).
- [x] Six-GPU whole-study worksheet includes calibration/search/reference/static/paired/Q/overhead scenarios, C-only precision rule, conditional minima and proposed hard phase/total caps; actual sample adequacy not claimed (E-M5-005).
- [x] Consolidated G0 packet names owner decisions, immutable input versus derived-output freezes, CPU/GPU entry criteria and first bounded M1-001 lane. No automatic approval or task execution (E-M5-006).
- [x] Independent-review requested revisions documented: realized-submission/backlog/terminal search rule; search-wide uncertainty and unresolved labels; C-only positive-contrast reachability; exclusive M1 ownership; separate unaccepted CPU lane and staged billable-budget decisions (E-M5-007..009). This is documentation completion, not acceptance of the proposed numbers/rules.
- [ ] Owner approves search windows/events/tolerances/error spending, contrast catalogue/sensitivity/separation/fallback and independently bounded Q/C/S/I spending. No tests or experiments run for this revision.
- [ ] Actual SLOs/usefulness/harm/physical margins, statistical method/validity, feasible fixed GPU budget and reference/selection parameters formally approved.
- [ ] Corpus/lineage/PRNG/config/pin manifests and current-version forms frozen at applicable stages; owner disposition of reported review corrections and outstanding statistical/design choices recorded.
- [ ] M0-004 formal domain/manifest acceptance and final G0 review/explicit scope recorded.

**Status: IN_PROGRESS — v0.3.0 independent-review amendments/CP-001 proposal ready for review, not frozen or VALIDATED.** Missing essential decisions/pins keep those criteria pending. Preliminary positive architectural review is not formal approval. No G0 pass, GPU qualification, model fitting or M1 execution follows from delivery.

**Subsequent separate disposition (2026-11-02):** CP-001 was later explicitly approved and M1-001 externally accepted in its bounded CPU scope, as recorded below. That exception/result does not complete M0-005 or accept its protocol/G0; the preceding proposal wording records the M0-005 review stage.

## M1 — Static inference fidelity and GPU calibration

<a id="m1-001"></a>

### M1-001 — Build the exact fixed-topology simulator fixture

- **Status / priority / class / GPU:** VALIDATED / P0 / CPU + SIM / no; bounded CPU logical fixture only.
- **Description:** prepare the selected compatibility .31 Qwen TP1/PP1/DP2/EP2 P+D1 fixture, canonical rank/group identity, source-labelled resource ledger and explicit KV-capacity input. Retain .29 regression; no classifier, normal-transfer mechanics repair or D2 activation implementation belongs to this task.
- **Dependencies / approval:** owner explicitly approved the revision8 CP-001 exception for this bounded CPU construction despite full G0 remaining pending; subsequently supplied the writable checkout authorization and external-review acceptance. This does not satisfy outstanding M0-004/M0-005/AD/G0 requirements or authorize M1-002/M1-007/M2a. No permission is inferred beyond the named exception.
- **Targets:** exclusively the six files in [ROADMAP exact CPU lane](ROADMAP.md#cpu-construction-files), owning repository `inference-sim/inference-sim` at B `5281fc964fb6053af40ffea24ddb3307374f1943`; no edits in this llm-d docs checkout's implementation or audited temporary sources. Four named new fixture/input/adapter/test files and only configuration wiring in existing `cmd/engine_build.go`/`cmd/engine_driver_build.go`; dependency locks/.29 control/compat/kernel/sim-cluster source read-only.
- **Deliverable:** source-pinned fixture and versioned per-rank/group resource/KV input with synthetic versus measured provenance, reproducible configuration and logical evidence. Six reserved GPU identities, four active P/D1 rank endpoints and inert D2 ledger boundary; no claim of actual D2 residency/background fidelity.
- **Acceptance:** exact .31 path and Qwen/parallelism/length/cache settings; correct rank/resource accounting without DP multiplication; usable-KV input reaches existing per-rank pool constructor, equal per-rank values within each DP2 group required initially; malformed/heterogeneous/unprovenanceable inputs refuse. Deterministic construction/replay with identical input hashes and .29 control preserved. **Raw classifier and P pin→notify→release/D-reservation changes and parity tests are M1-002 acceptance, not M1-001.** Static physical acceptance still requires them, real M1-007 and measured evidence; CPU fixture completion cannot substitute. Simulator D2 activation remains M2a.
- **Executed validation / independent review:** prior final `./cmd` selection reported11 passing top-level functions, including actual .31 Qwen constructors/CLI run/replay,34 negative input cases,4 drift cases, architecture guards and unchanged selected .29 control. See E-M1-001 and [exact function/command/environment record](artifacts/cp001-close-cp002-assessment-20261102/CP001_CLOSURE.md). Owner now reports independent external source review accepts the result as VALIDATED within bounded CPU-only scope. No new test ran during closure; original raw terminal stream/full wrapper is not a retained canonical artifact, so these remain reported prior outcomes plus explicit review acceptance.
- **Result / source:** `/Users/ayberk/inference-sim`, branch `cp-001-m1-001`, base/HEAD `5281fc964fb6053af40ffea24ddb3307374f1943`; five changed source-file SHA256 values in E-M1-001/closure, sixth allowlisted file unchanged. Changes remain uncommitted. Logical20-request aggregate conservation/stdout replay and KV receipts do not establish unique-request/block lifecycle proof, cross-binary input closure, real transfer correctness or GPU fidelity. Recognized-basename fallback risk, equal-per-group capacities and incomplete trace input closure remain explicit. D2 is inert, not loaded/ready.
- **Evidence / effort:** E-M1-001, E-M1-002 and historical E-M5-007..009. Original ceiling40 engineer-hours including tests/review; no audited timesheet retained, no invented actual-hours claim. Source held unchanged in this closure. M1-001 acceptance is complete only within the owner's accepted scope; full M1 and G0 remain unaccepted. Next: review the proposed CP-002 scope, not automatic implementation.

<a id="m1-002"></a>

### M1-002 — Implement raw classification, normal KV ownership and correlated traces

- **Status / priority / class / GPU:** IN_PROGRESS / P0 / CPU / no for preparation and fixture tests; profiling validity checked with M1-003. Only separately approved CP facets have executed; no blanket remaining implementation approval.
- **Description:** after an approved source-gap-driven scope, own only necessary implementation/repair and capture of raw M1 classifier plus **normal P pin→notify→release and D reserve→load→run ownership/pressure mechanics**: selected .31 scheduler reason populations/transitions, total/capacity/deferred reconciliation, persistent running versus scheduled batch, KV free/usable/reserved blocks, P pin/lease/notify and D transfer phases. Separate raw event/publication/fetch times from policy-visible observations. Missing compat classification/mechanics require the approved bounded semantic extension or domain review; fabricated gauge equivalents are forbidden.
- **Dependencies:** M0-003 contracts, human-approved M0-004 brief, M0-005 preregistration and G0/explicit implementation scope. CP-001 does not authorize M1-002; it needs its own approved edit/effort lane. Simulator adapter checks depend on M1-001; real-collection preparation is independent of unrelated simulator coding and feeds real admission qualification. This is a facet dependency, not a cycle through qualification.
- **Targets:** selected vLLM scheduler/KV and NIXL hooks; EPP decision tracing; BLIS `sim/recorder.go`, engine recorder/metrics seams, `sim/trace`, `cmd/observe.go`; benchmark rank/group collector adapters. Existing B `sim/cluster/pd_kv_hold.go`/`pd_events.go`/`pd_nixl_rules.go` and V compat scheduler/metrics seams are source-inspected candidate boundaries; exact writable paths/changes still require a separate brief before edits. Existing hold/release support is not a proof that the selected real .31 ordinary notify trigger matches.
- **Deliverable:** faithful raw classifier/collector/trace schema and reviewed normal P/D KV ownership/pressure changes where source parity requires them; rank/group discovery, manifest and raw-event capture, CPU semantic evidence and short profiling recipe. Reuse verified existing mechanics; do not implement duplicate holds/reservations.
- **Acceptance:** normal P pin/notify/release and D reservation/load/run ownership/conservation verified on CPU; source-pressure and release-trigger parity explicit. Measured per-rank usable-KV/source provenance captured and reconciled with M1-001 input, unequal capacities trigger reviewed extension rather than silent reduction. Same-snapshot rank-local total=capacity+deferred with actual classifier sets/status semantics, including non-transfer deferrals; running/batch and KV populations reconciled. Capture all ranks/ports, dedup, source/publication/fetch clocks and request/attempt/outcome IDs; no family-summed-only trajectory or invalid cross-host arithmetic. Any metric/producer/cache behavior already influencing selected EPP routing is pinned/observed now; parity cannot be deferred to M5. Qualification measures overhead before calibration.
- **Required tests / validation:** future classifier-population, pin/release-trigger/idempotence, reservation/wait/load/conservation and measured-input integration tests; synthetic event/schema/unit/order tests, missing/duplicate rank detection, clock-domain checks, full request reconciliation and publication-delay examples. CPU review does not establish profiling overhead on GPUs.
- **Historical source-gap assessment (revision9, 2026-11-02):** [mechanism matrix / original CP-002 proposal](M1-002_SOURCE_GAPS.md), E-M1-002/003. This preserves the then-unapproved proposal and source-only test evidence; it is not the current CP-002 status. Normal P holds and D reservations existed; selected compat metrics omitted admitted pulls/reason populations. Those observations motivated qualification rather than duplicate mechanisms.
- **Current accepted facets (2026-11-02):** owner previously accepted CP-002 PASS within its narrow28-function CPU ownership test scope; known private-ledger/partial-rank/physical-phase limits remain. Owner now accepts complete external CP-002-R review as PASS, so **CP-002-R VALIDATED for bounded CPU host accounting only**. E-M1-004 records four exact source hashes, executable pre-fix failure, cumulative terminal reconciliation at inline P release,51 distinct selected passing functions (8 new +43 existing), and warning disposition25→24 in the matched old selection. The24 residual warnings were reconstructed as valid finite-horizon pipeline work; not suppressed and not a universal benign-warning claim. No new tests in this closure.
- **Historical CP-003 proposal (revision10):** [original/currently historical approval packet](CP003_APPROVAL_PACKET.md), E-M1-005, described the then-unapproved six-file/24h lane. Its old approval/checkout status is preserved as history, not current workflow.
- **CP-003 closure (2026-11-02):** **VALIDATED within bounded native CPU observation-API scope only**, by current owner acceptance of independent external review. E-M1-006 / [closure](artifacts/cp003-close-kv-drain-20261102/CP003_CLOSURE.md) preserve exact base/branch/six hashes, prior41 PASS functions (20 new +21 existing), four intended mutation failures and raw evidence. Durable `/Users/ayberk/blis-vllm` matches accepted source; no implementation or assertions were changed during closure. No host-integrated/GPU/physical parity or full M1-002 acceptance follows.
- **Historical proposed facet (revision11) — native landed-KV drain repair:** E-M1-007 / [standalone investigation and approval packet](NATIVE_KV_DRAIN_REPAIR_PACKET.md), **PROPOSED_NOT_APPROVED / NOT_IMPLEMENTED**. Confirmed core drain omits request KV release; additional unchanged-source CPU reproduction proves orphan refs, accumulation and blocked admission. Proposed incremental three-file/12h lane in the verified permitted temporary V checkout; explicit approval required. It is allocation ownership work, separate from classification. Adapter/offload teardown and real asynchronous free fences remain excluded. Current investigation ran one existing targeted control and four new overlay characterization functions PASS plus one expected desired-invariant FAIL; these do not count as a repair validation or a rerun of all41 CP-003 functions.
- **Native landed-KV drain repair closure (2026-11-03): VALIDATED within bounded native CPU scope.** Independent external review reconstructed the three-file patch and matched its three final hashes. Original pre-fix and release-disabled failures, six new passing functions, 41 passing selected CP-003 functions and all 13 passing compatibility packages are recorded in E-M1-008. The full suite failed in the same five missing-fixture kernel-test packages as the pre-repair baseline, with identical 185 failed and 108 skipped top-level names. [Accepted archive](artifacts/native-kv-drain-closure-20261103/native-kv-drain-repair-20261103-review.zip)
- **Historical preservation status (revision12):** repaired V was held in the temporary checkout pending durable write access. The accepted eight-file native state is now synchronized at `/Users/ayberk/dev/blis-vllm` and verified in E-M1-009.
- **Changed-library host linkage closure (2026-11-04): PASS within bounded host-integrated CPU scope.** Owner-reported external disposition is provisional pending independent bundle examination. Offline linkage, the exact .31 fixture, runtime landed/unadmitted checkpoint, phase visibility and deterministic non-interference passed. The 17 existing tests per library leg, two new replacement-only tests and byte-identical retained CLI artifacts are preserved in [the complete review ZIP](artifacts/host-gate-closure-20261104-review.zip). Both source receipts, the incremental patch and retained logs were verified without a fresh test run.
- **Later review disposition:** the owner reports independent PASS for the E-M1-009 host linkage bundle and accepts the [raw receipt audit](M1-002_RAW_RECEIPT_AUDIT.md) as PARTIAL. The preceding provisional wording records the original closure.
- **Terminal receipt export (2026-11-04): bounded CPU PASS pending independent bundle review.** E-M1-010 records one executed offline replacement test, exact one-file delta, two normal parent callbacks and four bound terminal children. Parent completion equals the gateway's effective modeled client completion timestamp. The earlier callback dispatch tick is a separate cluster-clock observation. Two receipt-enabled replays match, and observer-off/on comparisons preserve serving and accounting. [Archive](artifacts/m1-002-terminal-receipt-20261104/m1-002-terminal-receipt-20261104-review.zip) · [Raw JSON](artifacts/m1-002-terminal-receipt-20261104/terminal-receipts.json)
- **Remaining acceptance:** [current gap matrix](M1-002_REMAINING_GAPS.md) tracks real scheduler/KV phase parity, cross-clock and all-rank collection, production publication/fetch, EPP, measured capacity, G0 and qualification. M1-002 remains IN_PROGRESS and full G0 remains NOT_ACCEPTED. Host reroute and real graceful drain remain outside the fixed no-reroute gate.
- **Evidence / blockers / effort:** E-SRC-006, E-SRC-007, E-SRC-008, E-SRC-015, E-SRC-016; B0, selected instrumentation availability / proposed10–20engineer-days for raw classifier/schema and normal KV paths combined; independently scope/re-estimate before authorization. Real functional verification is M1-007, timing/overhead/physical evidence M1-003; CP fixture tests alone do not satisfy either.

**2026-11-08 supplement through 2026-11-07.** The Hosted six-engine fixture now exercises the configured shared authority/picker and C/T path. Both arms completed 8/8, D2 dispatch was 0 versus 4, and precommit D1 bindings stayed fixed. Synthetic readiness and modeled timing delimit that result. The broad regression was PARTIAL with 577 PASS / 1 FAIL / 2 SKIP, the baseline conservation assertion and unresolved host in-flight warnings. The pinned native vLLM .31 Linux ARM64 CPU suite passed 20/20. Its separate native ZeroMQ probe supports rank-local Core incarnation and utility responsiveness under a model-free fixture. Production observation, all-rank real receipt joins, cross-clock publication and physical scheduler/KV/transport behavior remain open. See [E-M1-012](EVIDENCE.md#e-m1-012), [E-M1-015](EVIDENCE.md#e-m1-015) and the [gap assessment](M1-002_REMAINING_GAPS.md).

<a id="m1-003"></a>

### M1-003 — Collect one-eligible-D calibration and static-holdout data

- **Status / priority / class / GPU:** TODO / P0 / SMALL_GPU / yes.
- **Description:** execute the six calibration cells, narrow compute/transfer probes and separate static holdouts in ROADMAP. Keep D2 allocation/residency consistent with the later warm arms. Verify real usable KV, routing and workload sends.
- **Dependencies:** accepted M0-004/M0-005/G0 scope; collection preparation of M1-002; **M1-007 VALIDATED for the exact frozen derived manifest**, plus approved GPU collection. Real collection need not wait for unrelated simulator coding, but cannot precede real D2 gate qualification. Earlier development runs are not calibration/holdout evidence.
- **Targets:** selected GPU deployment/benchmark/instrumentation scripts and externally stored experiment artifacts; this tracker/evidence register.
- **Deliverable:** immutable run manifests, raw request/rank/transfer/profiling data, startup logs, clock/overhead checks, checksums and calibration-versus-holdout membership.
- **Acceptance:** genuine MoE/EP P/D and all-six-rank residency/routing exclusions reconfirmed; raw classifier/KV/transfer/clock observations complete; no Q-FUNCTIONAL or treatment data in fitting; client sends match demand; failures/unfinished/nonconforming runs retained under preregistered handling; repeat precision assessed. Gate/pins remain unchanged from M1-007; relevant changes require requalification. Profiles distinguish compute/P/transfer/KV bottlenecks.
- **Required tests / validation:** executed collection smoke test then measured runs; validate schema, request/rank accounting, timestamps and profiler overhead. Run-order/repeat protocol recorded.
- **Evidence / blockers / effort:** E-SRC-012, E-SRC-016 and M0-005 protocol; B0, approved GPU access/deployment/collection scopes and sufficient hardware / 3–5 engineering days plus run/access time.

<a id="m1-004"></a>

### M1-004 — Calibrate static BLIS mechanisms on training data only

- **Status / priority / class / GPU:** TODO / P0 / SIM / no direct access; consumes M1-003 GPU artifacts.
- **Description:** fit identifiable service/host/transfer/skew terms and actual KV capacity for the selected domain. Preserve internal state response; do not substitute a treatment-specific throughput multiplier or replay completion telemetry.
- **Dependencies:** M1-001, M1-003 calibration partition only.
- **Targets:** selected `blis-latency-kernel` `step.go`, `deepep.go`, `kernel.go` and coefficient inputs; `blis-vllm` adapter/engine sizing if warranted; calibration artifacts with provenance.
- **Deliverable:** frozen parameter set, fitting code/recipe, identifiability/discrepancy report and fit-only diagnostics.
- **Acceptance:** observed batch/context/memory dependence and normal source/destination KV ownership represented; same raw classifier semantics verified; assumptions/parameter compensation exposed; no Q-FUNCTIONAL/holdout leakage; placement/transfer contention modeled or quantitatively bounded. Missing capacity/deferred semantics cannot be promised as later M5 work.
- **Required tests / validation:** executed physical-relation/unit tests and training fit diagnostics; independent review of identifiability. G1 outcome evidence belongs to M1-006, not training accuracy.
- **Evidence / blockers / effort:** E-SRC-009, E-SRC-010, E-SRC-011, E-REP-001; B0, data quality or non-identifiable terms / 4–7 days per bounded iteration.

<a id="m1-005"></a>

### M1-005 — Build the simpler calibrated counterfactual baseline

- **Status / priority / class / GPU:** TODO / P0 / CPU + SIM / no direct access; consumes the same calibration data.
- **Description:** implement the smallest state-dependent P/D queue/service model with KV admission and a shared transfer constraint needed by the chosen domain. Its completions must evolve under changed capacity, not reuse real treatment timings.
- **Dependencies:** M0-005, M1-003 calibration data. Interface/specification preparation is independent of M1-004.
- **Targets:** isolated research analysis module/package selected under M0; no unreviewed shared simulator framework expansion.
- **Deliverable:** reproducible baseline with identical arrivals, resource accounting, output metrics and information budget; frozen parameters for holdouts.
- **Acceptance:** no extra treatment/oracle information; same selected initial state and workload; bounds/assumptions explicit; baseline can predict an unseen eligibility change.
- **Required tests / validation:** executed queue/resource/request conservation and limiting-case tests; training fit and independent review; held-out results evaluated alongside BLIS later.
- **Evidence / blockers / effort:** AD-007, AD-008, ROADMAP alternatives/validation; B0, baseline scope/data / 2–4 days initially.

<a id="m1-006"></a>

### M1-006 — Validate static predictions and review G1

- **Status / priority / class / GPU:** TODO / P0 / SIM / no direct access if static-holdout data are sufficient; new collection requires separate GPU scope.
- **Description:** score frozen BLIS and baseline predictions on untouched one-eligible-D workloads; diagnose queue/rank/KV/latency/transfer errors rather than throughput alone.
- **Dependencies:** M1-003 static holdout, M1-004, M1-005, M0-005 frozen budgets.
- **Targets:** analysis harness, run manifests, EVIDENCE discrepancy entries and ROADMAP Current State.
- **Deliverable:** per-case absolute/trajectory/distribution errors, uncertainty and complete accounting; reviewed G1 pass/revise/stop decision.
- **Acceptance:** predefined static budgets met without material bottleneck ambiguity, including verified M1 raw capacity/deferred/running/KV/transfer semantics and normal ownership; M5 is not a deferred repair. Exclusions cannot be chosen after viewing failures without reducing the claim. Failed holdouts remain recorded; refitting requires new model/data partition, never Q-FUNCTIONAL reuse.
- **Required tests / validation:** executed analysis on synthetic known cases and actual holdouts, independent report review, artifact reproduction/checksums. GPU physical evidence required for G1 even though analysis runs on CPU.
- **Evidence / blockers / effort:** E-SRC-008, E-SRC-011, E-REP-001; B0, incomplete/failed holdout or insufficient precision / 2–4 days.

<a id="m1-007"></a>

### M1-007 — Qualify real group admission before calibration

- **Status / priority / class / GPU:** IN_PROGRESS / P0 / bounded CPU preparation recorded, SMALL_GPU functional qualification unexecuted / GPU only with separate approval. This 2026-11-08 update supersedes the earlier TODO for CPU preparation and leaves physical acceptance open.
- **Description:** prepare the bounded real single-EPP authority/group gate, manual epoch commit/acknowledgment and fixed routing recipe, then qualify P+D1+D2 residency, complete D2 exclusion/admission and preserved D1 request/KV bindings on the real stack. This implements an existing functional requirement before calibration; it does not implement BLIS M2a activation or score capacity benefits.
- **Dependencies:** human-approved M0-004 domain/brief, M0-005 preregistration/Q partition and accepted G0 input/design manifest; **real-collection preparation facet of M1-002** and explicit CPU preparation permission. CPU preparation produces the derived gate/build/config artifacts: freeze/review them before claiming CPU qualification and before separately authorized GPU qualification. Preparation does not require a later runtime/activation task to pass. ID appended without renumbering historical tasks; its qualification pass is required before calibration.
- **Targets:** selected F-derived EPP request-screen/admission/control boundary and shared fixed picker, real launch/sidecar/collector configuration, qualification harness and run manifest; exact source paths/config/interface pinned before changes. Existing Director composition/caches/profile ordering are part of the contract.
- **Deliverable:** reviewed real gate/config, immutable derived pins and Q-FUNCTIONAL traces/report; authority incarnation/epoch/membership acknowledgment, per-rank traffic and KV ownership/accounting proof; pass/fail with required requalification triggers. No throughput or causal-effect score.
- **Acceptance:** all six ranks initialized/resident with correct DP2/EP2 worlds; both D2 ranks have zero inference deltas after warmup baseline while excluded; incomplete/unready/stale member prevents group admission; stale cache/sidecar cannot bypass captured epoch; successful post-admission service on each D2 rank while D1 remains usable; old D1 binding/reservations/transfer retained across commit; raw observations/headroom/clock/overhead and terminal accounting valid. Only a complete authoritative commit is acknowledged; API receipt is insufficient. Restrict/test screener composition and role-order-independent picker state.
- **Required tests / validation:** review retained CPU coverage against the composed-membership/epoch/cache/profile-order/retry/binding checklist and scope any residual CPU checks separately. Physical acceptance requires bounded real functional probes including remote-KV proof, exclusion/admission and an in-flight D1 handoff crossing activation. Preregister pinned Q role-cursor-offset variants through EPP to cover every required P-rank→D-rank pair; every rank serving is insufficient proof of cross-rank transfer. Restore the fixed measurement recipe after Q. Whole Q-FUNCTIONAL runs are excluded from fitting/static/G3 scoring and performance-budget tuning; config repairs require new manifests/requalification, never relabel observed data as fresh holdout.
- **Evidence / blockers / effort:** the 2026-11-04 record identified the Real gate as unimplemented. [E-M1-011](EVIDENCE.md#e-m1-011), [E-M1-013](EVIDENCE.md#e-m1-013), [E-M1-014](EVIDENCE.md#e-m1-014) and [E-M1-015](EVIDENCE.md#e-m1-015) now establish offline render, bounded Real control/bootstrap and a native CPU producer. Remaining blockers are G0, hardware/image/transport pins, deployed discovery and rank-local live readiness, collector/clock evidence and separate GPU permission. Estimate preparation and qualification from the actual allocation and billing unit before authorization.

**2026-11-08 supplement through 2026-11-07.** Configured Real loopback control used the same authority as routing. The earlier transport test reached E1 only with an injected CPU witness. The later configured bootstrap used fake Kubernetes discovery with real loopback HTTP/gRPC and qualified six expected identities. E0 excluded D2, NO_CHANGE returned HTTP 200 at E0, and the production path returned HTTP 503 / LIVE_READINESS_UNAVAILABLE for ENABLE_D2. RenderPlans and six-rank overlay assertions passed offline. The overlay remains non-deployable until immutable images, cluster prerequisites, collector readiness and the approved run recipe are closed. Real E1 and physical Q remain open. A separately authorized P+D1 four-GPU smoke can exercise the four P→D1 paths, and the full Q still requires three resident DP2/EP2 groups, all eight P→D rank pairs, complete admission and old D1 binding/KV preservation. Neither smoke preparation nor CPU evidence opens C.

**2026-11-10 supplement.** The isolated Kaggle two-T4 NIXL READ passed and is closed within diagnostic scope. The preferred next physical smoke is four GPUs with two on-node DP2/EP2 groups, real sidecar routing and all four serial P→D1 pairs. The existing two-GPU Actions smoke is a fallback. Named hardware and spending scope, reviewed immutable images and effective manifest, four-pair receipts, the applicable G0 decisions and explicit maintainer execution authorization remain prerequisites. This does not complete M1-007 or open calibration. [E-M1-016](EVIDENCE.md#e-m1-016)

## M2a — Warm decode-group activation

**2026-11-08 evidence cross-reference.** The bounded Hosted CPU pair in [E-M1-012](EVIDENCE.md#e-m1-012) supplies concrete resident topology, atomic eligibility, old-binding and deterministic replay evidence. This reconciliation leaves formal M2a/G2a acceptance and broader task coverage open.

<a id="m2a-001"></a>

### M2a-001 — Introduce complete-group identity and readiness/eligibility

- **Status / priority / class / GPU:** TODO / P0 / CPU / no.
- **Description:** implement a backend-aware group registry for statically initialized P/D1/D2, with immutable role/model/parallelism, member ranks/endpoints, group-ready barrier and separate eligibility. No dynamic construction.
- **Dependencies:** M0-003, M0-004, M0-005, M1-001. Does not depend on GPU collection completing.
- **Targets:** BLIS `sim/cluster/deployment.go`, `dp_replica.go`, `cluster.go`, group state/configuration; selected engine adapter.
- **Deliverable:** reviewed group API and fixed-topology fixture; explicit mode-dependent endpoint mapping.
- **Acceptance:** P/D external-rank group identity correct; no extra EP degree, unrelated model identity, partial-ready capacity, or double DP/GPU count; D2 allocated but ineligible.
- **Required tests / validation:** executed registry/mapping/partial-readiness/configuration tests, resource ledger conservation and existing static regression; independent code review.
- **Evidence / blockers / effort:** E-SRC-002, E-SRC-003, E-SRC-005, E-SRC-006, E-SRC-010; B0, backend representation selected / 2–3 days.

<a id="m2a-002"></a>

### M2a-002 — Add the deterministic atomic eligibility event

- **Status / priority / class / GPU:** TODO / P0 / CPU + SIM / no.
- **Description:** schedule group activation at τ; apply it to every member endpoint as one logical transition; wake the relevant execution/routing loop without retroactive service or queue migration.
- **Dependencies:** M2a-001.
- **Targets:** `sim/cluster` group/event handling, routing candidate selection and `sim/engine_driver_group.go` as needed.
- **Deliverable:** scripted activation scenario and transition trace.
- **Acceptance:** all ranks ready before admission; only new eligible choices change; old request/transfer/KV ownership unchanged; activation does not create GPU resources or multiply throughput; deterministic timestamp ordering.
- **Required tests / validation:** executed before/at/after-τ admissions, idle-group wake, same-time events, in-flight transfer, repeated/no-op activation and conservation tests.
- **Evidence / blockers / effort:** E-SRC-003, E-SRC-004, E-SRC-005; B0, group contract / 2–3 days.

<a id="m2a-003"></a>

### M2a-003 — Apply group gating to embedded EPP and observations

- **Status / priority / class / GPU:** TODO / P0 / CPU + SIM / no.
- **Description:** gate each real rank endpoint through the complete-group barrier; retain role/revision and KV identity; trace actual endpoint adoption and dispatch. Preserve realistic metric freshness.
- **Dependencies:** M2a-001, M2a-002, selected pinned EPP contract from M0-003.
- **Targets:** `sim/llmd/gateway.go`, `server.go`, `runtime.go`, endpoint/KV event integration and routing tests.
- **Deliverable:** embedded-EPP P/D activation integration scenario with endpoint/rank/group observations.
- **Acceptance:** no partial member exposure; external-rank count matches selected GPU mode; no stale cache/incorrect labels; Ready/eligible/serving separately observable; no assumption that virtual HTTP is an external listener.
- **Required tests / validation:** executed routing before/after activation, staggered rank readiness, adoption delay, binding/KV identity and metric-publication tests; existing EPP integration regressions.
- **Evidence / blockers / effort:** E-SRC-005, E-SRC-006, E-SRC-007, E-SRC-012; B0, fork/config compatibility / 2–4 days.

<a id="m2a-004"></a>

### M2a-004 — Review CPU activation evidence and freeze the PoC

- **Status / priority / class / GPU:** TODO / P0 / SIM / no.
- **Description:** execute the complete static-group activation regression and audit its correctness claim; freeze runnable PoC inputs/outputs and unvalidated physical assumptions.
- **Dependencies:** M2a-001, M2a-002, M2a-003. CPU gate G2a can be assessed independently; M3 additionally requires G1.
- **Targets:** CLI/integration scenarios, selected regressions, EVIDENCE and gate record.
- **Deliverable:** G2a review packet with exact commands/results, source state/digests and retained raw events.
- **Acceptance:** deterministic replay, no lost/duplicated request or GPU/KV reservation, old bindings preserved, whole-group endpoint eligibility; no physical accuracy claim from CPU success.
- **Required tests / validation:** executed selected P/D/DP/kernel/replay/EPP regressions plus atomic activation/conservation cases; independent read-only review. No GPU required for this logical validation.
- **Evidence / blockers / effort:** M2a execution records plus E-SRC-002, E-SRC-005, E-SRC-006; B0, any unclosed correctness finding / 1–2 days.

## M3 — Early causal-fidelity validation

<a id="m3-001"></a>

### M3-001 — Freeze blind intervention predictions

- **Status / priority / class / GPU:** TODO / P0 / SIM / no direct access.
- **Description:** generate BLIS and simpler-model predictions for reserved workloads/times before treatment outcomes are inspected. Specify complete initial-state preparation and intended contrast.
- **Dependencies:** M1-006 (G1), M2a-004 (G2a), M0-005.
- **Targets:** approved experiment/analysis harness and immutable prediction manifests.
- **Deliverable:** checksummed source/parameter/workload/split manifest and predicted queues, KV, transfers, routing, TTFT/TPOT, goodput and marginal gains; use existing commit or uncommitted patch digest without automatic commit.
- **Acceptance:** no treatment-informed fit; all predictions timestamped/frozen; identical information budget and resource allocation; positive/negative-case criteria declared before outcomes.
- **Required tests / validation:** executed deterministic replay, manifest integrity, accounting and analysis smoke tests; independent blind-protocol review.
- **Evidence / blockers / effort:** AD-007, AD-008, G1/G2a evidence; B0, precision/protocol readiness / 1–2 days.

<a id="m3-002"></a>

### M3-002 — Execute matched warm-capacity GPU interventions

- **Status / priority / class / GPU:** TODO / P0 / SMALL_GPU / yes.
- **Description:** paired repeated control/treatment runs: P/D1/D2 loaded in both; only treatment enables D2 at τ. Begin with a verified decode-bound positive case and P/transfer-bound negative case under unseen conditions; add reserved burst/KV-heavy cases to support the full G3 envelope.
- **Dependencies:** M3-001, M1-002 collection, approved GPU execution scope.
- **Targets:** GPU benchmark/EPP eligibility gate/deployment, raw telemetry and group lifecycle capture. DSRS allocation stays constant; do not delete D2 to exclude it.
- **Deliverable:** immutable paired run artifacts, actual workload sends, initial-state/placement checks, verified bottleneck evidence and uncertainty estimates.
- **Acceptance:** randomized run order/repeats; no changing baseline/treatment bindings, resource allocation or cache preparation; retain failures/unfinished requests; confirm whether the positive/negative contrasts actually occurred. An invalid contrast is inconclusive.
- **Required tests / validation:** executed gate/collection smoke test and paired experiments; clock/accounting/rank coverage/overhead checks; run-level precision rule followed.
- **Evidence / blockers / effort:** M3-001 frozen record and ROADMAP protocol; B0, GPU availability, gate implementation/config approval and valid contrasts / 2–5 engineering days plus runs.

<a id="m3-003"></a>

### M3-003 — Score causal effects, discrepancies and baseline value

- **Status / priority / class / GPU:** TODO / P0 / SIM / no direct access; consumes GPU holdouts.
- **Description:** compare absolute outputs and treatment-minus-control trajectories with frozen predictions; assess uncertainty, bottleneck classification, precision and simpler-model performance per case.
- **Dependencies:** M3-001, M3-002.
- **Targets:** held-out analysis harness and EVIDENCE entries for successful/failed/inconclusive claims.
- **Deliverable:** reproducible per-case effect/error report including all request outcomes, rank/group trajectories and model discrepancy; no survivor-only throughput comparison.
- **Acceptance:** correct helpful/ineffective direction and justified budgets; unresolved uncertainty explicit; no tuning before scoring; refits/version changes use new holdout for a later validation claim.
- **Required tests / validation:** executed synthetic known-effect/failure/zero-queue/tail-accounting tests, actual analysis, independent reproduction/review of report. Record equal performance if BLIS adds no measured value.
- **Evidence / blockers / effort:** E-SRC-008, E-SRC-011, E-REP-001 and new GPU/prediction entries; B0, insufficient precision or failed mechanism / 2–4 days.

<a id="m3-004"></a>

### M3-004 — Decide G3 and authorize only a justified follow-on

- **Status / priority / class / GPU:** TODO / P0 / CPU / no new access.
- **Description:** review whether to continue BLIS, revise the inference model, prefer the simpler model, collect discriminating data or stop. Assess value relative to complexity, not preferred outcome.
- **Dependencies:** M3-003.
- **Targets:** DECISIONS AD-007, AD-009, ROADMAP Current State/domain, TASKS follow-on eligibility, EVIDENCE review record.
- **Deliverable:** external-review disposition and explicit human gate decision with bounded claim and next scope.
- **Acceptance:** no broader simulator development after a failed/inconclusive G3; no savings/cold/production claim from warm activation; BLIS continuation needs sufficient demonstrated value over baseline. Later task approval recorded separately.
- **Required tests / validation:** independent evidence/uncertainty review; validate decision against preregistered criteria, including negative control and holdout integrity.
- **Evidence / blockers / effort:** all G3 records; B0, human review/decision / 0.5–1.5 days plus review.

## M4 — Dynamic complete-group lifecycle (conditional)

<a id="m4-001"></a>

### M4-001 — Implement group-aware decisions and transactional construction

- **Status / priority / class / GPU:** TODO / P1 / CPU + SIM / no.
- **Description:** add typed group deltas, role-specific configuration and explicit group/rank factory inputs; construct/install all membership atomically with rollback. Preserve compatibility/core representation differences.
- **Dependencies:** M3-004 with BLIS continuation and explicit M4 scope approval; M2a group contract.
- **Targets:** `sim/cluster/deployment.go`, `autoscaler.go`, `direct_actuator.go`, `cluster.go`, `dp_replica.go`; `cmd/engine_build.go`/selected factory.
- **Deliverable:** dynamic full-group scale-out with reservation/engine/membership transaction.
- **Acceptance:** no +1-rank decision, incorrect role or EP resizing; no partial supply/resource leak on construction failure. Remove DP guard only for implemented/tested supported paths.
- **Required tests / validation:** executed per-rank failure injection/rollback, identity/config, pending-group, resource/request conservation and static regressions; independent review.
- **Evidence / blockers / effort:** E-SRC-003, E-SRC-004, E-SRC-005, E-SRC-010; B0, G3 and scope / 4–7 days.

<a id="m4-002"></a>

### M4-002 — Model placement, cold initialization and adoption

- **Status / priority / class / GPU:** TODO / P1 / CPU + SIM / no direct access; calibrated distributions require M4-004 measurements.
- **Description:** couple actual placement to timing; model pending/allocated/initializing/Ready/eligible/serving, correlated rank startup/rendezvous and EPP adoption. First implement the input/interface mechanics with explicitly uncalibrated timing; M4-004 supplies empirical calibration and independent physical validation.
- **Dependencies:** M4-001.
- **Targets:** `infra_placement.go`, `infra_config.go`, `infra_lifecycle_event.go`, group factory/kernel placement inputs and EPP lifecycle.
- **Deliverable:** group cold-start and placement model with resource costs during partial/pending/loading states.
- **Acceptance:** assigned placement and model placement inputs agree; all-rank ready barrier; no assumed cross-node timing equivalence; allocated and available capacity distinct. Placeholder/distribution inputs are labeled UNCALIBRATED with no empirical claim. This task may reach VALIDATED for logical mechanics only; that is the prerequisite M4-004 consumes, not a cold-timing fidelity claim.
- **Required tests / validation:** executed insufficient/fragmented resource, rollback, correlated-rank delay, adoption, placement-input-sensitive communication and cost tests; independent logical review. Measured distributions and physical timing validation are intentionally deferred to M4-004 and are not prerequisites for this task's logical validation.
- **Evidence / blockers / effort:** E-SRC-006, E-SRC-009, E-SRC-010, E-SRC-012; B0, data/placement contract / 4–7 days.

<a id="m4-003"></a>

### M4-003 — Implement whole-group drain, cancellation and stale-event safety

- **Status / priority / class / GPU:** TODO / P1 / CPU + SIM / no.
- **Description:** stop new admission to every member; resolve existing requests/transfers/reservations according to the actual selected stack; cancel pending groups and retain generation identity until old events are harmless.
- **Dependencies:** M4-001, M4-002.
- **Targets:** `direct_actuator.go`, group/lifecycle events, `pd_events.go`, driver callbacks and `sim/llmd` KV cleanup.
- **Deliverable:** bounded full-group scale-in with explicit failure/timeout/drain semantics.
- **Acceptance:** no partial DP drain, free migration or early GPU/KV release; request/transfer accounting reconciles; cleanup happens once and cannot be undone by stale events.
- **Required tests / validation:** executed drain during queue/running/remote-KV transfer, pending cancellation, timeout, stale completion and conservation tests; GPU drain contract checked in M4-004.
- **Evidence / blockers / effort:** E-SRC-004, E-SRC-005, E-SRC-006; B0, selected real termination/drain semantics unknown / 3–5 days.

<a id="m4-004"></a>

### M4-004 — Validate lifecycle timing and review G4

- **Status / priority / class / GPU:** TODO / P1 / SMALL_GPU + SIM / yes for real lifecycle evidence.
- **Description:** measure requested/allocation/init/rendezvous/Ready/eligible/first-service and drain/release on the selected stack. Collect designated calibration data, fit lifecycle inputs, freeze the physical model/predictions, then score separate held-out startup/adoption/drain runs. Never fit and validate on the same timing outcomes.
- **Dependencies:** M4-001, M4-002, M4-003 validated for their logical CPU contracts only, plus approved GPU/infrastructure action scope. Physical calibration is produced here; it is not an upstream prerequisite. Collection/protocol preparation may overlap those CPU tasks once its own scope is approved.
- **Targets:** GPU deployment watches/engine/EPP traces, timing calibration and holdout analysis, gate record.
- **Deliverable:** lifecycle dataset and independent G4 timing/cost validity report.
- **Acceptance:** budgets linked to policy windows; partial placements/resource residency counted; physical termination behavior matched; calibration/holdout identities and frozen predictions recorded; no warm-only evidence reused as cold validation. G4 is the first physical cold-lifecycle gate; logical M4-002 validation alone cannot satisfy it.
- **Required tests / validation:** executed lifecycle experiments and holdout analysis plus prior CPU regression/review; gate may restrict claims to warm-only if cold validation fails.
- **Evidence / blockers / effort:** new lifecycle measurements and M4 CPU records; B0, hardware and timing variability / 3–6 days plus runs.

## M5 — Runtime signals and policy evaluation (conditional)

<a id="m5-001"></a>

### M5-001 — Implement the policy-visible rank/group metric contract

- **Status / priority / class / GPU:** TODO / P1 / CPU + SIM / no direct access.
- **Description:** reuse the verified M1 raw scheduler classifier/physical observation semantics to build the expanded policy-visible publication API, runtime rank/group aggregation/dedup, freshness/missingness handling and publication/poll/scrape/cache delays. No new meaning for missing capacity/deferred metrics may be fabricated here. Existing EPP-input semantics/timing already affecting M1 belong to M1, not deferred policy work.
- **Dependencies:** M3-004 continuation; M0-003, M1 instrumentation, M2a. M4 required for any cold/pending lifecycle claim.
- **Targets:** `blis-schemas` engine metric contract if required; selected `blis-vllm` reporting; BLIS `sim/llmd/server.go`, `default_collector.go`, `cluster_event.go`, metric traces.
- **Deliverable:** versioned metric specification and runtime implementation with group/rank/role identity.
- **Acceptance:** preserves M1-validated raw reason partitions and units; KV ratios not summed as group percentages; no pods/endpoints masquerade as groups; policy inputs carry effective availability/age and missing/stale behavior; raw oracle state unavailable unless declared. M5 does not retroactively supply missing M1 physical-fidelity evidence.
- **Required tests / validation:** executed unit/deduplication/group-size/freshness/missing-data and real-observation parity checks; published-contract review.
- **Evidence / blockers / effort:** E-SRC-007, E-SRC-008, E-SRC-015, E-SRC-016; B0, shared API compatibility / 3–5 days.

<a id="m5-002"></a>

### M5-002 — Build the bounded closed-loop policy harness

- **Status / priority / class / GPU:** TODO / P1 / CPU + SIM / no.
- **Description:** implement fixed, inflight, waiting, capacity-waiting, KV, measured-capacity and temporal/composite baselines; model thresholds/windows, hysteresis, cooldown, pending supply, role coupling and action/resource limits.
- **Dependencies:** M5-001; M2a actuator for warm-only, G4 for cold/drain actions.
- **Targets:** BLIS `autoscaler.go`, collector/actuator interfaces and isolated policy evaluation module/configuration.
- **Deliverable:** deterministic policy/configuration harness with decision trace and action-domain guard.
- **Acceptance:** no look-ahead, pending supply not current service, no repeated overrequest from ignored pending groups; policy cannot act outside validated lifecycle/domain without explicit unvalidated label/refusal.
- **Required tests / validation:** executed short spike/sustained demand, pending delay, oscillation, missing metrics, role bottleneck and action-limit scenarios; independent behavioral review.
- **Evidence / blockers / effort:** ROADMAP policy contract and AD-008, AD-009; B0, action-domain validation / 3–5 days.

<a id="m5-003"></a>

### M5-003 — Tune on training workloads and evaluate uncertainty

- **Status / priority / class / GPU:** TODO / P1 / SIM / no direct access; uses validated parameter/discrepancy evidence.
- **Description:** tune thresholds/windows on training families; score independent simulation workloads with common arrivals and parameter/model discrepancy uncertainty; retain Pareto tradeoffs.
- **Dependencies:** M5-002 and calibration/policy split manifest.
- **Targets:** workload/evaluation harness, goodput/outcome metrics and allocated GPU-time ledger.
- **Deliverable:** held-out policy comparison with SLO violations/goodput/cost, false/missed actions, oscillation, delays and spike/sustained response.
- **Acceptance:** no tuning on evaluation traces, no cost claim from eligible count alone, no unique ranking when uncertainty overlaps; trace state/action envelope checked.
- **Required tests / validation:** executed cost/accounting/known-policy/ranking-uncertainty and split-leakage checks; independent analysis review. Simulation-only ranking is provisional until M5-004.
- **Evidence / blockers / effort:** G3/G4 discrepancy records and AD-008; B0, adequate validated envelope / 2–4 days.

<a id="m5-004"></a>

### M5-004 — Validate decision-relevant policy orderings on GPUs

- **Status / priority / class / GPU:** TODO / P1 / SMALL_GPU / yes.
- **Description:** freeze predicted comparisons of promising policy/baseline pairs and test unseen GPU workloads/state histories; include repeated transitions if claimed.
- **Dependencies:** M5-003; G4 for cold/scale-in/cost claims; approved GPU actions.
- **Targets:** GPU policy/benchmark harness, observation-to-actuator adapters and G5 analysis.
- **Deliverable:** independent policy-effect/order evidence and reviewed G5 claim envelope.
- **Acceptance:** relevant history/timing actually tested; GPU allocation savings measured when claimed; ranking gap exceeds measurement/model uncertainty; no production transfer inferred.
- **Required tests / validation:** executed paired policy runs, outcome/resource reconciliation and blind analysis; independent review and explicit limitations.
- **Evidence / blockers / effort:** M5 frozen predictions and new GPU artifacts; B0, hardware and controller/action scope / 3–5 days plus runs.

## M6 — Optional Kind integration

<a id="m6-001"></a>

### M6-001 — Decide whether real controller timing is necessary

- **Status / priority / class / GPU:** TODO / P2 / CPU / no.
- **Description:** identify a decision changed by actual controller/discovery timing and compare a separate conformance scenario with a live bridge; avoid integration for appearance alone.
- **Dependencies:** M3-004 continuation; proposed architecture assessment can be prepared without GPU execution, but no implementation is authorized.
- **Targets:** AD-005, AD-006, existing benchmark DSRS rendering and #1577 fixture contracts.
- **Deliverable:** reviewed necessity/adapter/time specification and explicit go/defer decision.
- **Acceptance:** named hypothesis, compatible pinned artifacts, 1× pacing/freshness contract, group units and scope/effort justified; no inference-fidelity credit from Kind.
- **Required tests / validation:** source/contract review and timing thought experiments; deferred decision is an acceptable documented outcome.
- **Evidence / blockers / effort:** E-SRC-013, E-SRC-014, E-SRC-015, E-SRC-016; B0, demonstrated necessity / 1–2 days.

<a id="m6-002"></a>

### M6-002 — Build only the justified live adapters

- **Status / priority / class / GPU:** TODO / P2 / CPU + SIM / no.
- **Description:** add listening metric/serving interfaces as needed, DSRS desired-group watches, lifecycle/endpoint mapping and monotonic 1× pacing. Reuse scenario rendering; external EPP requires explicit request/P-D/KV contracts.
- **Dependencies:** M6-001 go + explicit approval, M4 lifecycle for dynamic bridge, M5-001 metric contract.
- **Targets:** new BLIS bridge module, `sim/llmd` integration boundary, benchmark scenario/templates/collector; real external EPP adapter only if selected.
- **Deliverable:** bounded real-controller/model bridge with separate requested/observed/Ready/eligible/serving timestamps.
- **Acceptance:** no future simulated metrics, correct stale/pause behavior, group/pod/rank units correct, no duplicated actuation or hidden clock acceleration.
- **Required tests / validation:** executed HTTP/watch/idempotency/time/failure tests and CPU adapter integration; inference prediction remains separately evidenced.
- **Evidence / blockers / effort:** E-SRC-006, E-SRC-007, E-SRC-013, E-SRC-015; B0, API/version/time contract / 7–15 days depending on external EPP scope.

<a id="m6-003"></a>

### M6-003 — Validate control-plane conformance and review G6

- **Status / priority / class / GPU:** TODO / P2 / CPU + local Kind / no GPU.
- **Description:** exercise Prometheus/KEDA/HPA/DSRS/DisaggregatedSet/LWS ownership, group propagation, pending/readiness/adoption and downscale stabilization under the chosen setup.
- **Dependencies:** M6-002 and approved local cluster/controller action scope.
- **Targets:** benchmark DSRS scenario/rendering, collector adapters and mechanics fixture assertions.
- **Deliverable:** retained controller events/metrics and reviewed G6 contract/timing report.
- **Acceptance:** complete-group counts, unchanged P when D alone scales, no rank-metric/pod-pending unit bug, correct scale-in stabilization; distinguish toy metric/serving model from physical evidence.
- **Required tests / validation:** executed manual and controller up/down, pending/error/missing metric scenarios and 1× pacing checks; independent control-plane review.
- **Evidence / blockers / effort:** E-SRC-013, E-SRC-014, E-SRC-015, E-SRC-016; B0, versions/local cluster resources / 3–6 days.

## M7 — Expanded and target-scale validation

<a id="m7-001"></a>

### M7-001 — Commission target-relevant measurement probes

- **Status / priority / class / GPU:** TODO / P1 / WIDE_GPU / yes.
- **Description:** pin actual target stack/topology and measure larger DP synchronization, expert-skew tails, within/cross-node DeepEP and concurrent NIXL on the real fabric.
- **Dependencies:** M3-004 continuation, M0/M1 measurement/identity contract, target scope approval. Measurement planning can proceed on CPU separately.
- **Targets:** target guide/deployment/profiler/collectors; selected DeepEP/NIXL/backend instrumentation.
- **Deliverable:** immutable topology-width/concurrency measurement matrix and target identifiability report.
- **Acceptance:** observations on both sides of node/topology boundaries and at claimed target width; model/MLA/KV/version differences recorded; no DP2 extrapolation accepted as measurement.
- **Required tests / validation:** executed probe/clock/overhead/accounting checks and target captures; independent data review.
- **Evidence / blockers / effort:** E-SRC-009, E-SRC-010, E-SRC-012, ROADMAP transfer boundary; B0, large hardware/fabric access / 1–3 weeks plus access.

<a id="m7-002"></a>

### M7-002 — Extend/recalibrate only missing target mechanisms

- **Status / priority / class / GPU:** TODO / P1 / CPU + SIM / no direct access; consumes target measurements.
- **Description:** model identified cross-node communication/contention, rank synchronization/skew, model-specific KV and placement/startup effects; retain explicit unsupported cases.
- **Dependencies:** M7-001; G4 if target lifecycle is in scope.
- **Targets:** latency-kernel `deepep.go`, `step.go`, `kernel.go`, coefficients and placement inputs; selected engine/rank/lifecycle modules.
- **Deliverable:** target-specific model/configuration, parameter uncertainty and topology-heldout predictions.
- **Acceptance:** new terms identifiable from measurements; no hidden generic-fallback fidelity claim; train/test topologies and traces separated; unknown mechanisms not silently compensated by another coefficient.
- **Required tests / validation:** executed physical-relation/limiting-case/regression tests and blind topology/width holdouts; independent modeling review.
- **Evidence / blockers / effort:** M7-001 data, E-SRC-009, E-SRC-010, E-SRC-011; B0, identifiability/model scope / 2–5+ weeks.

<a id="m7-003"></a>

### M7-003 — Predict a target-width whole-group capacity intervention

- **Status / priority / class / GPU:** TODO / P1 / WIDE_GPU / yes.
- **Description:** freeze and test matched target P+D1 versus eligibility of P+D1+D2, with actual shared fabric/P bottlenecks and all rank endpoints. Measure cold actions separately if claimed.
- **Dependencies:** M7-002, successful small-topology G3, approved target experiment scope and resource budget.
- **Targets:** target deployment/benchmark/EPP eligibility and analysis; current guide shape would allocate 48 GPUs warm, subject to reinspection.
- **Deliverable:** target causal effects/trajectory report with full accounting and uncertainty, including helpful/ineffective cases.
- **Acceptance:** decision budgets met at claimed width and workload; no pooling away target failures; actual marginal capacity/transfer/routing behavior predicted; no production-policy claim yet without M7-004.
- **Required tests / validation:** executed paired repeated target GPU interventions, clock/resource/rank checks and independent frozen-prediction analysis.
- **Evidence / blockers / effort:** target manifests and M7-002 predictions; B0, target capacity and high-cost action approval / 1–3 weeks plus access/runs.

<a id="m7-004"></a>

### M7-004 — Validate target policy recommendations and review G7

- **Status / priority / class / GPU:** TODO / P1 / WIDE_GPU / yes.
- **Description:** evaluate selected policies on independent target workloads and real lifecycle/controller behavior relevant to the recommendation; define exact permitted claim/domain.
- **Dependencies:** M7-003, M5 policy validation method, target lifecycle validation for cold/cost claims; M6 only if actual controller integration is part of the claim.
- **Targets:** target benchmark/policy/controller configuration, EVIDENCE/DECISIONS and roadmap claim envelope.
- **Deliverable:** externally reviewed target policy evidence with explicit confidence/limitations and G7 decision.
- **Acceptance:** no recommendation beyond validated topology/version/workload/action envelope; rankings/cost savings supported independently; unsupported production guarantees withheld.
- **Required tests / validation:** executed held-out target policy comparisons, complete SLO/resource/controller accounting and independent review.
- **Evidence / blockers / effort:** M5/M7 evidence and target protocol; B0, independent workload/hardware availability / 1–3+ weeks plus runs.
