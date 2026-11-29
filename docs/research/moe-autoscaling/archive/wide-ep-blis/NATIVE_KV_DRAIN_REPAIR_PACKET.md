# Native landed-KV drain investigation and repair approval packet

Revision1 · 2026-11-02 · **INVESTIGATION_CONFIRMED / REPAIR_PROPOSED_NOT_APPROVED / NOT_IMPLEMENTED**.

CP-003 is separately VALIDATED within its externally accepted native CPU observation scope. This packet concerns an existing allocation-release defect, not classification design. Current authorization covers documentation, read-only source inspection and targeted CPU reproduction only. M1-002 remains IN_PROGRESS; full G0 and GPU/host integration remain unapproved.

## Finding and source identities

**Confirmed:** draining a successfully landed, not-yet-scheduled remote decode request removes scheduler/contract ownership but leaves its live allocator references. In the32-token/16-token-block fixture, allocator `RequestMap["drained"]` retains blocks `[0,1]`, each RefCount1/InUse=true/not on the free list, after queue, contract registry and transfer owners are empty. This is not merely reusable cached content or another legitimate live owner.

Native V: durable `/Users/ayberk/blis-vllm`, branch `codex/cp003-native-waiting`, HEAD/base `99d3fd73d0814bfcb54ff263d7f79accbaccba2e` plus the six accepted CP-003 hashes in [closure](artifacts/cp003-close-kv-drain-20261102/CP003_CLOSURE.md). All accepted changes remain untouched. B caller inspection: `/Users/ayberk/inference-sim`, base `5281fc964fb6053af40ffea24ddb3307374f1943` with prior accepted local changes; no B tests/edits here. Real source oracle: vLLM .31 `db9527a46873454610df6dbedf79a36d6bf1a7f6`, **source inspection only**.

New evidence root: [artifacts/cp003-close-kv-drain-20261102](artifacts/cp003-close-kv-drain-20261102/). Exact commands are in [COMMANDS.md](artifacts/cp003-close-kv-drain-20261102/COMMANDS.md), outcomes in [RESULTS.json](artifacts/cp003-close-kv-drain-20261102/RESULTS.json), block-level state records in [OBSERVATIONS.json](artifacts/cp003-close-kv-drain-20261102/OBSERVATIONS.json). Full source/overlay/runner and stdout/stderr are retained. No production or existing test assertion was modified: new diagnostics were compiled with Go `-overlay` from `/private/tmp/cp003-kv-drain-investigation-20261102`, with the virtual new test filename absent on disk in the source checkout.

## Ownership lifecycle and root cause

References below describe the verified accepted native tree. Baseline engine/cache files still match the pinned V commit; contract/handoff line numbers include accepted CP-003 changes.

| Transition | Native owner / exact source |
|---|---|
| Remote Add, no allocation | `compat/contract/handoff.go:48–66 addRemote` creates `ho.waiting`; request has remote-wait label but is not in native WaitQ and owns no blocks |
| Pull admission | `handoff.go:70–98 admitRemote` → `compat/engine/remote_kv_admission.go:30–40 AdmitRemoteKV` → `engine.go:1145–1169 ReserveRemoteKV`; GPU prompt blocks enter cache RequestMap with live refs; `ho.pulls` owns the native request; future first-step headroom is separately tracked |
| Successful landing | `handoff.go:119–146 TransferDone` removes the pull, calls RemoteKVLanded, caches received blocks, records `e.reqs`, and EnqueueDecodeSubRequest puts it in WaitQ. No forward batch has run in the minimal reproduction |
| Drain | `compat/contract/contract.go:345 DrainWaiting` calls `compat/engine/engine.go:283–292 DrainWaitQueue`, then removes e.reqs/out/running entries and observation history. Core drain calls only ClearDeferredKV and replaces WaitQ; **it never calls ReleaseKV/ReleaseKVBlocks** |
| Actual release primitive | `compat/engine/engine_queries.go:65 ReleaseKV` delegates to `compat/kv/cache.go:793–823 ReleaseKVBlocks`: remove request allocation bookkeeping, decrement each block ref, return zero-ref blocks to the free list. `cache.go:879 UsedBlocks` is total minus free-list count |
| Cached data versus live refs | `cache.go:894–929 AllocateRemoteKV/CacheRemoteKV` controls hash visibility. Hashes can remain after reference release. Cache-hash presence is not proof that a block must remain in-use |

Thus **ClearDeferredKV is not allocation release**. The exact lost boundary is the native queue-extraction operation; later contract/driver bookkeeping discards the handle normally used to finish/cancel the request. Repeated drain finds no request. Public late Finish also finds neither registry entry nor active pull, so cannot release that orphan. An explicitly retained native pointer can still call the existing release API; that diagnostic control is not normal drain behavior or an installed repair.

## Expected versus observed

These are modeled pool slots, not measured GPU VRAM or memory erasure. "Free" means reusable pool capacity; it does not require dropping cached hashes or reducing device-level reserved memory.

| Stage, sole32-token remote request | Observed allocator / scheduler state |
|---|---|
| Before admission | used0/free64, no RequestMap allocation; ho.waiting1 |
| Pull admitted | used2/free62, blocks0/1 each ref1; inflight headroom1; ho.pulls1 |
| Landed, unadmitted | same two live blocks; WaitQ/e.reqs contain request; inflight headroom0, landed headroom1 |
| After drain | WaitQ/e.reqs/ho pools empty, logical headroom0; RequestMap still owns both blocks, refs1, used2/free62 |
| Repeated drain and public late abort/timeout | no queue entry to remove; same retained allocation |
| Diagnostic existing ReleaseKV call | RequestMap entry disappears, refs0, blocks on free list, used0/free64; cached hashes may remain |

**Desired invariant:** removing the final scheduler/contract owner after completed receive releases that request's live allocation references; unshared blocks become reusable. If another real request shares a block, decrement only the removed request's ref and keep the surviving owner valid. Global UsedBlocks need not be zero when unrelated owners remain.

## CPU reproduction and actual results

Retained CP-003 evidence was inspected first. Fresh execution001 reran only the accepted `TestWaitingClassification_FinishAbortFailureAndDrainCleanup/drain-landed` case unchanged; exit0, existing native retained2-block result reproduced.

Execution002 used the new overlay only; exit0, four characterization functions PASS:

1. `TestKVDrainInvestigation_OwnershipAndCacheResidency`: prefix off/observer off, prefix off/observer on, and prefix on/observer off. All show the same orphan request allocation; two tracked blocks each have ref1, InUse=true, no free-list membership and only the drained ID in RequestMap. No other live registry/transfer owner exists. Manual release control yields ref0/free-list membership with cache residency allowed, and repeated release leaves free counts stable.
2. `...AdjacentTerminalControls`: native failed pull, abort before landing, timeout/cancel before landing, landed abort and landed timeout/cancel all release their allocations and logical headroom in the tested CPU paths. Repeated terminal calls do not double free. This is **native behavior**, not real-NIXL parity.
3. `...DrainScopeAndAccumulation`: in-progress pulls are excluded from DrainWaiting and retain a legitimate transfer owner. Three distinct landed drain cycles leave6 allocated blocks and3 orphan RequestMap entries with empty queue/registry. Ordinary unallocated waiting requests drain without a physical allocation leak.
4. `...CapacityAndUnrelatedOwner`: with3 usable blocks, the leaked2 leave1 free, preventing a later32-token pull. A clean baseline admits it; the existing-release diagnostic control restores admission on the blocked engine. With another running request, its allocation is distinguishable and unchanged while the drained request's blocks remain orphaned.

Execution003 runs `TestKVDrainDesired_ReleaseOnDrain` on **unrepaired production source**; exit1, expected assertion failure: used2, RequestBlocks `[0,1]`, refs1. The desired zero-live-ref assertion was not weakened or suppressed. Characterization passes describe the defect; they are not a repair pass. Complete stdout/stderr and execution environments are in `cpu/command-001..003.json` and corresponding logs; no skipped test or hidden failing attempt.

All six accepted source hashes, module locks and repository instructions remained unchanged. Go1.27.2 darwin/arm64, GOTOOLCHAIN=local, -mod=readonly, pinned caches, GOPROXY/GOSUMDB off. Overlay code calls existing release only as an explicitly labelled control; no production function/body was overlaid or patched.

## Other paths and remaining source risks

| Path | Evidence / assessment |
|---|---|
| Normal landed abort/cancel/timeout | CPU controls PASS; `contract.Finish` → `engine_queries.go:107 Evict` / `engine_events.go:33 CancelOnTimeout` already release KV. Does not explain away drain |
| Failed/inflight pull finish | Native controls release through `handoff.go:152 finishRemote` / TransferDone(false). No native leak in these cases; real asynchronous free timing differs below |
| Repeated drain | Same empty queue does not allocate or free again; distinct drain cycles accumulate live refs |
| Reroute/immediate policies | B `sim/cluster/infra_lifecycle_event.go:193–214 drainImmediate` and `:239–281 drainRedirect` invoke instance drain; driver `sim/engine_driver.go:767–791` forgets IDs assuming no KV. Redirect re-injects requests while source allocation remains, creating misleading source pressure |
| Graceful native wait policy | B `infra_lifecycle_event.go:221–234 drainWait` does not call queue extraction. No static-normal/shutdown drain caller found in the targeted production search. Comments `:156–160` say lifecycle policies are not yet wired to the simulation event loop; tests/manual AgentX paths can exercise them |
| Preempted adapter request | Source-only separate concern: adapter pins survive preemption; core drain does not ReleaseAdapterPin (`engine.go:780–807`). No LoRA failure reproduced here; no universal owner-cleanup claim is permitted |
| Secondary offload lookup | Source-only separate concern: `compat/kv/offload_chain.go:209–217` distinguishes queued/preemption release from terminal lookup cleanup. The remote allocation path bypasses offload lookup (`:221–226`). A plain remote-KV repair cannot promise complete secondary-tier teardown |
| Computed-token map | Preemption removes tracking before requeue (`batch_formation.go:700–720`); source inspection did not establish an additional drain requirement. Do not add unrelated lifecycle cleanup speculatively |

## Pinned real-vLLM .31 comparison

[R31_SOURCE_MAP.json](artifacts/cp003-close-kv-drain-20261102/R31_SOURCE_MAP.json) records exact commit, primary paths, ranges and available blob SHAs. These findings are **source-level only**, not executed vLLM/GPU evidence.

- Real whole-engine graceful drain is different from native selective queue extraction. `EngineCoreProc.pause_scheduler("wait")` pauses new work and completes existing work locally; shutdown can select drain. No equivalent selective waiting-request peer-reroute primitive was established by the targeted inspection. See [core.py:1984–2030](https://github.com/vllm-project/vllm/blob/db9527a46873454610df6dbedf79a36d6bf1a7f6/vllm/v1/engine/core.py#L1984), [core.py:1549–1600](https://github.com/vllm-project/vllm/blob/db9527a46873454610df6dbedf79a36d6bf1a7f6/vllm/v1/engine/core.py#L1549).
- Per-request cancellation removes waiting memberships and follows `_free_request`/`_free_blocks`; absent an outstanding connector/GPU fence it releases request blocks. KV manager/type manager/block pool remove request ownership and decrement refs, permitting cache data to remain on free slots. See [scheduler.py:2585–2727](https://github.com/vllm-project/vllm/blob/db9527a46873454610df6dbedf79a36d6bf1a7f6/vllm/v1/core/sched/scheduler.py#L2585), [kv_cache_manager.py:616–665](https://github.com/vllm-project/vllm/blob/db9527a46873454610df6dbedf79a36d6bf1a7f6/vllm/v1/core/kv_cache_manager.py#L616), [block_pool.py:777–811](https://github.com/vllm-project/vllm/blob/db9527a46873454610df6dbedf79a36d6bf1a7f6/vllm/v1/core/block_pool.py#L777).
- **In-flight receive is a legitimate retention case:** aborting WAITING_FOR_REMOTE_KVS before finished_recving removes scheduling eligibility but delays free; the later completion releases a finished request. Send and GPU-step fences can independently delay release. See [scheduler.py:2637–2770](https://github.com/vllm-project/vllm/blob/db9527a46873454610df6dbedf79a36d6bf1a7f6/vllm/v1/core/sched/scheduler.py#L2637), [scheduler.py:3133–3159](https://github.com/vllm-project/vllm/blob/db9527a46873454610df6dbedf79a36d6bf1a7f6/vllm/v1/core/sched/scheduler.py#L3133).
- NIXL failure also reports receive completion; default ERROR and recompute policies have different transitions. Native immediate pre-landing abort/failure release in the CPU controls is **not** proof of those real fences. See [base_worker.py:2895–2933](https://github.com/vllm-project/vllm/blob/db9527a46873454610df6dbedf79a36d6bf1a7f6/vllm/distributed/kv_transfer/kv_connector/v1/nixl/base_worker.py#L2895), [scheduler.py:3052–3113](https://github.com/vllm-project/vllm/blob/db9527a46873454610df6dbedf79a36d6bf1a7f6/vllm/v1/core/sched/scheduler.py#L3052).

The native reproduction explicitly completes TransferDone successfully and executes no forward batch before drain, so it has a completed modeled receive and no running owner/fence. Leaving orphan refs then conflicts with native documented extraction ownership and the comparable completed-receive/no-fence free semantics. This does **not** prove that native selective reroute implements real graceful drain, nor authorize a blanket immediate-free rule for asynchronous receive/send/GPU work.

## Proposed repair lane — three files, not approved

**Proposed title:** release live request KV references when native queue drain removes a landed holder. **Maximum12 engineer-hours including tests and review**; new budget, no unused CP-003 allowance silently carries forward.

Future entry requires explicit repair approval. **Proposed writable checkout:** the already existing permitted `/private/tmp/cp003-native-waiting-20261102`, branch `codex/cp003-native-waiting`; this session verified its base and six CP-003 hashes match the durable checkout/evidence. Reverify that state and any user changes before future edits; do not recreate it. The durable `/Users/ayberk/blis-vllm` remains read-only under this workspace. No new path, copy or branch mutation is authorized by this packet. Preserve the accepted CP-003 evidence before future changes. No dependencies or host version integration are included.

The three-file allowlist is an **incremental delta from the accepted CP-003 working tree**, not permission to rewrite its already accepted six-file patch. Future review must retain that pre-repair inventory and show only these additional changes; a plain git diff against99d3fd73 also contains earlier CP-003 work and must not be mislabelled as the repair alone.

| Exact future writable path, relative to approved V checkout | Permitted change |
|---|---|
| `compat/engine/engine.go` | In DrainWaitQueue, release each extracted request's live KV via the existing ReleaseKV/ReleaseKVBlocks ownership API while its native request handle still exists, alongside existing deferral cleanup, before discarding WaitQ. No pool resets, counter clamps, forced hash eviction or new allocator |
| `compat/contract/native_kv_drain_test.go` — new | Public Engine/RankView drain regressions using real native cache/ref/free-list observations; controls below. Tests may inspect e.core, but must not bypass contract lifecycle to claim full service cleanup |
| `compat/contract/waiting_classification_test.go` | Narrowly update the pre-repair retention comment and strengthen the drain physical-release expectation for the qualified sole-owner case. Retain observer off/on comparison, untimed availability rules and every unrelated accepted assertion. No classifier logic/API changes |

Only the first file is a proposed production edit. A direct EngineCore unit fixture under `compat/engine` would be a **fourth file requiring amendment**, not hidden inside the public-contract acceptance claim. The three-file lane is the smallest coherent proposal covering the actual public path and existing historical test wording.

The proposed call restores live GPU-pool references for drained items; it does not turn reroute into terminal completion, reset progress/arrival/output, cancel active pulls, free producer holds, change notification timing, release adapter pins or redesign secondary offload ownership. Claim qualification is plain full-attention normal P/D/native ownership first; no general all-resource drain correctness is accepted.

### Required future positive/negative tests

1. Sole32-token landed unadmitted request: two live refs before, returned ID once, RequestMap gone, both refs0/on free list, used2→0/free62→64 after drain. Fails before the repair.
2. Prefix reuse on/off: cache hashes may remain after release; require reusable capacity, not cache eviction. A second identical-prefix request remains able to reuse valid cache content.
3. Shared-prefix live refs: releasing drained owner decrements only its ref; shared block remains live for surviving owner. Use a genuine native cache sharing fixture; no global zero assertion when another owner exists.
4. Unrelated running owner and DP2 rank isolation: only the drained rank/request allocation changes; peer/running/pull/source-held resources remain unchanged. Invoke public rank-view drain, not a fabricated routing policy.
5. Ordinary unallocated queue, repeated empty drain, late finish/release and multiple drain cycles: no negative refs, duplicate free-list links or capacity inflation; all supported live allocations reconcile.
6. Pre-admission and active remote pulls remain outside this queue drain and retain valid owners; no premature write-target free. Normal completion, abort, timeout/cancel and failed-pull existing controls remain passing as native contracts, without claiming real-fence parity.
7. Accepted CP-003 observations off/on, lifetime/refusal/untimed-drain availability, native headroom and deterministic non-interference remain intact. Preserve all41 selected CP-003/regression checks and relevant existing cache-release/refcount tests; execute only after approval and retain complete output/source snapshots/failures.
8. Mutation-check the new release regression by disabling the proposed release and observing failure, restore and rerun. Do not weaken the desired release invariant to reproduce existing residue.

### Invariants and stop conditions

- Extracted requests lose exactly their live allocation refs; no remaining RequestMap entry for those requests. Surviving owners keep valid refs and data.
- Physical allocated+free=usable; free-list membership/count agree; no negative refs, duplicate insertion or logical headroom counted as another allocation. Cached hashes with zero live refs are allowed.
- Repeated drain returns no already extracted request and cannot release it again. Late terminal/release callbacks must not double free. Preserve request identity/order and non-terminal reroute semantics; no invented Completed/Dropped/TimedOut increments.
- Leave ho.waiting/ho.pulls/ho.held and existing transfer bindings outside the drained queue untouched. The repair must not alter scheduling, timing, snapshots or native observer history except accurately reflecting the real allocation release.
- Stop before a fourth file, schema/dependency/host/classifier change, invented timing parameter, physical/GPU fence implementation, state reset/terminalization, adapter/offload teardown or global lifecycle refactor. Stop on unexplained legacy regression, missing valid shared-owner fixture/authority, new double-release or projected12h overrun. Preserve failure and request an exact amendment.

## Blocker disposition and owner decision

| Activity / claim | Disposition |
|---|---|
| CP-003 native observation closure | Not blocked: externally accepted API truthfully reported the native allocation; now VALIDATED only in that scope |
| Static no-drain P+D source/CPU host adapter work | No demonstrated drain blocker if the exact workload/action path never invokes extraction; integration still needs separate approval, immutable changed-V pin and its own evidence |
| Any exercised landed-holder drain/reroute, immediate drain or associated capacity trajectory | **Blocked for correctness/fidelity acceptance until repair and regression qualification** |
| Real-stack GPU functional qualification without this native drain operation | Not inherently blocked by this Go defect; still needs existing GPU/stack/admission permissions and gates |
| Calibration/policy validation involving drain/reroute or abort/failure fence parity | Not acceptable from these results; repair plus domain-specific native/real evidence required |
| Full M1-002/G0/physical Wide-EP acceptance | Unchanged and unapproved; no promotion from this investigation |

Known consequences while the source engine remains alive are capacity loss and delayed admissions, asymmetric per-rank pressure, accumulating orphan ownership and potentially distorted queue/scaling responses. CPU evidence establishes the mechanism; no GPU magnitude or host autoscaling result was measured. Destruction of the entire instance/pool may remove its modeled allocation wholesale; these tests do not prove a cluster-global leak survives such destruction. Broad LoRA/secondary-lookup cleanup and real asynchronous cancellation remain separate source-identified risks.

**Requested owner decision:** approve/amend/reject this narrow three-file/12h live-KV-ref repair and designate its writable checkout. Keep broader drain/adapter/offload/failure-fence semantics explicitly deferred, or request a separately designed scope. No repair is implemented here. Stop for external review.
