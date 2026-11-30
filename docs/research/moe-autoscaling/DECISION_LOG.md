# Decision log

## 2026-11-29 H200/OpenShift implementation update

| ID | Status | Decision/reason and boundary |
|---|---|---|
| R11 | OWNER_DECISION | H200/OpenShift, four full GPUs per node. Stage 1 P2+D1_2 on one node; Stage 2 P2+D1_2+D2_2 across two nodes, possibly eight reserved GPUs; no primary MIG. Supersedes R04 hardware/discovery allocation only. |
| R12 | RECOMMENDED, primary FP8 retained | H200 makes BF16/EP2 plausible; keep selected FP8 as primary, separate BF16/EP2 hypothesis rather than silently changing precision or EP width. Actual residency/headroom unmeasured. |
| R13 | OWNER_IMPLEMENTATION_APPROVAL | Implement local OpenShift/native observation/E0 artifacts, CPU/static verification and commit/push. No GPU, cluster, allocation or spending execution before review and confirmed access. Supersedes R10's task-specific no-implementation boundary only. |
| R14 | IMPLEMENTED CANDIDATE / NOT PHYSICAL | Natural P HT, D LL+DeepGEMM/DBO V1; retain APC/async/chunked/EPLB and native graph/shared-overlap guards. MTP/Thinking and unsupported combinations remain separate. Missing routing/placement/ubatch attribution keeps full E0 gate closed. |

The historical R04/R10 entries remain exactly as originally recorded below; they do not reassert the superseded allocation or task boundary.

Current implementation/evidence: [H200 checkpoint](H200_IMPLEMENTATION.md). This dated entry supersedes only conflicting hardware, allocation and execution-status references in the earlier checkpoint below; scientific safeguards and earlier results remain in force. Exact earlier text is preserved in `archive/h200-20261129-before/`.

## Earlier documentation checkpoint — retained history (9c2e8fc)

Checkpoint: 2026-11-29. This is a new active register; archived AD/FD/G0 decisions
retain their original status and scope. A later assistant recommendation does
not override an owner choice. Source support does not approve execution.

| ID | Status | Decision/reason and boundary |
|---|---|---|
| R01 | HISTORICAL | Explore GPU-calibrated BLIS for complete-group Wide-EP capacity changes. CPU work established bounded mechanics, not physical fidelity. Original reasoning is retained in [legacy decisions](archive/wide-ep-blis/DECISIONS.md). |
| R02 | HISTORICAL / active method superseded | Qwen3-30B-A3B BF16 was favored for simpler state/observer continuity and a four/six-GPU EP2 path. Those arguments were practical, not evidence that Next lacked scientific value. |
| R03 | OWNER_DECISION | Study physical mechanisms and physical discovery/validation; no BLIS/simulation is required in the active plan. Owner-reported H100 access removes the need to use simulator development as a proxy for physical observations. This does not invalidate earlier CPU evidence. |
| R04 | OWNER_DECISION | Primary model Next-80B-A3B-Instruct-FP8; initial six H100s, 80 GB provisional; three independent TP1/PP1/DP2/EP2 groups P/D1/D2. Allocation/digests/runtime readiness are not established by the selection. |
| R05 | OWNER_DECISION | Keep all groups resident; intervention admits complete D2 only for new bindings. Existing D1 ownership/transfers remain bound. Startup latency is a separate later question. |
| R06 | OWNER_DIRECTION | Preserve the natural physical execution regime. Do not disable features merely for hooks, force-enable unsupported features for complexity, or equate eager diagnostics with the optimized reference. |
| R07 | PROPOSED | Latest reference: P HT; decode LL+DeepGEMM+DBO with a qualified V1 path; APC/chunked/async retained; EPLB enabled as a local-mitigation research choice; redundant count initially native zero. This is not an approved deployment manifest. |
| R08 | PROPOSED | E0-A controlled arrival-rate exploration, then E0-B heterogeneous serving. Both keep D2 excluded. Earlier 512/256 example is a narrow operational condition, not a serving-wide validity domain. |
| R09 | OPEN DEPENDENCY | MTP and Thinking are meaningful research branches. Instruct is non-thinking; Thinking needs a different checkpoint. Exact FP8/MTP/runner/DBO/NIXL coexistence remains unqualified. |
| R10 | OWNER_DECISION | Preserve originals, evidence distinctions and unresolved questions in this repository; dedicated docs commit/push authorized. No E0 implementation or GPU execution authorized by this task. |

## Why model selection changed

The earlier simplicity-first recommendation did not prioritize the revised
scientific question sufficiently. Next adds sparse working-set variation, shared
work, hybrid context/state pressure and quantized execution regimes. These can
expose failures of aggregate-rate or KV-only signals. More mechanisms also worsen
identifiability; they are opportunities, not automatic proof of relevance.

FP8/EP2 was preferred over automatically requesting BF16/EP4: it retains two DP
owners per group and fits a six-GPU three-group candidate. Quantization is itself
a real serving regime. More GPUs are justified for a clear precision/EP hypothesis
or an essential observability requirement, not simply because BF16 sounds cleaner.
FP8/EP2 versus BF16/EP4 cannot isolate precision.

## Corrections that must not be lost

- "Next cannot do DBO" is too broad. The identified hybrid+DBO blocker is V2;
  V1 has a candidate path, not a physical PASS.
- Shared expert work does not inherently require EP communication. The actual
  fused/local/overlap path must be observed.
- Native waiting `capacity` is not a KV-refusal reason. KV usage is a common
  logical block-pool fraction, not separate FA/GDN bytes.
- Next NIXL intentionally leaves trailing prompt work for D in relevant modes;
  this is not full-prompt fallback.
- Dynamic expert placement is not the EPP discovery generation or eligibility
  epoch. Mapping at execution time must be retained.
- Fixed length/content discovery is useful but cannot replace heterogeneous
  contexts, prefix reuse, natural stopping or longer-lived state experiments.

## Authority and unresolved reconciliation

M1-002 remains IN_PROGRESS; full G0 NOT_ACCEPTED; no target Q/C/S/I is promoted.
Historical M0-001/002/003 and M1-001 bounded acceptances stand. M1-007 has bounded
CPU preparation, not physical qualification. FD-001, old preregistration, O1-O6,
SLOs, spending and images are not silently approved by model selection.

The old BLIS contract required full six-GPU Q before calibration; later component
proposals placed smaller measurements earlier. That conflict is preserved in
[the Stage 1 contract](archive/wide-ep-blis/STAGE1_STATE_TRANSITION_CONTRACT.md).
BLIS calibration is now outside the active plan; this register does not rewrite
that historical gate or retroactively authorize any previous experiment.

Original owner prompts and reports: [archive index](archive/README.md), especially
the [model reconsideration](archive/conversation/2026-11-29-01a22757-fef9-7170-a996-7c2163469139.md)
and [full-regime design](archive/conversation/2026-11-29-01a22773-54e6-7cc0-b2c5-e9f459b81372.md).
Future changes append a dated entry with authority, reason, evidence and affected scope.

## 2026-11-30 — bounded native observation implementation

R15 — OWNER_AUTHORIZED_IMPLEMENTATION / CPU-CHECKED, NOT PHYSICALLY_QUALIFIED.
Following acceptance of `eb1952f` as CPU/static preparation, implement the standalone
V1 routing tape, exact submission/row/ubatch and effective placement witnesses,
native EPLB/FP8/shared/dependency/hybrid hooks and immutable image context. The
11-file pinned vLLM delta is an isolated, reversible image patch; the accepted
local EngineCore producer and unrelated dirty adapters are unchanged. Public
return-routed-experts guards and native optimization choices remain intact.
See [scope and exact H200 acceptance](NATIVE_OBSERVATION_QUALIFICATION.md).
No physical result, SLO, G0, D2 readiness, GPU allocation or execution approval follows.
