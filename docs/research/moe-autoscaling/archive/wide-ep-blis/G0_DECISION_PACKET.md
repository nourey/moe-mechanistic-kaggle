# Consolidated G0 decision packet

**Version:** 0.3.0 · **Date:** 2026-11-01 · **Disposition:** REVIEW_REQUIRED — G0 NOT_ACCEPTED. M0-004 and M0-005 remain IN_PROGRESS; all nine ADs remain PROPOSED. The owner reports independent review completed and requests these revisions; no architecture, numbers, artifact, CP-001 or execution acceptance follows. Historical reviewer usage-limit notes describe earlier attempts, not a denial of the reported completed review. [Protocol](PREREGISTRATION.md), [resource worksheet](RESOURCE_WORKSHEET.md), [domain/brief](ROADMAP.md#fd-001) and [evidence](EVIDENCE.md#e-m5-004--final-protocol-reconciliation) form one review bundle.

## Decisions requested from the project owner

No default selection or signature is inferred. Accept/reject **named facets** with a dated owner reference; partial approval does not accept an entire AD. The smallest decision set is six bundles:

| ID | Exact owner choice requested | Current disposition |
|---|---|---|
| O1 — SLO and validity contract | Supply per-class TTFT/mean-TPOT limits, valid output/length/terminal rules, terminal/telemetry grace or explicit completion SLO, allowed failure/harm/reliability guards; accept fixed intended cohort/H with deadline ascertainment and no survivor filtering | Required numeric/semantic fields null. F120 is illustrative administrative follow-up |
| O2 — Engineering utility and budgets | Choose absolute useful gain u_j or explicitly adopt a reference fraction (20% is illustration); supply positive C-reference floor and precision/mapping rule; harm margin h_j; static/component and signed/absolute intervention-error budgets. Approve half-u error/quarter-u precision only if they support the chosen decision and SLO slack | All acceptance values pending; C-REF may determine numbers later via frozen rules, never I controls/outcomes |
| O3 — Statistical/resource design | Approve confidence/CI validity, independent-block precision/variance rules; core-first I-D/P domain; separate search-wide error budget, stability horizons/events/tolerances and contrast candidate/sensitivity/separation rule; release actual billable RQ/RC1/RC2/RS/RI ceilings independently | 37-claim allocation and12–40 remain unaccepted scenarios, not adequacy. Search alpha is separate; no current phase cap or actual billed unit is approved. No affordable n or reachable positive contrast is established |
| O4 — Domain and source direction | Accept compatibility .31 direction (retain .29 control), pinned Qwen BF16, TP1/PP1/DP2/EP2 P+D1+D2 warm mechanism, standalone study and fair simpler-model comparison; select supported workload families and physical A/B/C layout once inventory is known | AD-001/003/004/006/007/009 direction facets defensible now, hardware and target execution conditional. Exact .31 pair remains unqualified |
| O5 — Routing/transfer/measurement contract | Accept single F-derived real/embedded authority direction, complete epoch+membership acknowledgment, independent per-role fixed picker, old binding preservation, normal P pin/notify/release and D reservation; FCFS/no retry/recompute/HA/migration performance envelope; M1 raw classifier and M5 policy boundary | AD-002/005/008 relevant facets conditional on bounded implementation and later parity/functional qualification; cannot claim existing gate |
| O6 — Freeze and named permission | Decide CP-001 separately by dated scoped approval, or retain the full-G0-before-any-construction rule. Resolve full-G0 inputs/protocol and correction disposition separately; GPU spending/execution requires its own authorization | CP-001 PROPOSED_NOT_APPROVED; full G0 unchanged. Permission to construct/test a CPU artifact would not qualify it or authorize GPU use. This instruction approves documentation only |

Q/C/S/I/PT/PF whole-lineage separation, Q never used for performance, heldout prediction freeze, fixed intent-time matched comparison and no automatic G3 continuation are ready for explicit principle approval. This packet records **no acceptance**. Numerical SLO/budget choices, hardware, fully materialized data and eventual GPU claims cannot be approved as facts from source inspection.

## Immutable stack closure

| Layer | Already audited immutable candidate | Missing exact pin/config to close |
|---|---|---|
| Model | Qwen revision `ad44e777bcd18fa416d9da3bd8f70d33ebb85d39` | Actual artifact checksums/format, tokenizer/chat-template and length/ignore-EOS/API recipe |
| BLIS / compatibility / kernel | B `5281fc964fb6053af40ffea24ddb3307374f1943`; V `99d3fd73d0814bfcb54ff263d7f79accbaccba2e`; K `726f64b8327fcdff932c51cd84053b13141ed997` | Reviewed build/lock/dependency inputs, .31 selector, exact scenario/catalog/config hash, approved limited patch plan; H100 EP2 calibration absent |
| Real vLLM | .31 source `db9527a46873454610df6dbedf79a36d6bf1a7f6` | Registry+immutable base image digest, source/build provenance and package lock; a .31 tag or .30 guide is insufficient |
| EPP/sidecar | F `3ee50d490cd99a5c7c1046b2171f4602e4c133b2` common-source proposal | Base build/image/dependency digests, real/hosted profile/plugin composition, manual gate/ack/picker patch scope; no implemented artifact claimed |
| GPU/communication | Six H10080GB candidate; EP2 peers on-node | Access, exact SKU/UUID and host/device mapping, NVLink/PCIe/NIC/network placement A/B/C, driver/CUDA/NCCL/UCX/NIXL/DeepEP versions/builds, attention/cache kernels and controlled clock/power settings |
| Effective serving config | TP1/PP1/DP2/EP2×3, BF16 KV/block16; candidate maxlen8192, batch2048, maxseq32, utilization.85, graphNONE under selected DeepEP HT | Full effective args/env/hash, actual launch/pod/rank endpoints, group IDs/incarnations, NIXL READ advertised IPs/ports, source lease/heartbeat settings, disabled HTTP retries/recompute/APC/offload/spec/EPLB. Every value is a proposal until signed |
| Observation/workload | M0-003 contracts and unmigrated v0.2.0 template drafts | Collector/client/schema and timing/bin/cache/poll settings, native classifier reason ownership, sender checks, generator/PRNG/corpus lineage/tokenizer/seeds, output-stop semantics, v0.3.0 search/reachability/stage-gate form migration and protocol/analysis hashes |

These audited sources are inputs, not deployable qualified outputs. Source analyses and22 selected prior CPU test results do not execute the exact Qwen .31 DP2 target, verify actual memory headroom, real NIXL/EPP correctness or establish latency fidelity.

**Freeze stages:** G0 requires complete immutable input/base/config/build-plan identity and approved supported hardware/domain/brief. Derived B′/V′/F′ source/content digests, built image digests, collector and final effective config are future construction outputs, reviewed/pinned before qualification. Measured usable KV/workspace headroom is a qualification output, not an invented G0 measurement. Generated C-derived S/I numeric rates, exact n/ref/H/N and prediction outputs freeze under the approved rule before their heldout access. This does not permit floating inputs or leaving an intended target configuration unspecified.

Physical placement is currently conditional on inventory and the bottleneck question. Under the existing G0 rule, unknown required hardware/base-image inputs block **final G0**. Direction-only approval can be recorded now, but authorizes no CPU work. The owner-requested CP-001 amendment below defines that narrower scope but remains PROPOSED_NOT_APPROVED; this packet does not activate it or relax full G0.

## First implementation scope: active G0 rule versus proposed CP-001 exception

**Active rule:** no CPU implementation until full G0 and explicit construction scope are accepted. The following is the requested **separate change proposal**, not a silent relaxation and not accepted by the current documentation instruction.

<a id="cp-001"></a>

### CP-001 — CPU construction only, PROPOSED_NOT_APPROVED

**Owner decision requested:** accept/reject this narrow exception with date/reference, source/dependency/input hashes, actual editable checkout, exact six-file scope, logical test plan and≤5 engineer-days/40hours ceiling. An owner may approve this facet without supplying production SLOs, physical topology, GPU image or calibration budget; those still block full G0 and all real experiments. Until this separate approval is recorded, the existing G0 rule remains in force. Approval of the proposal and permission to execute its named CPU work must be explicit; planning approval is neither.

**Minimal entry inputs:** B `5281fc964fb6053af40ffea24ddb3307374f1943`, V `99d3fd73d0814bfcb54ff263d7f79accbaccba2e`, K `726f64b8327fcdff932c51cd84053b13141ed997`, schemas v0.8.0, unchanged B go.mod/go.sum and source/model catalogue digests; CPU toolchain pinned to the module's Go1.27.2 (or separately reviewed equivalent); .31 target/.29 control selectors; synthetic logical topology/identity/input contracts and known unsupported semantics. Identify a real future editing checkout rather than writing the audited `/private/tmp` copies or treating this llm-d docs repo as inference-sim. No image build, fetch, dependency upgrade or checkout creation is authorized now.

**Only deliverable:** compatibility .31 Qwen TP1/PP1/DP2/EP2 **P+D1 fixture** with group/rank identity, six-device accounting, reserved/inert D2 boundary and explicit per-rank usable-KV input/provenance. No claim that D2 is a loaded simulator group. Initial capacities are synthetic/unmeasured and equal within each active DP2 group; reject heterogeneity instead of hiding it. Retain .29 regression as software control, not target physical evidence. Physical A/B/C placement remains unresolved; a synthetic fixture location is not an owner hardware selection.

**Exhaustive writable allowlist, in `inference-sim/inference-sim` only:**

1. `testdata/scenarios/qwen3-30b-a3b-h100-1p1d-dp2-v031.yaml` (new).
2. `cmd/testdata/wide-ep-blis/fd001-cpu-inputs.json` (new).
3. `cmd/wide_ep_blis_fixture.go` (new, fixture input/config adapter only).
4. `cmd/wide_ep_blis_fixture_test.go` (new).
5. `cmd/engine_build.go` (configuration/provenance wiring only).
6. `cmd/engine_driver_build.go` (only necessary configuration/identity wiring, no selector or execution-semantic change).

The authoritative per-file restrictions, input/equal-capacity contract and stop conditions are in [ROADMAP's exact lane](ROADMAP.md#cpu-construction-files). No other file/repository is writable under CP-001, including .29 control, dependency locks, schema/kernel/compat engine, sim/cluster, EPP or real vLLM. Existing source `poolOverrides.TotalKVBlocks`→`resolvePoolConfig`→`EngineSettings` supports a narrow constructor input seam; it does not establish a complete measured-capacity CLI/trace route. If six-file scope cannot preserve explicit capacity provenance, stop for scope amendment.

**Required future logical checks:** exact selector/model/parallelism/geometry; correct four active rank endpoints and six reserved GPU identities; inactive D2 cannot dispatch; per-rank and group KV/resource conservation; malformed/unsupported values refuse; identical input hashes yield reproducible construction/replay; retained .29 CLI P/D/DP regression. Tests may execute only after the separate CPU authorization. No throughput, latency, memory-fit or hardware fidelity criterion is accepted from them. Independent logical review must explicitly label this limited claim.

**Effort/stop:** proposed3–5days, hard proposed ceiling5days/40engineer-hours including tests/review. Before writing an unlisted file or implementing classifier/source-pin/D-reservation mechanics, dependencies, heterogeneous KV, core/P-D framework, new CLI/schema or routing, stop and request a new bounded lane. An estimate beyond that cap stops the work; no automatic extension.

**Task boundary:** M1-001 implements fixture and KV input. M1-002 owns raw classifier, required normal P pin→notify→release and D reservation implementation/capture/CPU verification under its own future scope. M1-007 owns real admission qualification; M2a owns simulator D2 activation. None is granted by CP-001. Full M1 is now estimated roughly8–16 engineer-weeks including integration contingency, excluding hardware waits; historical3–6weeks is superseded as a planning estimate, not replaced by an accepted schedule.

**First step if CP-001 is explicitly accepted:** a read-only inventory of the chosen editing checkout and locked dependencies, then make the first bounded change in the new scenario YAML and fd001-cpu-inputs.json ledger, pin/hash the synthetic per-rank capacities and confirm the existing constructor path before further configuration wiring. Report/refuse an unsupported seam before changing production wiring. Next construct and logically check that slice only. Do not install real serving images or start Q/C/S/I data work.

**Exit:** source/config/input hashes and logical test logs, independent scope review, all synthetic/unqualified assumptions visible. Passing this CPU facet is **not** full G0, Q pass, complete M1 physical readiness, calibration approval or an accepted architecture. Unresolved source pin/notify/classifier and real measured-KV/placement effects remain explicit blockers for later physical claims. No facet or task is marked complete here.

## Prerequisites and gate decision

| Boundary | Required evidence/approval | Pass/fail disposition now |
|---|---|---|
| Before CPU construction | **Active rule:** full G0/named scope and explicit implementation permission. **Unaccepted alternative CP-001:** only its minimal immutable CPU inputs, six-file/test/effort lane and separate owner construction authorization | **Not met under either route.** Current user authorized documentation only; full G0 is unchanged |
| Before evidentiary CPU qualification | Reviewed derived source/config/artifact freeze, applicable test/claim contract and retained logs | Future. Development tests during authorized construction are allowed but do not bypass derived-release review |
| Before real functional GPU qualification | Separate GPU execution authorization/reservation; exact devices/images/config; reviewed collector/sender/accounting/clock schema; sealed Q families/offsets/reset/epoch variants; expected functional checks and budget. Preliminary residency fit may fail and is evidence, not an entry assumption | Future. No CPU/source result qualifies GPU behavior |
| Before calibration | M1-007 VALIDATED for the exact manifest: all six ranks/EP resident, usable KV/workspace headroom, actual remote KV, all8 P→D paths, D2 exclusion/complete admission+ack, each D2 rank serves, D1 binding/transfer survives commit; sender/telemetry function and resets correct | Missing all actual GPU qualification. Q results never fit or score performance |
| Before heldout access | C-only rate/ref/variance/duration/n/resource closure, model/prediction hashes, S/I partitions and exposure ledger sealed; static G1 conditions as registered | Future. No initial two-eligible-D performance in calibration |

**Formal full G0 PASS requires all (unchanged by the unaccepted CP-001):** explicit owner acceptance of named M0-004/AD facets and final v0.3.0-or-approved-successor protocol; actual required parameters or fully specified prospective C-only derivation rules; recorded independent review and owner disposition of the reported revisions, plus approved outstanding statistical/feasibility choices; complete immutable input/base/config/hardware manifest and approved derived-build plan; supported/excluded domain plus bounded first edit/test lane; recorded permission limited to named construction. Missing any item means **G0 NOT_ACCEPTED / hold**, not a claim that the architecture is physically disproved. An accepted G0 cannot certify unbuilt or GPU-unexecuted artifacts. Rejected required scope or infeasible resource/precision plan means revise before approval. Runtime qualification is after G0 and before calibration, so it is not a circular prerequisite to constructing its mechanism.

Remaining missing evidence includes sender arrival fidelity, correct deadline/terminal capture, target .31 Qwen DP2 execution, measured memory/source-pin behavior, EPP real/hosted parity and admission mechanism, hardware-specific EP2/NIXL contention, independent block/CI validity and affordable required precision. The2026-10-31 reviewer invocation hit a usage limit; this is historical. On2026-11-01 the owner reports independent review completed and supplies revisions; no independent agent was invoked or test/experiment executed in the current revision. Formal numeric/architecture acceptance remains absent.

**Next action:** owner decides CP-001 separately and responds to O1–O6/search/contrast/stage-budget choices. Record review-correction disposition and exact permission; close full-G0 input requirements before its own decision. Until then stop for review. No G0, architecture or numerical acceptance is inferred by this packet.

## 2026-11-01 decision summary

Search98% denominator rule withdrawn; realized-arrival/backlog/terminal conservation plus bounded search-wide uncertainty replaces it as a proposal. The I-D1.10mu/C-REF.90mu/u.20g_ref recipe now requires a C-only reachability/sensitivity screen before holdouts. Core-first spending proceeds only through independently approved Q, C, S and I gates using actual billable servers/GPUs and full preparation/wait costs. No point count or historical budget forecast proves adequate evidence. [Protocol](PREREGISTRATION.md) and [staged worksheet](RESOURCE_WORKSHEET.md) hold the detailed rules. Seven pre-edit records and older evidence are preserved. All decision/task statuses remain unchanged.
