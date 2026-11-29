# GPU-calibrated BLIS Wide-EP research roadmap

**Record revision:** 17 · **Updated:** 2026-11-19 · **Executed-evidence cutoff:** 2026-11-10 · **Documentation/source review:** 2026-11-19 · **Owner:** project maintainer, with Codex as documentation/engineering assistant.

**Approval boundary:** the 2026-11-19 supplement preserves research reasoning and draft measurement design only, with no new implementation or execution permission. The 2026-11-08 reconciliation records independently audited, previously executed CPU and offline render evidence. It authorizes documentation only. Earlier bounded CP, native drain and host-linkage dispositions retain their scopes. The 2026-11-04 terminal export remains a bounded CPU PASS pending independent review of that separate bundle. Full G0 remains NOT_ACCEPTED.

## Current State

| Field | Current value |
|---|---|
| Current milestones | M0-001/002/003 and M1-001 retain their bounded VALIDATED scopes. M0-004, M0-005 and M1-002 remain IN_PROGRESS. M1-007 is IN_PROGRESS for the already executed bounded CPU preparation. Q-FUNCTIONAL has not started. |
| Hosted activation | Six simulated rank engines were resident in both arms. Control and treatment each completed 8/8 requests, with D2 dispatch 0 versus 4 and unchanged precommit D1 bindings. The shared authority and configured deterministic picker ran against synthetic witnesses and simulation time. [E-M1-012](EVIDENCE.md#e-m1-012) |
| Real runner | Controlled discovery qualified E0 and the loopback NO_CHANGE returned HTTP 200 without an epoch transition. Production ENABLE_D2 returned HTTP 503 with LIVE_READINESS_UNAVAILABLE. Earlier CPU treatment used injected synthetic readiness. Real E1 remains unqualified. [E-M1-013](EVIDENCE.md#e-m1-013) · [E-M1-014](EVIDENCE.md#e-m1-014) |
| Producer and benchmark | Pinned vLLM 0.31 Linux ARM64 CPU tests passed 20/20 and the separate native ZeroMQ utility probe passed. Offline benchmark RenderPlans and overlay assertions passed. Model serving and deployment remain unqualified. [E-M1-015](EVIDENCE.md#e-m1-015) · [E-M1-011](EVIDENCE.md#e-m1-011) |
| Regression disposition | Hosted broad core is PARTIAL, 577 PASS / 1 FAIL / 2 SKIP. The baseline-reproducible TestINV1_NoInlineClusterConservationSums failure and unresolved host in-flight warning variation remain recorded. [E-M1-012](EVIDENCE.md#e-m1-012) |
| Open blockers | Exact hardware/allocation and image/transport pins, production rank-local incarnation/readiness consumer, discovery freshness, all-rank collector and cross-clock publication, physical EP2/NIXL/old-binding evidence, and valid repeatable run preparation. [M1-002 gap matrix](M1-002_REMAINING_GAPS.md) |
| Next actionable task | Review the [continuity handoff](RESEARCH_HANDOFF.md), [conflict register](DECISIONS.md#research-continuity-register-2026-11-19) and [measurement contract v0.1](PD1_GPU_MEASUREMENT_CONTRACT.md). If accepted, separately authorize the smallest client ledger + P/D identity-correlation increment; no implementation here. In parallel close O1–O6 and immutable hardware/image/model/transport/run inputs. Keep Q-PD1 distinct from full M1-007; obtain explicit GPU/spend release. [Owner worksheet](G0_OWNER_DECISION_WORKSHEET.md) |
| Decision status | G0 NOT_ACCEPTED. ADs, FD-001, preregistration, hardware selection, SLOs and spending retain their proposal or pending status. Q/C/S/I GPU experiments remain unexecuted. |
| Canonical records | [TASKS.md](TASKS.md), [DECISIONS.md](DECISIONS.md), [EVIDENCE.md](EVIDENCE.md) |

This directory is the resumption record for this research effort. It does not activate historical #1431/#1326 work, supersede their approvals, or change architecture-managed workspace state. Source facts inherited from the preceding audit are pinned in EVIDENCE.md; they are not claims about an uninspected future HEAD.

### 2026-11-19 supplement — research continuity and causal evidence

[RESEARCH_HANDOFF.md](RESEARCH_HANDOFF.md) is the read-first entry point. [MOE_CAUSAL_REFERENCE.md](MOE_CAUSAL_REFERENCE.md) preserves rank-local request/KV ownership versus coupled EP computation, conditional bottleneck explanations, L1 decision/L2 execution/L3 capacity/L4 intervention evidence and BLIS representation limits. [PD1_GPU_MEASUREMENT_CONTRACT.md](PD1_GPU_MEASUREMENT_CONTRACT.md) consolidates the original **v0.1 review draft**, not an approved run protocol. Six original final reports and their source requests are retained in the [provenance capsule](artifacts/research-continuity-20261119/INDEX.md); E-R-001 records this documentation/source audit, not a new GPU or test result.

The conceptual sequence is Q -> proposed characterization M -> C -> independent S -> signal discovery -> I -> later closed-loop policy. Four-GPU Q-PD1 is a first functional step; **full six-GPU M1-007 remains the canonical prerequisite before C** unless separately amended. M creates no approved partition or seed range. Scheduled-offer versus actual-send TTFT, token/chunk semantics, single-token TPOT and unapproved numeric SLO/knee inputs are explicitly unresolved in the decision register. PREREGISTRATION, FD-001 and O1–O6 are not silently changed.

The next implementation candidate is client request ledger + validated P/D joins, followed by separately bounded scheduler/KV diagnostic receipts and actual disaggregated-request-linked all-rank profiling. Reuse existing benchmark fields first. No new collector framework, scenario taxonomy, model fitting or CPU mechanism expansion is approved. Same resident E0/E1 resources, no old-binding migration, simple-model comparison, strong data separation and unknown-outcome accounting remain research constraints.

Git inspection finds the existing research directory untracked. This task preserves local files, before snapshots, exact report exports, source/evidence hashes and an incremental documentation patch; it does not commit, publish or establish off-machine backup. Existing numerical results, failed attempts and milestone/approval statuses remain unchanged.

### 2026-11-10 supplement — first physical smoke priority

The isolated two-T4 Kaggle NIXL READ diagnostic is closed as a bounded functional PASS. The payload lane within UCX remains unresolved. The preferred next physical run is a separately authorized four-GPU Qwen3-30B-A3B BF16 P+D1 smoke with two independent DP2/EP2 groups and all four P→D1 rank pairs. The small two-GPU Actions smoke is a fallback for unavailable four-GPU access or a specific NIXL integration issue. Obtain the named allocation, immutable deployment pins, Q evidence plan and applicable approvals before execution. Six-GPU Q-FUNCTIONAL, M1-002, M1-007 and G0 retain the dispositions above. [E-M1-016](EVIDENCE.md#e-m1-016)

### Terminal receipt closure — revision14

One selected replacement-only linkage test exported terminal rows for `cp002-00` and `cp002-01` in the Qwen P+D1 fixture. The receipt separates the callback's cluster dispatch tick from `OnDone.at`, the modeled client-visible completion equal to decode departure plus configured host overhead. The test observed neither a real client receipt nor publication timing. [Raw receipts](artifacts/m1-002-terminal-receipt-20261104/terminal-receipts.json) · [Verified archive](artifacts/m1-002-terminal-receipt-20261104/m1-002-terminal-receipt-20261104-review.zip) · [Evidence](EVIDENCE.md#e-m1-010--bounded-terminal-receipt-cpu-closure)

The [current M1-002 matrix](M1-002_REMAINING_GAPS.md) distinguishes the closed CPU receipt gap from real .31 scheduler/KV, cross-clock, collector and publication requirements. The [owner worksheet](G0_OWNER_DECISION_WORKSHEET.md) separates current G0 decisions from future qualification outputs.

### Changed-library host CPU linkage closure — historical revision13

The accepted native tree is synchronized at `/Users/ayberk/dev/blis-vllm`. The approved host fixture uses this exact replacement with unchanged locks. The first D1 landing was observed as deferred and unadmitted before its first native decision at the same tick. Separate modeled post-finish visibility and observer non-interference passed. [E-M1-009](EVIDENCE.md#e-m1-009--bounded-changed-library-host-cpu-linkage-closure) retains the receipts, failed attempts and test comparisons. [Portable review ZIP](artifacts/host-gate-closure-20261104-review.zip) · [Verification instructions](artifacts/host-gate-closure-20261104/VERIFY.md)

The [remaining-gap assessment](M1-002_REMAINING_GAPS.md) separates fixture qualification from raw collection, real routing and ownership qualification, G0 and physical validation. At revision 13 the read-only audit awaited separate scope approval. It subsequently returned PARTIAL and the owner approved the bounded terminal export.

### Native landed-KV drain repair closure — historical revision12

This section describes the prior workspace state. Durable synchronization and the host-linkage disposition are recorded above.

Independent external review accepted the incremental three-file patch against the CP-003 baseline. The accepted temporary V checkout has **eight distinct changed paths** because the repair strengthens one of the six existing CP-003 files. The repair releases request-owned refs during native queue extraction while retaining reusable cached content and surviving owners. [E-M1-008](EVIDENCE.md#e-m1-008--native-landed-kv-drain-repair-closure) records exact hashes, failing reproducer, release-disabled mutation, CPU passes and unchanged full-suite failures. The complete [accepted archive](artifacts/native-kv-drain-closure-20261103/native-kv-drain-repair-20261103-review.zip) is preserved byte-for-byte.

Durable V remains read-only in this workspace. Its original six CP-003 file hashes and locks match the pre-repair state. The temporary checkout remains the verified repaired source. [Checkout and archive verification](artifacts/native-kv-drain-closure-20261103/VERIFICATION.json)

### CP-003 closure and native KV drain finding — historical revision11

The following investigation and repair proposal describe the pre-repair state. Revision12 above records the accepted repair.

[CP-003 closure](artifacts/cp003-close-kv-drain-20261102/CP003_CLOSURE.md), E-M1-006: durable `/Users/ayberk/blis-vllm`, base/HEAD `99d3fd73d0814bfcb54ff263d7f79accbaccba2e`, branch `codex/cp003-native-waiting`, exact six accepted source hashes and unchanged locks. Existing temporary checkout also matches; neither source checkout was edited or recreated. Accepted original raw evidence and ZIP SHA256 `23e6382a712b1c942a55e598c39344f68770498746a6c88fb467d824b50188a7` remain preserved. The native API truthfully reports resource state; CPU closure does not imply GPU, host linkage, real reason parity or full lifecycle acceptance.

E-M1-007 / [repair approval packet](NATIVE_KV_DRAIN_REPAIR_PACKET.md): current no-repair diagnostics prove two orphan live references after a completed-receive waiter is drained. RequestMap retains blocks0/1 at ref1/InUse while queue/contract/transfer owners are empty; cached hashes alone do not explain it. Three distinct cycles retain6 blocks; a3-block fixture cannot admit its next pull until a separately labelled existing-release control restores capacity. Normal native abort/timeout/failure controls free their allocations. All tests used existing source unchanged; additional diagnostic code was supplied only via Go overlay, with complete logs and the expected failing desired-release test retained.

This blocks correctness/fidelity acceptance for exercised landed-holder drain/reroute while the source engine remains alive. It is not a demonstrated blocker for separately approved static no-drain host work or real-stack no-drain GPU functional qualification. Real graceful drain is not selective reroute; real receive/send/GPU fences must still delay release where applicable. Broader adapter/offload ownership and asynchronous failure parity are separate source-identified risks, not folded into the proposed repair.

Proposed next lane: existing permitted `/private/tmp/cp003-native-waiting-20261102`, matching accepted hashes; **three-file incremental repair / maximum12h including tests and review**, pending owner approval. Only core drain's existing KV-release boundary plus focused tests; preserve classification, native request/routing semantics, all CP-003 history and unrelated user work. No automatic host integration, GPU qualification or later milestone follows.

### CP-002-R closure and proposed CP-003 dependency lane — historical revision10

The following paragraphs preserve revision10's then-current proposal/approval state; the latest Current State above governs current workflow.

CP-002-R is **VALIDATED only for bounded CPU host accounting**, by the current owner's acceptance of independent external PASS. B HEAD remains `5281fc964fb6053af40ffea24ddb3307374f1943`, branch `cp-001-m1-001`; four accepted source hashes match current files. E-M1-004 records the pre-fix inline-release completion missed by event-local accounting, the minimal cumulative terminal repair,51 distinct selected prior PASS functions, and warning mapping. The old matched selection goes25→24 warnings: one unbounded defect removed;24 reconstructed legitimate finite-horizon pipeline cases retained. No test is rerun here and no full fidelity claim follows. The accepted [immutable review ZIP](https://raw.githubusercontent.com/nourey/llm-d/7220d303a6d394528546219350ead923e7f07277/cp002-r-20261102-review.zip), SHA256 `02e221a9dac02880a8878a3978dda6c5a285d724da3dd20adb8b6cc1fca41177`, contains the complete raw evidence; local provenance is in E-M1-004 and INPUT_VERIFICATION.

The next proposed increment is [CP-003](CP003_APPROVAL_PACKET.md), **native compatibility raw classification only, six V files, hard24h including tests/review**. Use actual owner populations and transitions; preserve deferred membership after KV landing until scheduler admission. Running, positive-token scheduled work and P-held resources remain distinct. Include transfer-only records, DrainWaiting cleanup and all-rank decision capture before any DP finish. `inFlightRequests` is neither classifier input nor population oracle. Public metrics/host integration remain a separate lane.

The inspected V .32.0 package at `99d3fd73d0814bfcb54ff263d7f79accbaccba2e` supplies the compatibility .31 path. Six-file feasibility is **conditional**: require owner acceptance of an explicit provenance-bearing domain witness and immutable constructor capability facts; cfg alone cannot prove attention/request semantics hidden by the backend/conversion. Unknown domain must be unsupported. No authorized writable V development checkout exists; proposed `/Users/ayberk/blis-vllm` setup is itself not approved. Module-cache/audit copies stay read-only.

Proposed sequence: **review/approve CP-003 API/domain-witness/file scope and V setup → pinned writable-checkout verification → bounded native construction/tests → external acceptance → separately approved immutable V→B integration/raw collector work**. CP-002-R closure removes the demonstrated host defect but does not approve this sequence's execution. M1-007 still owns real admission qualification; M2a owns D2 activation; GPU/calibration and full G0 retain their existing gates. M1-002 remains IN_PROGRESS, with no promotion of architecture decisions.

## Motivation and success claim

The goal is to reduce repeated expensive GPU experimentation when researching autoscaling of **complete MoE/EP serving groups** with prefill/decode disaggregation. The simulator must predict the consequences of capacity changes: routing, rank synchronization, scheduling, queueing, KV occupancy/preemption, transfers, latency, and SLO-compliant goodput.

The feasibility verdict remains: **feasible for a bounded small-GPU MoE/EP domain; large Wide-EP fidelity is unestablished without additional modeling and target-relevant evidence.** Technical extensibility has stronger evidence than physical accuracy. Feature completion is not a substitute for causal validation.

A limited trustworthy environment means that a specific, recorded stack and workload/action envelope has passed static and held-out intervention tests within predeclared decision-relevant budgets. Its claim must name model, versions, hardware/fabric, group widths/counts, request distributions, routing, cache state, supported actions, and uncertainty. It must reject or label extrapolation outside that envelope.

## Scope and non-goals

Initial scope:

- Select a representable MoE P/D stack and reproduce fixed-topology behavior.
- Measure and calibrate one eligible decode group.
- Preinitialize P, D1, D2; keep D2 loaded but ineligible; activate the entire group at a prescribed time.
- Predict held-out paired GPU control/treatment results without fitting to treatment data.
- Compare BLIS against a simpler state-dependent P/D capacity model using the same information.

Conditional later scope: dynamic group construction, cold startup, draining, runtime policies, optional real controllers, and target-scale validation.

Initial non-goals: production threshold recommendations; unconditional DP2-to-DP16 extrapolation; individual expert/rank scaling; changing EP degree as a capacity action; instant backlog/KV migration; telemetry replay presented as a counterfactual; claims of savings when both arms allocate the same warm GPUs; building Kind integration before inference evidence warrants it.

## Evidence inherited from the feasibility study

Read the claim boundaries in [E-SRC-001 through E-SRC-016](EVIDENCE.md#source-inspection-register) before changing the design:

1. Current BLIS is not one uniform feature set. Compatibility versions 0.29/0.31 and the new 0.32 core take different runtime paths. The inspected static P/D+DP fixture is **0.29, TP4×DP2 with EP enabled**, not the proposed TP1/DP2/EP2 pilot. Core 0.32 refuses P/D and external DP routing. The guide uses 0.30; the inspected selector does not list it.
2. DP autoscaling is refused; the live actuator creates/drains individual instances and does not install complete DP/P-D membership. Removing the guard alone is unsafe.
3. In compatibility P/D, ranks are separate routing endpoints. `all(EndpointRanks)` covers a singleton there, not the complete group. An explicit all-group-ranks readiness/eligibility barrier is required.
4. Placement inventory and step pricing are not fully coupled. A new physical placement does not automatically change collective timing.
5. Cross-node DeepEP falls back to generic collective pricing; NIXL handoff timing has unresolved approximations. Expert skew is assumed even unless supplied.
6. Published GPU comparisons describe an older build and partial-provenance anchors. They do not establish a held-out whole-group intervention or current target fidelity.

Reconfirm these findings under M0-001 at the selected immutable revisions; do not assume they persist or have disappeared on future main.

### M0-001 current result

See the [current backend matrix](EVIDENCE.md#m0-backend-matrix) and E-M0-001 through E-M0-006. Fresh main is BLIS `5281fc964fb6053af40ffea24ddb3307374f1943`, shipping blis-vllm v0.32.0 at `99d3fd73d0814bfcb54ff263d7f79accbaccba2e`. Scenario 0.29/0.31 use the compatibility factory; scenario 0.32 uses the core factory. Both already use the shared host engine contract. Core still rejects P/D and external DP, even though its separate DP/NIXL components pass CPU tests.

The proposed software starting path is compatibility, anchored in the executed 0.29 TP4×DP2/EP 1P1D fixture. The 0.31 P/D replay test is DP1 and checks offload equivalence, not DP2 completion/conservation. Neither is the desired TP1/DP2/EP2 pilot or a demonstrated static 1P2D deployment. The 0.29 fixture's decode pool holds two TP4 ranks: a second DP2 group needs a correctly sized resource scenario, not just another replica flag. No scenario was changed here.

The current guide at llm-d `abffd56119e27c412be15a0e8ae34bd7b25eb322` still specifies vLLM 0.30; domain acceptance remains unresolved. A software control is not a selected GPU stack. M0-001 is VALIDATED only as this preflight after independent source/test/log and final record review. Its historical stop was followed by explicit user approval of M0-002 only.

### M0-002 current result

The proposed first physical pair is **original Qwen3-30B-A3B BF16 + real vLLM 0.31 + BLIS compatibility engine 0.31**, retaining the executed 0.29 fixture as a separate regression control. See [E-M2-001 through E-M2-007](EVIDENCE.md#m0-002--model-hardware-and-memory-feasibility), including the model/topology/version matrices, source paths, worksheet and qualification checklist. Package v0.32.0 contains this compatibility selector; it does not mean selecting core 0.32.

P,D1,D2 each use TP1/PP1/DP2/EP2 and two devices. D groups are independent, identical DP worlds; D2 stays loaded/excluded initially and allocated in both arms. Exact BF16 weight floor is 29.87051 GiB/GPU. Proposed 16-GiB KV gives 174,752 token slots/rank at block 16 (21 full8K residents); max sequences 32 is a scheduler cap, not a queue or full-length-residency guarantee. With explicit intra-node DeepEP HT, graphs must be NONE and its 1-GiB buffer is counted. An illustrative .85×79.1895752-GiB reference budget leaves 20.44063 GiB for all other residuals, but that residual and actual capacity are unmeasured. Manual KV sizing does not make .85 an enforced runtime total cap.

The user confirmed **GPU availability/topology is not yet known**. Three on-node EP2 pairs on separate hosts are a faithful equal-shape six-device BLIS proposal with inter-node KV; it is not a universal minimum host count. A single six-GPU host preserves real MoE/EP but current BLIS P/D pools cannot share its physical node. Packed-D two-host inventories are possible with different NIC contention/resource accounting. No weight-only or source-only declaration of simultaneous runtime fit is made.

Compatibility refuses an explicit `kv_cache_memory_bytes` scenario setting. The 16-GiB figure is a planning minimum; prefer auto sizing initially and reconcile real/kernel usable blocks under later approved work, with a bounded sizing adapter if required.

No new simulator/real-vLLM test or GPU experiment ran. Exact .31 Qwen DP2 P/D/1P2D, real KV transfer, six-rank concurrent residency, endpoint identities/exclusion and peak headroom require the future E-M2-006 functional qualification before calibration. Missing EP2 DeepEP measurements currently trigger generic pricing, so source representation supplies no timing-fidelity claim. All architecture decisions remain PROPOSED; M0-002 is VALIDATED for this bounded research only. At that stop M0-003 was prerequisite-ready but unapproved; its later approval/result follows below.

### M0-003 current result

M0-003 was subsequently approved on 2026-10-31. Its proposed contracts are [E-M3-001 through E-M3-006](EVIDENCE.md#m0-003-contracts): canonical group/incarnation→rank→endpoint identity, separated readiness/discovery/admission epochs, source-backed P/D state-machine comparison, exact metric equivalence matrix, warm invariants, topology sensitivity, future implementation inventory and CPU/review evidence.

P,D1,D2 remain three independent DP2/EP2 worlds. A supervisor spanning both local ranks can provide all-local health, but EPP ReadyPod expansion and revision role coverage are not a complete serving-group admission protocol. BLIS P/D EndpointRanks is singleton and IsRoutable also protects existing transfers; add new-admission eligibility separately. Activation changes complete candidate membership for new requests; old requests, P/D bindings, KV, queues and reservations stay assigned. Real distributed EPP adoption needs one authority or an explicit acknowledgment fence and measured epoch timing.

Real .31 waiting_by_reason has capacity/deferred gauges; current compatibility exposes only total waiting. Running populations and KV denominator/reservations also need alignment. EPP inflight request assignments, estimated tokens, pending engine steps and NIXL handle samples are different units. Keep client-parent outcomes separate from child stages/attempts; native request_success includes error/abort, and HTTP200 can precede an SSE error. Published/fetched metrics carry lag; virtual metrics HTTP has no physical transport delay. These are explicit fidelity gaps, not validated aliases.

The initial proposed state-machine domain is FCFS with fail-on-load-error, no recompute fallback or unmodeled HTTP retries. Real producer lease/heartbeat/notify and safe abort-drain behavior are not fully represented by compatibility. Five existing CPU checks validate binding/conservation/TTFT/reservation subsets, not atomic activation or actual NIXL/GPU behavior. M0-003 is VALIDATED for the bounded source/contract definition and documented CPU evidence, without implying GPU/state-machine equivalence.

**Topology remains unselected.** The earlier preference for separate hosts based on existing BLIS support is withdrawn. Choose among A(one host), B(three hosts) and C(colocated D groups on a second host) from available hardware and the research bottleneck; then extend/qualify representation as needed. E-M3-005 separates intra-group EP and inter-group KV flows and inventories required work. Enough source information exists for a separately approved M0-004 conditional domain-selection discussion; G0 acceptance still requires exact artifacts, scoped gaps, hardware/observation decisions and human approval. At the M0-003 stop, M0-004 remained unapproved; its later research approval and conditional proposal are recorded below.

## Proposed architecture

All choices in this section are proposals; see [DECISIONS.md](DECISIONS.md).

<a id="fd-001"></a>

### FD-001 — M0-004 conditional fidelity-domain proposal

**Disposition: conditionally selected research direction, PROPOSED for human approval; not a runnable accepted stack and not G0.** E-M4-001 through E-M4-003 reconcile the three preflights. M0-004 execution permission covers preparation of this packet, not acceptance of these choices or implementation.

| Dimension | Proposed initial domain / required boundary |
|---|---|
| Model/geometry | Original `Qwen/Qwen3-30B-A3B@ad44e777bcd18fa416d9da3bd8f70d33ebb85d39`, BF16; 48 layers,128 experts/top8, no shared experts, GQA4 KV heads×128. No substitution with2507/MLA/dense model |
| Engine pair | Real vLLM 0.31.0 source `db9527a46873454610df6dbedf79a36d6bf1a7f6`; BLIS scenario `engine_version: "0.31.0"`, compatibility family. B/V/K immutable bases remain E-M3-001. Keep0.29 TP4×DP2/GB200 fixture as regression control only; no guide0.30 or core0.32 parity claim |
| Logical resources | P,D1,D2 independently TP1/PP1/DP2/EP2; two GPUs/group, six charged in both arms, D1/D2 identical. EP overlaps DP; never merge D groups into DP4. Each EP2 pair stays within one host in this domain |
| Physical layout | H10080GB-class candidate, actual SKU/topology/access unconfirmed. A(one host), B(three hosts), C(P host plus colocated D1/D2 host) remain conditional. Choose by available hardware and identifiable bottleneck, then represent/measure locality and shared links. No choice because present BLIS placement is easier; PCIe is not silently treated as SXM |
| Scheduler and cache | FCFS; synchronous DP group participation; TP/PP/PCP/DCP all1 except DP2/EP2. BF16 KV, block16, chunked prefill; initial max_model_len 8192, max_num_batched_tokens 2048, max_num_seqs 32/rank; same D settings. APC, quantization, offload, speculation and EPLB/redundant experts off. Final effective flags/config bytes require a frozen manifest |
| Memory | Weight floor29.87051 GiB/rank; planned KV≥16GiB is a feasibility target, not an override or fit proof. Start with auto sizing at proposed utilization.85; capture actual free/usable/reserved blocks and peaks. Compatibility refuses explicit kv_cache_memory_bytes; add a dedicated measured-capacity input only under approved scope, never compensate with unrelated latency coefficients |
| Communication | Explicit DeepEP high-throughput for intra-group EP; graphs NONE at DP2. Real NixlConnector READ for P→D, same model/dtype/block/cache layout everywhere. Explicit modeled P/D transfer contention when shared handoffs overlap; H100 EP2 coefficients and topology-specific transfer data still missing. Generic fallback pricing is labeled uncalibrated |
| Normal KV lifecycle | Bind P/D before dispatch; D owns destination reservations, P owns exported/pinned source KV until ordinary notify/release. Preserve producer request/engine/address metadata, normal lease/heartbeat and block-pressure effects. Missing source-pin semantics must be implemented or quantitatively bounded before fidelity acceptance; successful-load timing alone is insufficient |
| Routing authority | **One real EPP process/authority incarnation**, no HA or uncontrolled bypass clients. Propose real EPP+NIXLv2 sidecar and embedded EPP from the same reviewed F-derived source, F base `3ee50d490cd99a5c7c1046b2171f4602e4c133b2`; Real versus hosted runtime. Upstream R is an audited alternative, not a matching deployed artifact. Common source does not itself prove parity |
| Initial routing behavior | Always P/D, external rank endpoints, fixed per-role cyclic choice over canonical eligible IDs with independent P/D cursors. No metric-driven scaling, prefix affinity, load-sensitive admission or cross-revision rollout in the first recipe. This deterministic recipe and any needed shared picker adaptation are proposed work, not an existing qualified configuration. Test real/hosted order independence and full rank coverage |
| New-admission gate | Immutable complete-group eligibility epoch captured once at request-binding entry. Initially eligible P+D1, D2 loaded/ready but excluded. Commit enabling both D2 ranks only after complete identity/readiness/discovery; acknowledgment includes authority incarnation, epoch and membership digest. Per-request selection must apply the captured epoch even with stale candidate caches; incomplete D2 candidates fail closed for the whole group |
| Failure/retry exclusions | Load failure policy fail; HTTP prefill retries disabled (pin exact flag/config), no recompute fallback, transfer retargeting, priority admission, migration, cold startup or draining in performance claim. Failures/aborts/SSE errors are still recorded and functionally checked; their timing/repair is not modeled as a supported performance path. Lease expiry/unexpected fallback makes a run nonconforming under preregistered rules, never a quietly discarded request |
| Claim envelope | M1 validates one-eligible-D static mechanisms with real D2 resident/excluded. M2a adds simulator activation; M3 assesses fresh paired intervention holdouts. No wide-EP extrapolation, lifecycle/allocation-saving or policy-ranking claim. Incidental D2 background/shared-resource effects must be measured/bounded, not assumed absent |

The real gate is a bounded addition to the selected EPP boundary, not an assumption that ReadyPod, `active-ports`, a selector update or existing revision screening already provides the contract. Proposed minimal composition uses a single group-admission screener, role-preserving profile filtering and a fixed picker. No other per-rank request screener/admission filter is allowed without reviewing composed completeness: existing Director intersects screeners that each see the original set, so putting a group screener “last” is insufficient. If that restricted composition cannot be enforced, a final composed-set group check needs a new scope review. Choosing one endpoint after complete-group eligibility is normal scheduling, not partial group activation.

One EPP replica removes distributed acknowledgment complexity, but does not remove its own caches, sidecar forwarding, retry behavior or Real/hosted ordering differences. The manual control/status adapter and membership proof are part of the M1-007 preparation/qualification task. A command receipt is not an activation acknowledgment. Record intent, effective epoch commit, decision and first dispatch/completion times. A request already bound to D1 keeps its target/reservations even if prefill or handoff crosses activation. No group lifecycle framework, operator or autoscaling controller is part of this increment.

### Manifest closure and G0 ordering

Two manifest stages avoid requiring a future build before authorizing its implementation:

1. **G0 input/design manifest:** immutable model/B/V/K/F baseline sources, dependency/build-base digests, exact real-vLLM base image digest and provenance, intended hardware/topology, baseline effective configuration and approved patch/build scope; M0-005 preregistration and explicit human decisions. Missing required inputs block G0. A tag/latest or audit-only source is not an accepted image pin.
2. **Derived qualification/run manifest:** reviewed resulting B′/V′/K′/F′ commits or content digests, build provenance, real EPP/sidecar/model-server image digests and exact effective configs/seeds/collector schema. Freeze these before CPU qualification results are claimed and before any GPU qualification/collection. All peers use compatible versions and NIXL hash/geometry. Changed relevant outputs invalidate qualification; architectural/scope changes return to approval. No experiment uses an unpinned artifact.

Still missing: actual GPU access/SKU/device/fabric mapping; official/custom real-vLLM image digest tied to0.31.0; driver/CUDA, attention kernel/cache format, DeepEP, NIXL/UCX/NCCL versions and build inputs; derived F gate/picker/control/sidecar outputs and image digests; real/embedded plugin composition/profile/config hashes; ports, group IDs/incarnations and NIXL advertised addresses; exact KV capacities; collector/schema/poll/cache/clock configuration; workload/tokenizer/seed manifest. Measured capacities are qualification outputs, not fabricated G0 fit evidence.

**M0-004** supplies conditional domain review, blockers and this brief. Its existing acceptance still requires human review/approval and manifest closure; packet delivery does not satisfy them. **M0-005** preregisters estimands, Q/calibration/holdout partitions, SLOs, precision/error budgets, invalid-run rules and stop criteria before tuning. **Final G0** explicitly accepts the input/design manifest, M0-004 choices/brief and M0-005 protocol and authorizes only named bounded work. G0 is not source-only GPU qualification. M1-007 runtime success is a later prerequisite to M1-003, never a prerequisite to the gate authorizing its preparation. No G0 pass, M0-005 execution or M1 permission is recorded here.

<a id="m1-bounded-brief"></a>

### Proposed bounded M1 implementation brief — not execution approval

**Active entry rule:** approved FD-001 facets, completed M0-005 preregistration, accepted G0 inputs/scope, independent review and explicit implementation permission. **CP-001 exception was explicitly approved and is now closed:** only the file-bounded M1-001 CPU construction facet was authorized and externally accepted. Full G0 remains pending; that approval did not authorize M1-002, M1-007 or any data collection. GPU actions need their own current authorization. Freeze derived artifacts before using their qualification evidence. Original task IDs stay stable; the new real prerequisite is M1-007, not a renumbering of historical M1 work.

| Work item | Bounded deliverable / acceptance |
|---|---|
| M1-001 static fixture | Exact .31 compatibility Qwen TP1/PP1/DP2/EP2 P+D1 construction, canonical group/rank ledger, KV-capacity input/provenance, inert reserved D2 boundary and .29 control. Six-file scope below. This delivers software/configuration logic, not a qualified P+D1+D2 physical model |
| M1-002 raw classifier, normal KV and observations | Capture real and simulated per-request scheduler populations/status/reason sets at the same snapshot: total=capacity+deferred, running versus scheduled batch, usable/free/reserved KV, preemptions, P/D phase/lease/notify/transfer state and causal timestamps. Implement the minimum faithful compat classifier/state changes needed for this selected domain, not fabricated reason gauges. Add all-rank canonical identity/dedup, raw event/publication/fetch times, client terminal/SSE accounting and existing EPP-input visibility; CPU classification/schema/phase tests required |
| Normal-path mechanics — M1-002 owns implementation | Required P pin→notify→release and D reserve→load→run state/pressure are implemented or repaired in M1-002 and verified there with CPU state/ownership tests; M1-007 verifies real GPU function, M1-003 captures overhead/physical data. M1-001 supplies KV input and fixture only; it cannot claim these gaps closed. Broad rewrites return to approval |
| M1-007 CPU preparation | Implement/configure the real single-authority group gate/manual commit/status acknowledgment in the existing F extension boundary; fixed role-scoped routing; real/hosted parity tests for both profile orders, caches, missing member/incarnation and forbidden extra screeners. Normal F picker shared-counter/order behavior must not silently substitute for independent role cursors. EPP inflight request/token gauges remain observations, not routing/scaling criteria in the first recipe |
| M1-007 GPU functional qualification | On separately approved hardware, qualify all-six-rank residency/EP, real remote KV, exclusion/no-request deltas on both D2 ranks, whole-group admission, each eligible rank serving, D1 binding/reservation preservation across commit, and safe error/accounting behavior. Counterbaseline after warmup; retain complete traces. Failed gate blocks M1-003; no claim of capacity benefit or timed simulator fidelity |
| M1-003 collection | Only after M1-007 passes for the frozen manifest: collect designated one-eligible-D training/static holdouts with all groups resident, real classifier/transfer/clock/overhead evidence and raw outcomes. Real collector preparation can proceed independently of unrelated simulator coding; it cannot bypass gate qualification |
| M1-004/005/006 | Fit BLIS and simpler baseline only on allowed training data, freeze, then independent static G1 scoring. Missing raw capacity/deferred semantics or material unmodeled P pin/transfer/placement behavior blocks physical-fidelity acceptance. No M5 policy or M2a/M3 intervention implementation is included |

For the gate, test the composed admitted set before rank selection. A correct registry that is bypassed by stale caches, another filter or the sidecar still fails. Profile names are sorted only in F Hosted mode today, and existing max-score tie rotation uses a shared counter; role-scoped deterministic routing needs a verified order-independent composition or a bounded shared adapter, not an assertion that equal source means equal decisions. No plugin or source was modified in this review.

**Transfer-pair coverage:** independent role cursors are not a proof of cross-rank transfer coverage: P0/P1 and D0/D1 starting together can exercise only matching pairs. Preregister Q-FUNCTIONAL variants through the same EPP path with pinned initial role offsets (e.g. separate Q runs with P offset 0 versus 1 and the same D order) to exercise every required P-rank→D-rank pair, including both D groups. Record the actual pair matrix; no direct-HTTP bypass substitutes for authority qualification. Q variant configs/authority incarnations are frozen with the qualification plan; reset the production/calibration/intervention recipe to its declared fixed state afterward. Never tune that recipe from incidental Q performance.

**Out of scope:** core0.32 P/D integration, dynamic group construction/draining, migration, additional routing policies, controllers/Kind, HA EPP, generalized lifecycle/fabric frameworks, production thresholds and target-wide validation. Preserve existing tests and data; add falsifiable semantic tests for actual changes. The previous3–6week M1 estimate is superseded as an unaccepted planning estimate by the effort ledger below; hardware waiting and qualification failures remain additional calendar risk.

<a id="cpu-construction-files"></a>

### CP-001 M1-001 file boundary — historical revision8 proposal, now closed

**Current disposition (2026-11-02):** the owner subsequently approved this exact bounded lane and accepts its result as VALIDATED CPU logical fixture only. Five of the six allowed files changed; `cmd/engine_driver_build.go` was unnecessary and remains unchanged. The proposal text below records the historical contract, not a new permission or a currently unapproved CP-001. Actual checkout `/Users/ayberk/inference-sim`, branch `cp-001-m1-001`, base/HEAD `5281fc964fb6053af40ffea24ddb3307374f1943`. See [closure/test/hash record](artifacts/cp001-close-cp002-assessment-20261102/CP001_CLOSURE.md) and E-M1-001 for acceptance qualifications, including the recognized-basename and cross-binary replay limits. No code edits occur in this documentation closure.

**Owning repository:** `inference-sim/inference-sim`, immutable B base `5281fc964fb6053af40ffea24ddb3307374f1943`; dependency V `99d3fd73d0814bfcb54ff263d7f79accbaccba2e`, K `726f64b8327fcdff932c51cd84053b13141ed997`, schemas v0.8.0 and existing module locks. The local `/Users/ayberk/llm-d` checkout owns these research records, not the BLIS production sources. `/private/tmp/blis-m0-001-20261030` copies are read-only audit inputs; an actual future editing checkout/path and content state must be identified and approved before edits. No checkout/ref operation is authorized now.

**Historical exhaustive six-file writable allowlist approved for CP-001:**

| File | Allowed change |
|---|---|
| `testdata/scenarios/qwen3-30b-a3b-h100-1p1d-dp2-v031.yaml` (new) | Compatibility .31 Qwen TP1/PP1/DP2/EP2 P+D1 fixture; explicit max length/engine settings, synthetic placement and uncalibrated coefficient provenance |
| `cmd/testdata/wide-ep-blis/fd001-cpu-inputs.json` (new) | Versioned group/rank/resource ledger and per-rank usable-KV input/provenance; four active rank endpoints plus two reserved D2 identities/devices. Example capacities labeled SYNTHETIC_UNMEASURED |
| `cmd/wide_ep_blis_fixture.go` (new) | Narrow fixture input validation/adapter to existing pool config; no new CLI or general lifecycle/schema framework |
| `cmd/wide_ep_blis_fixture_test.go` (new) | Logical configuration, identity, capacity/refusal and reproducibility tests plus use of existing regression helpers |
| `cmd/engine_build.go` (existing) | Only local configuration/provenance plumbing through `poolOverrides.TotalKVBlocks`, `resolvePoolConfig`/existing constructors; no scheduling/transfer/event behavior change |
| `cmd/engine_driver_build.go` (existing) | Only required fixture configuration/identity wiring; keep version selectors and execution semantics unchanged. If unnecessary, leave untouched |

All other files are outside this proposed lane, including `go.mod`, `go.sum`, schemas, blis-vllm, latency kernel, EPP, real-vLLM and `sim/cluster` production files. Existing .29 control `testdata/scenarios/minimax-m2.5-gb200-1p1d-dp2.yaml` and `cmd/kernel_pd_dp_test.go` are read-only regression inputs. Control geometry TP4×DP2/GB200 does not qualify Qwen TP1×DP2/H100. No dependency update or model catalogue enrichment is included.

**KV interface contract:** identify model/cache dtype/block geometry, pool/group/rank, usable blocks and provenance/source hash; reject missing or nonpositive active-rank capacities/ambiguous units, inconsistent geometry, silent fallback and DP-total multiplication. Within each active DP2 group this first fixture requires equal per-rank capacities because the existing pool constructor accepts one per-rank TotalKVBlocks. Preserve every supplied rank value; unequal values must fail clearly, not be silently averaged/minimized. If real qualification later finds unequal capacities, M1-002 needs a separately reviewed extension before fidelity use. No claim that CPU numbers are measured, no misuse of the refused `kv_cache_memory_bytes` route. Replay/build must use the same explicit input/hash; if preserving that provenance requires an unlisted file or trace/schema change, stop for amendment.

**Original logical acceptance contract (historical; disposition in E-M1-001):** .31 compatibility selector with no .32 fallback; Qwen geometry/max-length/TP/PP/DP/EP settings exact; two P and two D1 rank endpoints, six reserved GPU identities, D2 never constructed/dispatched; capacities conserve per rank/group and malformed/unsupported inputs refuse; repeated seeded construction/replay with the same input hashes preserves identity/accounting; existing .29 P/D/DP regression remains passing under pinned dependencies. Observe the source's actual rank/engine mapping, not a fixture label pretending to be a real endpoint. Existing hold/reservation tests are regression controls only; passing them cannot establish real normal notify parity or raw reason semantics. D2 is an **inert resource ledger entry**, not a loaded simulator serving group or activation implementation.

**Stop conditions:** any write outside the six files; need for classifier, source-hold/notify, D-reservation mechanics, heterogeneous-KV support, core integration, new dependency/schema/CLI, real routing or placement pricing changes; unsupported Qwen geometry/coefficient path; unpreserved input/replay provenance; or projected effort beyond **P5 engineering days/40 engineer-hours** including logical review/tests. Stop, retain work and report a revised scope; do not suppress assertions, normalize unsupported inputs or extend the lane automatically. Proposed expected effort3–5days, not a promise of completion. CP-001 does not authorize GPU residency, fitting, calibration or performance claims.

### M1-002 assessment and proposed CP-002 sequence — historical revision9

[Source-gap matrix and bounded proposal](M1-002_SOURCE_GAPS.md) supersede any interpretation that normal holds/reservations are wholly absent. Both are already implemented and enabled on the selected CLI path. Genuine gaps include owner-aware capacity/deferred populations (in-flight pulls are absent from current compat Waiting), correlated raw observations and independent P-free/D-ready timing. Core .32 support is not compat .31 support. The internal rank balancer is inactive for selected P/D rank endpoints; do not fix it as the first domain issue.

**Proposed first increment CP-002, not approved:** qualify existing .31 normal KV ownership/pressure and the current timing boundary using only new `cmd/wide_ep_blis_ownership_test.go`, existing `sim/cluster/pd_kv_hold_test.go`, `sim/cluster/pd_decode_kv_wait_test.go` in the BLIS checkout; maximum16 engineer-hours including tests/review. No production/source-dependency edits or modifications to the five validated CP-001 files. Stop if a required observation or failing contract needs production changes. Separately review native classifier/phase snapshot, host/trace propagation and real collector lanes afterward; timing changes require a justified boundary/pricing contract. M1-002 remains TODO for implementation. M1-007 and M2a ownership is unchanged. This assessment authorizes none of those increments.

### M1 implementation and verification ownership — authoritative mapping

| Mechanism | Implementation owner / exact responsibility | Verification owner / evidence boundary |
|---|---|---|
| Raw capacity/deferred classifier | M1-002: same-snapshot source populations/reasons in the selected real .31 collector and compat engine/adapter; implement any missing logic faithfully, not alias total wait | M1-002 CPU population/state-transition fixtures; M1-007 real collection functionality, M1-003 overhead/physical observations; G1 requires actual parity |
| Normal P pin→notify→release | M1-002: adapt existing cluster hold/release/lease seams and real observation if needed; identify exact ordinary consumer-notify semantics. M1-001 only declares the unresolved contract | M1-002 CPU conservation, exact release trigger/idempotence and source-pressure tests; M1-007 real KV/notification/binding qualification; M1-003 timing/overlap evidence |
| D reserve→load→run | M1-002: verify existing reservation behavior and implement required normal ownership/pressure corrections, linked to the same parent/transfer | M1-002 CPU reservation/wait/idempotent-load tests; M1-007 actual remote KV/available-block checks; M1-003 physical trajectories |
| Measured-KV input interface | M1-001: versioned explicit per-rank input/validation and pool configuration adapter; M1-002: capture actual usable/free/reserved counts and feed that interface with measured provenance | M1-001 synthetic input/config/replay/refusal tests only; M1-002 cross-rank/schema reconciliation; M1-007 measured capacity/workspace headroom before C; M1-003 capacity/accounting fidelity |

M1-002 requires its own approved file/effort lane; this table is ownership, not permission to edit all seams now. M1-001 completion means bounded fixture logic, not M1-002 mechanisms satisfied. Static physical acceptance/calibration cannot bypass M1-002 or M1-007. Simulator D2 activation remains M2a; real complete-group admission/acknowledgment remains M1-007.

### Revised M1 effort ledger — proposal, no execution commitment

| Work | Engineer-days, planning range |
|---|---:|
| M1-001 bounded fixture | 3–5 (CP-001 hard proposed ceiling5) |
| M1-002 raw classifier/schema/identity/collector | 5–10 |
| M1-002 normal P hold/notify and D reservation parity | 5–10 |
| M1-007 real gate/role picker and CPU parity preparation | 5–10 |
| M1-007 GPU preparation/analysis labor | 2–4; GPU expenditure and access separate |
| M1-003 collection preparation/accounting audit | 3–6; run/wait time separate |
| M1-004/005/006 fitting, baseline and independent static review | 10–15; future scope only |
| Base total | 33–60 engineer-days, roughly7–12 engineer-weeks at5days/week |

Allowing proposed20–30% integration/repair contingency gives approximately **8–16 engineer-weeks** for the full M1 envelope; no staffing parallelism or calendar delivery is promised. Hardware procurement/queueing, extensive unmodeled lease/scheduler behavior, source changes and repeated qualification can exceed this range and force re-estimation. This replaces the historical3–6week estimate; it is not evidence these tasks can be implemented within the range. The separate CP-001 commitment stays≤5days and does not fund the rest.

### Qualification partition and M1/M5 observation ownership

Reserve **Q-FUNCTIONAL** run IDs/workload families/prompts/seeds in M0-005 before any gate exercise. M1-007 may activate D2 to prove functionality and capture causality timestamps; its entire runs are permanently excluded from fitting, static scoring and G3 intervention scoring. Incidental latency/throughput/queue relief cannot tune models, useful-effect/error budgets or workload selection. Qualification may repair functionality/configuration and establish domain/resource/collection settings; record each revision, requalify and freeze before evidentiary collection. If qualification forces preregistration/domain changes, amend/freeze a new protocol before fresh runs; observed data never becomes untouched holdout. All two-eligible-D **performance** outcomes remain held out; Q is a functional-development carve-out, not treatment training. Future causal adoption-duration fitting would need its own declared calibration partition; Q supplies no timing-accuracy credit.

| Layer | Required in M1 | Later M5 responsibility |
|---|---|---|
| Raw truth | Selected .31 waiting/deferred/capacity classification, request identities/status transitions, persistent running versus actual batch, KV reservations/free/usable blocks and transfer/lease outcomes. Match simulator mechanics, not just spelling | Reuse versioned verified semantics; cannot invent a missing classifier or redefine capacity as “extra D capacity helps” |
| Collection/validation | All-six-rank canonical identity, offline dedup and dimensionally correct comparison; source/publication/fetch timestamps, clocks, missingness and measured overhead | Reusable online group aggregation/dedup APIs, publication/poll/scrape/cache delay emulation and stale/missing-data behavior for policy access |
| Existing EPP inputs | Any series/cache/producer behavior already consumed by the chosen M1 real/embedded EPP must be pinned/observed/matched or bounded now. Fixed initial routing avoids new capacity-driven admission, but health/discovery/gate/cache behavior still matters | Expanded capacity/deferred/age metrics exposed to experimental policies; realistic observation delays, group units, policy availability and no raw-state look-ahead |

M1-004 and G1 require the raw semantic/physical checks; M5 cannot be used as a promise to repair them later. If the raw split cannot be captured faithfully, report unsupported/inconclusive and revise the domain before a fidelity claim. Deferred includes non-transfer blocking; total waiting alone cannot recover the split.

```text
exogenous workload + reproducible initial state
                  |
        routing (initially embedded EPP)
                  |
     prefill group(s) -- KV resource/transfer -- decode group(s)
                  |
       scheduler/KV/DP/EP execution model
                  |
 timestamped observations + outcomes + resource ledger
                  |
       validation harness / later policy loop
```

The policy loop must consume only observations available at its decision time. Keep raw state, published state, and policy-visible state separate, including publication, scrape, transport, and controller delays. No look-ahead or reuse of observed treatment completions is allowed.

### Group identity and backend boundary

Propose a `ServingGroup` with immutable model/role/revision/backend/parallelism, group ID, member ranks, endpoint IDs, placement/residency, per-rank initialization, group readiness, eligibility, request bindings, and transfer/reservation ownership.

The compatibility path can represent cluster-level ranks; the new core encapsulates a DP group inside an engine. An adapter must preserve the selected representation without multiplying DP twice. EP spans the applicable DP×TP world; GPU accounting must not multiply DP×EP independently. A second D group keeps per-group parallelism unchanged and has independent KV state.

For the first externally routed DP2 P/D pilot: one group has two rank endpoints. All member endpoints become eligible atomically only when every required rank is initialized/ready. Configuring internal load balancing does not currently change compatibility P/D endpoint behavior; implementing that mode would be separate work.

### Warm intervention and later lifecycle

M2a preconstructs P/D1/D2 and all resources. D2 is loaded and ready but excluded from routing; activation changes eligibility only. Existing D1 requests and preselected P→D transfer targets remain bound. New requests may change batching and pressure; existing queues/KV are not magically redistributed.

Later lifecycle proposal:

```text
Requested → Pending placement → Allocated → Initializing → Ready
          → Eligible → Serving → Draining → Released
```

Serving is observed dispatch/completion, not equivalent to Ready. Partial placement must either roll back or remain explicitly pending; it must never count as complete serving supply. New placements must drive the latency/communication model. Draining requires a group admission cutoff and explicit handling of running/queued requests and P/D transfers; redirect/migration cannot be assumed free or supported.

## Milestones, dependencies, and decision gates

**Critical path: M0-004 review → M0-005 preregistration → explicit G0 → bounded M1 preparation → M1-007 real qualification → M1-003 collection → G1, with simulator M2a leading to G2a; M3 requires both.** CPU design, instrumentation specifications, and test preparation can proceed independently of GPU availability once their own task scope is approved. Physical claims and later investment remain gated.

| Milestone | Smallest reviewable increment / main modules | Required gate evidence | Effort, experienced engineer |
|---|---|---|---|
| M0: stack/domain selection | Version-path matrix, model/hardware fit, endpoint/transfer contract, fixed experiment specification; BLIS `cmd/engine_driver_build.go`, `cmd/engine_build.go`, scenarios | G0: accepted representable domain, exact revisions, unresolved mechanisms and approvals recorded | 0.5–1.5 engineer-weeks |
| M1: static fidelity | Real gate qualification M1-007 before M1-003; raw scheduler/KV/transfer/rank semantics, fixed P/D fixture and bounded calibration; `blis-vllm`, latency kernel, BLIS recorders | G1: independent static workload predictions within predeclared budgets; no unresolved material bottleneck ambiguity | 8–16 engineer-weeks proposed, including integration contingency; see effort ledger |
| M2a: warm group activation | Group identity + readiness/eligibility event; `sim/cluster`, `sim/llmd/gateway.go` | G2a: executed CPU integration/regression evidence for atomic endpoints, bindings, resources, causality and conservation | 1–2 weeks |
| M3: early causal validation | Frozen predictions; paired GPU arms; simpler-model comparison; analysis harness | G3: held-out positive and negative interventions predicted with uncertainty; justified incremental value for BLIS | 1–3 weeks |
| M4: complete-group lifecycle | Group actuator/factory, placement/rollback, initialization/adoption, drain/cancel; cluster/infra/P-D modules | G4: executed lifecycle invariants plus relevant GPU startup/adoption/drain measurements | 3–6 weeks |
| M5: runtime policies | Policy-facing publication/aggregation/delays over verified M1 raw semantics, policy harness/tuning, independent GPU policy comparison | G5: no data leakage, valid action/state envelope, defensible policy ordering/cost accounting | 2–4 weeks |
| M6: optional Kind | Live exposition/DSRS bridge, real controller timing, optional external EPP | G6: control-plane contract/timing validated; no inference-fidelity credit inferred | 3–6 weeks, only if justified |
| M7: expanded/target scale | Target-width DeepEP/DP/NIXL/placement and whole-group tests | G7: target-specific evidence supports each expanded claim | 4–10+ weeks; hardware/unknowns dominate |

These are uncertain planning ranges, not promises. The earlier M0–M3 aggregate6–13weeks and lifecycle/policy10–23weeks are **historical superseded planning estimates**, inconsistent with the newly explicit M1 work. Do not use them as current forecasts. M1 alone is proposed8–16engineer-weeks; M2a/M3 and later phases have separate ranges/gates, and any new aggregate needs scope/resource review. An initial failed feasibility/static check can end the effort earlier. Re-estimate after G0 and G3. If backend integration expands substantially, return to review rather than silently increasing the PoC.

The [tracker](TASKS.md) lists task dependencies and work classes. G1 requires GPU evidence; CPU work on M2a need not wait for unrelated collection, but M3 cannot start before both G1 and G2a. M4+ implementation requires G3 and a new explicit continuation approval. Within M4, placement/lifecycle mechanics may be logically validated with labeled uncalibrated timing; M4-004 then collects calibration data, freezes the model and validates physical timing on separate holdouts. This avoids making physical validation a prerequisite for collecting its own inputs. Higher-level later tasks should be decomposed further only when reached.

### Stop, revise, or continue

- **G0 stop/revise:** no supported memory-fit stack, material version mismatch unbounded, unavailable endpoint/transfer contract, or porting work exceeds the bounded scope.
- **G1 stop/revise:** wrong service curve, KV pressure onset, queue slope, or P/D bottleneck; request-level matching hides missing failures; parameters cannot distinguish competing causes.
- **G2a stop/revise:** partial endpoint activation, changed old request bindings, group/GPU double counting, stale-event or reservation leaks.
- **G3 stop broader development:** wrong intervention direction; predicted drain where GPU backlog grows; false decode benefit in a P/transfer-bound case; prediction error/uncertainty exceeds the decision budget. A failed experiment contrast or inadequate precision is inconclusive, not automatically a simulator failure.
- **G3 prefer simpler model:** it meets the same decision budgets with equal reliability and less maintenance; detailed BLIS state adds no demonstrated decision value.
- **Continue:** evidence meets the specified gate, limitations/operating domain are explicit, external review is recorded, and the next bounded scope is approved.

After a failed holdout, archive the frozen prediction and discrepancy, create a new calibration/model version, and obtain fresh held-out data for the next claim. Do not tune to the failed holdout and relabel it independent validation.

## Measurement and calibration plan

M0-005 fixes SLOs, estimands, budgets and Q-FUNCTIONAL/calibration/static/intervention/policy partitions **before outcome-driven tuning**. M1-007 must qualify the frozen real admission mechanism before M1-003; its incidental performance outcomes never train or score the models. M1-002 defines a collection schema with request/rank/group/role/topology identity, event time, observation availability time, versions and units.

### M0-005 versioned protocol — current draft authority

[PREREGISTRATION.md](PREREGISTRATION.md), `wide-ep-fd001-prereg-v0.3.0`, is the proposed detailed protocol; the unaccepted v0.1.0/revision6 files are preserved with hashes in [SNAPSHOT.json](artifacts/m0-005-final-review-20261031/SNAPSHOT.json). It supersedes earlier illustrative measurement/validation examples below wherever a convention differs; none of these numerical proposals is accepted. It defines fixed intent-relative cohorts, sender-delivery validity separate from inference failure, request-SLO deadlines separate from administrative follow-up, bounded goodput for unresolved outcomes (all offers counted), TTFT/TPOT/queue/KV/outcome/adoption estimands, parameterized engineering margins, joint physical/effect/decision gates, fixed-sample uncertainty and Q/calibration/holdout/policy lineage/seeds.

The initial example is useful gain 20% of a named frozen one-D reference goodput, discrepancy≤half that margin, combined uncertainty≤quarter. Actual SLOs/economic/reliability/physical margins remain pending. The proposed family has 37 run-level scalar claims (including three BLIS-only physics checks); no continuous-trajectory or small-sample distribution-free guarantee is claimed. C-search now uses realized submissions/backlog/terminal conservation and a search-wide risk plan; a C-only reachability/sensitivity screen precedes any claim that I-D can exceed u. The12–40 pair range is a costing scenario, not sufficient precision. A C-only precision rule must choose fixed n within explicit GPU-hour/block/failed-attempt limits before heldouts; if unfunded, do not launch them. The [resource worksheet](RESOURCE_WORKSHEET.md) retains historical conditional cost scenarios but proposes core-first, independently approved Q/C/S/I spending gates; actual billable servers/idle devices/preparation replace six-used-GPU arithmetic for funding. No heldout result-driven extension. Underpowered or boundary-crossing results are inconclusive. Both absolute predictions and effect predictions must pass; exact deltas with wrong levels do not qualify.

The [consolidated G0 decision packet](G0_DECISION_PACKET.md) reconciles M0-004/M0-005 into six owner choice bundles, exact missing pins, construction versus qualification prerequisites and formal G0 criteria. Hardware/image unknowns still block final G0 under the existing rule. CP-001 is the explicit proposed narrow amendment, not an accepted exception or permission; direction-only approval does not authorize CPU work. Physical placement remains conditional, and no actual GPU/causal claim is inferred.

The four schema2/v0.2.0 forms remain unchanged historical drafts; migrate search/reachability/stage-gate fields before a current-protocol freeze. Templates: [protocol approvals](protocol-approval.template.json), [partition registry](partition-registry.template.json), [run manifest](run-manifest.template.json), [prediction freeze](prediction-freeze.template.json). Null approvals, required parameters, corpus/PRNG/pin hashes and artifacts prevent sealing. Shared algorithms do not permit the same family/adjacent trace/revision to cross partitions. Q remains permanently outside performance use; new C-CTRL zero-inference probes may fit idle commit/ack components only, never loaded adoption or two-D capacity behavior.

The active rule still requires full protocol/design/input approval before construction; accepting CP-001 separately would change only the named CPU facet, with separate minimal input closure. For full-domain work freeze protocol/design parameters and input approvals before bounded construction; freeze reviewed derived outputs before qualification; after C, lock actual reference/rates/windows/N/n and all S/I inputs/predictions using C only before outcomes. M0-004 remains IN_PROGRESS and G0 NOT ACCEPTED. The user approved drafting M0-005 despite positive preliminary review, not acceptance of architecture or experiments. This draft does not execute any M1 work.

| Measurement | Granularity / timing requirement | Purpose and available instrumentation |
|---|---|---|
| Offered/send/first-token/token/terminal events | Request; ≤1 ms client timing, monotonic raw timestamps | TTFT, TPOT, demand/client backpressure and complete accounting; streaming benchmark/BLIS observe |
| Capacity/deferred waiting, running, queue age | Rank; event transitions preferred, 10–100 ms snapshots for trajectories | Admission versus transient blocking; vLLM reason gauges exist, but BLIS live EPP adapter lacks them |
| Scheduled tokens/contexts/phases/budgets | Rank/step; microsecond-scale local timestamps | Batch formation, continuous batching and model inputs; scheduler instrumentation |
| KV total/free/allocated, preemption/recovery | Rank/request; event-level | Capacity limits and recomputation; KV/scheduler logs plus metric counters |
| GPU and host step duration | Rank/iteration; local duration resolution around 10 μs or better | Compute, launch and synchronization; CUDA events and short profiling captures |
| Tokens per expert/rank, experts touched, dispatch/GEMM/combine | Selected layer/rank windows | Skew versus communication versus compute; added MoE/DeepEP instrumentation |
| KV bytes/duration/endpoints/concurrency/failure/expiry | Transfer; local high-resolution duration plus request correlation | NIXL floor/rate/contention/backpressure; existing NIXL metrics + correlated traces |
| EPP candidates/choice/inflight/metric freshness | Request + endpoint/rank/group; aim ≤1 ms cross-component alignment | Capacity adoption and routing; EPP instrumentation/configuration |
| Allocation/init/Ready/eligible/first dispatch/completion | Group/rank; ≤1 ms ordering where feasible | Separate lifecycle phases; watches and engine/router events |
| Placement/residency/clocks/power/link traffic | Device/link; counters and manifest | Resource cost and physical bottlenecks; startup logs, DCGM and network counters |

Timestamp resolution is not clock accuracy. Use CUDA/same-host durations for microsecond operations, measure cross-host clock error, and avoid subtracting unsynchronized clocks. Profile selected windows separately and quantify instrumentation overhead. Prometheus at one-second resolution alone cannot identify iteration costs.

Directly measurable parameters include actual usable KV blocks, batch shapes, durations, transfer sizes, allocations and endpoint choices. Fit service-time surfaces, communication floor/rate, host overhead, correlated straggler/skew and startup distributions. Request-level traces alone cannot identify those physical components separately. DP2 cannot identify DP16 tails, algorithm/topology transitions or shared-fabric contention.

### Minimal matrix and data partitions

Use fixed P with one eligible D for fitting. All groups may be physically loaded to match the eventual warm experiment.

| Partition | Initial cells | Identification purpose |
|---|---|---|
| Calibration | Decode-heavy: below knee, near knee, overloaded (3) | Service curve/backlog growth |
| Calibration | Prefill-heavy: below and near P knee (2) | Detect ineffective decode scale-out |
| Calibration | Long-context/KV-pressure case (1) | Allocation/preemption nonlinearities |
| Calibration probes | Representative batches; multiple KV payloads with isolated/concurrent transfers | Separate compute and transfer causes without a broad Cartesian sweep |
| Static holdout | Unseen rates/mixes/seeds, one eligible D | G1 independently checks static predictions |
| Intervention holdout | Sustained unseen demand; short burst; P/transfer-bound case; unseen KV-heavy mix | G3 tests positive benefit, negative control and changed state history |

The first paired positive/negative experiments provide the earliest activation falsifier; the other held-out cases bound the broader G3 claim. A static-two-eligible-group performance diagnostic is holdout data, not fit data; separately preregistered Q-FUNCTIONAL gate probes are development data excluded from every fit/scoring partition. Keep whole traces/workload families in one partition; do not leak adjacent segments across tuning and evaluation. Save workload/token identity because ISL/OSL alone does not identify expert routing. Do not replay baseline per-batch imbalance unchanged into new counterfactual batches.

## Validation contract

Use paired repeated GPU runs with identical exogenous arrivals, initial cache preparation, placement, and activation time τ. Control keeps D2 excluded; treatment makes it eligible for new admissions. Randomize run order. Verify actual send times and preserve all old bindings.

For every observable Y, compare absolute trajectories and the intervention effect:

```text
ΔY_GPU(t) = Y_treatment(t) − Y_control(t)
effect error = ΔY_sim(t) − ΔY_GPU(t)
```

Required outcomes: rank/group queues and backlog slope/area/peak/drain time; waiting reasons; KV occupancy and preemption/recovery; TTFT and request TPOT plus token-interval tails; SLO-compliant goodput; all terminal/unfinished outcomes; P/D/transfer bottleneck transition; routing adoption; marginal capacity. Cold readiness and cost claims are added only after M4 evidence.

Simulation conservation is exact. Physical tolerances must follow the smallest effect that changes the engineering decision, not a generic MAPE threshold. Illustrative budgets for review, **not accepted requirements**:

- If 20% marginal capacity is the smallest useful gain, reserve at most 10 percentage points for effect-prediction error including uncertainty.
- If a 5-point attainment difference matters, reserve at most 2.5 points for prediction error.
- Set absolute latency budgets from the SLO decision margin; a 100 ms budget is inappropriate for a 20 ms decision.
- Keep adoption/drain timing error below half the smallest relevant decision window.
- Aim for 95% interval half-width below half the tolerance. If variance exceeds that, obtain more data or withhold the claim; do not simply loosen the budget.

Report signed and absolute error, per-case distributions, trajectory errors with a nonzero normalization floor, and run-level uncertainty. Do not pool away bad workload classes or evaluate only successful matched requests. Record every offered, accepted, rejected, failed, timed-out, cancelled, completed and unfinished request with defined cohort/window rules. Short runs do not establish p99 accuracy.

A wrong useful/ineffective classification is a decision-relevant failure. Confidence intervals spanning the useful-effect boundary are inconclusive. One scripted transition does not validate policy rankings with different times, repeated transitions or scale-in. Policies require held-out comparisons of their relevant state histories.

## Conditional policy and Kind work

M5 compares fixed-one/fixed-two, EPP inflight, total waiting, capacity waiting, KV pressure, independently measured serving capacity, and temporal/composite baselines. Define rank→group units, per-role versus cross-role decisions, thresholds/windows, hysteresis, cooldown, rate limits, pending supply, warm/cold availability and limits. Pending capacity reduces duplicate future requests but is not current service.

Use distinct physical-calibration, policy-tuning and final-evaluation data. Report SLO violations, goodput, allocated GPU-time, false/missed scale-outs, oscillation, delay, spike response and sustained response. Use Pareto comparisons unless explicit utility weights are chosen. Withhold rankings whose gaps do not exceed measurement and model discrepancy uncertainty.

Warm control/treatment allocate the same GPUs: they cannot demonstrate allocation savings. Cost is the integral of allocated devices over time, including loading/draining and idle warm resources, not eligible endpoint count.

Prefer fast standalone simulation plus embedded EPP initially; use a separate Kind scenario for controller conformance. The existing adapter is in-process virtual HTTP, not an external Prometheus/serving listener. M6 needs a real bridge and starts at 1× wall-clock pacing; accelerating only inference while HPA/Prometheus/EPP remain on wall time changes the experiment. Validate rank/group aggregation, pending **groups** versus pods, HPA stabilization, DSRS ownership and observed/Ready/serving distinctions. Kind success is control-plane evidence only.

## Small-to-large claim boundary

The audited guide uses TP1/DP16 with EP, 16 GPUs/group, 32 for P+D1 and 48 for warm P+D1+D2. A TP1/PP1/DP2 pilot could use six GPUs only if its selected model fits; it may be a different model/fidelity domain.

Transfer event/accounting/group-state implementations cautiously. Recalibrate model/GPU/KV service surfaces. New evidence/modeling is needed for larger-rank stragglers, expert skew, cross-node DeepEP, NIXL/RDMA contention, topology-specific placement and cold start. Production policy thresholds/orderings require target-width full-group intervention and relevant policy evidence. M7 expands claims mechanism by mechanism, never by a blanket DP2-to-DP16 statement.

## Sustainable session protocol

At session start, read applicable repository instructions and the architecture-managed context loader, then this Current State, the selected task, its decisions and evidence only. Do not bulk-load historical research. Verify the selected checkout/revision and dirty state before edits. Select the smallest approved task; if no task is approved, return a review packet and stop before execution.

After meaningful work:

1. Update task status against its acceptance criteria and distinguish partial preparation from acceptance. M1-001 is VALIDATED only for the explicitly accepted CPU fixture. M1-007 records the bounded CPU preparation separately from its physical acceptance. Source-gap research is separate metadata.
2. Add an evidence entry with exact revisions, environment, commands, outcome, artifact paths/digests, scope and limitations. Include failures and nonexecuted checks.
3. Record exact files changed, task IDs, tests run and exit/results, existing commit IDs (or explicitly uncommitted + patch digest), new findings/blockers, pending decisions and next task. Do not create a commit merely to fill this field.
4. Record human approvals with date and a durable reference/quoted scope; change a decision to ACCEPTED only on actual approval. External review is an input, not implicit implementation approval.
5. Update Current State and record revision/date together. Link the session entry below to evidence. Retain previous results and supersede explicitly rather than overwriting history.

### Session record

| Session | Date | Scope/files | Execution/evidence | Decisions/blockers/next |
|---|---|---|---|---|
| S-001 | 2026-10-30 | Planning only: ROADMAP.md, TASKS.md, DECISIONS.md, EVIDENCE.md in this directory | Prior audit carried forward as source-inspection entries; E-DOC-001 integrity checks and E-REV-001 read-only review. Stable task anchors added and M4 logical/physical dependency clarified. No simulator/GPU execution, commit, push or external write | All 34 tasks TODO and nine decisions PROPOSED; execution unapproved. Next: external roadmap review, then approval of M0-001 |
| S-002 | 2026-10-30 | Approved M0-001 only; four records and six text artifacts under artifacts/m0-001-20261030/ | Fresh source audit; 17 selected CPU tests passed, including existing CLI/replay simulations. Combined setup failure retained; exact Go toolchain; all 941/1,514 source files matched archives. E-M0-001 through E-M0-006 and independent final review | M0-001 VALIDATED for bounded CPU preflight. Compatibility/software-control recommendation remains PROPOSED. Stopped; M0-002/later tasks TODO/unapproved; no implementation, GPU, commit, push or PR |
| S-003 | 2026-10-30 | Approved M0-002 only; four records, memory-worksheet.json, calculation-notes.txt and MANIFEST.txt under artifacts/m0-002-20261030/ | Pinned Qwen/.29/.30/.31 source,16-header metadata audit, exact memory/KV arithmetic, topology/version comparison and future qualification plan; E-M2-001 through E-M2-007. No new engine tests/GPU execution. Independent source/arithmetic and final documentation review complete; integrity checks passed | Proposed real .31/compat .31, six allocated H100-class devices; hardware/runtime fit unqualified, all decisions PROPOSED. M0-002 VALIDATED for bounded research; stop for review. M0-003 ready for separate approval, not started |
| S-004 | 2026-10-31 | Approved M0-003 only; four records and artifacts/m0-003-20261031/ test/provenance logs | Fixed source pins including embedded-router SHA; source challenge and 5 existing CPU tests passed, bootstrap failures retained; B941/V1514 files match source archives. E-M3-001 through E-M3-006; BLIS written-contract audit and ROOT integrity checks complete; full independent external packet review pending | Identity/admission/transfer/observations and topology-impact proposals; actual feature/fidelity gaps explicit. M0-003 VALIDATED within its bounded research scope; M0-004 remains TODO/unapproved; stop for external review |
| S-005 | 2026-10-31 | Approved M0-004 documentation/source review only; four records and M0-004 provenance manifest | Reconciled M0-001..003, fresh bounded F hosting/screen/picker inspection and independent design review; added real M1-007 prerequisite, Q separation, raw-M1/policy-M5 ownership, FD-001 and bounded M1 brief. No implementation, engine tests or GPU runs | Packet ready for human review; M0-004 IN_PROGRESS because approval/input pins missing. All 9 ADs PROPOSED; G0 NOT ACCEPTED; no subsequent execution |
| S-006 | 2026-10-31 | Approved M0-005 planning/documentation only; four records, PREREGISTRATION.md, four JSON templates and task provenance manifest | Independent estimand/statistical/partition design audits, NIST method references, reviewed synthetic calculations and document/JSON checks. No engine tests, fitting, implementation or GPU work | Draft v0.1.0 ready for review; actual parameters/pins/statistical signoff pending. M0-004/M0-005 IN_PROGRESS, all 9 ADs PROPOSED, G0 NOT ACCEPTED; stop |
| S-007 | 2026-10-31 | Approved M0-005 final reconciliation only; v0.2.0 protocol/schema2 templates, G0 packet/resource worksheet and four records revision7; pre-review9-file snapshot preserved | ROOT methodological reconciliation, synthetic deadline/resource/precision arithmetic and document/JSON/hash checks. Independent final reviewer attempt hit usage limit; no final signoff, engine/GPU/fitting/implementation | Owner O1–O6 choices, exact input closure and final independent review pending. M0-004/M0-005 IN_PROGRESS; all9 ADs PROPOSED; G0 NOT_ACCEPTED. First post-G0 proposed task M1-001; stop for review |
| S-008 | 2026-11-01 | Independent-review revisions; seven Markdown documents only plus provenance snapshots | Read-only targeted source inspection;10 files match immutable archives. No tests, experiments, fitting, GPU or M1 execution | Search/contrast/ownership and staged core budget reconciled; CP-001 PROPOSED_NOT_APPROVED, full G0 NOT_ACCEPTED, M0-004/M0-005 IN_PROGRESS; owner decisions pending; stop for review |
| S-009 | 2026-11-02 | CP-001 closure and M1-002 read-only source assessment; ROADMAP/TASKS/EVIDENCE revision9, source-gap packet and preservation/evidence artifacts | Reconfirmed B HEAD/branch/five hashes; recorded prior11 passing functions and owner-reported independent external acceptance. No new tests, simulator edits or GPU activity | M1-001 VALIDATED bounded CPU logic only; M1-002 remains TODO, CP-002 three-test-file/16h proposal awaiting external review. All9 ADs PROPOSED; M0-004/M0-005 IN_PROGRESS; G0 NOT_ACCEPTED. Stop |
| S-010 | 2026-11-02 | CP-002-R accepted closure and CP-003 source-only approval preparation; ROADMAP/TASKS/EVIDENCE revision10, CP003_APPROVAL_PACKET.md and preservation/source-verification artifacts | Four B hashes matched accepted evidence; four existing V files/locks match pinned archive; R31 enqueue/receive excerpts refreshed; independent read-only V boundary challenge reconciled. Prior51 PASS functions recorded, no new tests/code edits/GPU/Git or external writes | CP-002-R VALIDATED CPU accounting only; M1-002 IN_PROGRESS; CP-003 PROPOSED and conditional on domain-witness/scope approval plus writable V setup. Full G0 NOT_ACCEPTED, architecture decisions unchanged. Stop for review |
| S-011 | 2026-11-02 | CP-003 externally accepted closure; native KV drain read-only source/targeted CPU investigation and separate repair proposal; ROADMAP/TASKS/EVIDENCE revision11, closure/provenance/raw logs and standalone packet | Durable and temporary V checkouts match accepted six hashes; prior41 PASS/four mutation failures preserved. One existing drain control and four overlay characterization functions pass; desired release invariant intentionally fails on unrepaired source. Independent native/real .31 source traces reconciled; no production edits | CP-003 VALIDATED bounded native CPU API only; M1-002 IN_PROGRESS; drain repair PROPOSED three-file/12h incremental lane. G0 NOT_ACCEPTED, architecture statuses unchanged; no host/GPU/fitting/Git writes; stop for review |
| S-012 | 2026-11-03 | Accepted bounded native drain repair closure, archived evidence and read-only host-linkage proposal | Verified both native source states, eight cumulative changed paths in the repaired tree, locks, archive integrity and identical full-suite failure/skip sets. Durable synchronization blocked by workspace permissions | Native drain repair VALIDATED within native CPU scope. M1-002 IN_PROGRESS. G0 NOT_ACCEPTED. Host linkage remains proposed |
| S-013 | 2026-11-04 | Bounded host linkage closure and remaining M1-002 assessment | Verified retained bundle, accepted source states, exact two-file patch reconstruction and raw test/phase receipts. No simulator execution or source changes | Provisional bounded host CPU PASS. M1-002 IN_PROGRESS. G0 NOT_ACCEPTED. Raw receipt audit proposed |
| S-014 | 2026-11-08 | Documentation reconciliation through 2026-11-07. ROADMAP, TASKS, EVIDENCE and M1-002_REMAINING_GAPS only | Read-only checks of existing source manifests, logs and receipts. [E-M1-011–015](EVIDENCE.md#e-m1-011) record offline render, Hosted intervention, Real transport/bootstrap and native Linux CPU. Broad regression remains PARTIAL | M1-002 and M1-007 IN_PROGRESS, with physical Q unexecuted. G0 NOT_ACCEPTED. Next is owner input and immutable G0/Q manifest closure. No new tests, source changes or execution approval |

Future session template: `Session/date; approved scope/reference; tasks attempted/completed; exact changed files; source commit or uncommitted digest; tests/commands/results; evidence IDs/artifacts; new findings; blockers; decisions/approvals; next task; claim-domain changes.`
