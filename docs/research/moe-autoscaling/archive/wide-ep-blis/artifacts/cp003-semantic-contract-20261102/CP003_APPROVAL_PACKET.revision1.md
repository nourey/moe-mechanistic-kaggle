# CP-003 approval packet — native compatibility .31 waiting classification

Revision1 · 2026-11-02 · **PROPOSED_NOT_APPROVED / NOT_IMPLEMENTED / NOT_TESTED**.

This packet is the current proposed scope; it supplements the historical [M1-002 source-gap assessment](M1-002_SOURCE_GAPS.md) and the original `CP003_PROPOSAL.md` retained under `/Users/ayberk/.codex/visualizations/2026/10/29/01a1889a-6f18-73c1-b09b-01f7a2241cbf/cp002-final-review-cp003-proposal-20261102/`. Neither original is rewritten. CP-002-R is now externally accepted and VALIDATED within CPU accounting scope only. M1-002 remains IN_PROGRESS; full G0 is NOT_ACCEPTED. This documentation session authorizes no construction, tests, checkout creation, dependency edits or external writes.

## Decision requested and entry gates

Approve, amend or decline a **native blis-vllm-only**, opt-in raw population/classification facet, with the six files below and a **24 engineer-hour maximum including tests and review**. This implements a bounded .31 interpretation over actual compatibility owners/transitions; it does not expose an already-existing real .31 deferred set. No host publication, collector, trace, EPP, scheduler repair or dependency integration is included.

**No authorized writable blis-vllm checkout has been identified.** `/Users/ayberk/blis-vllm` does not exist at this inspection. The inspected module cache and `/private/tmp/blis-m0-001-20261030` audit copies must remain read-only. Proposed setup, requiring explicit authorization: create a separate local Git development checkout of `inference-sim/blis-vllm` at `/Users/ayberk/blis-vllm`, exact HEAD `99d3fd73d0814bfcb54ff263d7f79accbaccba2e`; verify target absence/user-work preservation, HEAD, branch, applicable instructions and clean tree before editing. No clone, branch or checkout operation is performed or implied approved now. A different path needs an explicit owner designation and equivalent verification.

Implementation entry requires: (1) owner approval of this API/domain/allowlist/effort lane; (2) authorized writable V checkout and verified state; (3) unchanged pinned toolchain/module locks; (4) explicit approval of decision/state phases, persistent deferral and fail-closed domain guards. CP-002-R closure resolves the demonstrated host defect; it is not a fabricated native code dependency or permission to derive classification from host counts. Full G0 remains separate.

## Pins and inspection provenance

| Input | Exact identity / use |
|---|---|
| V | `inference-sim/blis-vllm` v0.32.0, `99d3fd73d0814bfcb54ff263d7f79accbaccba2e`; **compat/** implementation, not .32 core |
| R31 source oracle | `vllm-project/vllm` .31.0, `db9527a46873454610df6dbedf79a36d6bf1a7f6`; scheduler blob `8b188de138a637557a6bb9b6f6487a5c065d3f95` |
| Latency kernel | v0.4.0, `726f64b8327fcdff932c51cd84053b13141ed997`; unchanged |
| Schemas | v0.8.0, `63bca77dd2a98ba51ad6e3f1bcf035a24dadd854`; unchanged |
| Toolchain | V `go.mod` requires Go1.27.2; prior retained environment Go1.27.2 darwin/arm64, GOTOOLCHAIN=local, -mod=readonly |
| Host B | `5281fc964fb6053af40ffea24ddb3307374f1943`, `/Users/ayberk/inference-sim`, branch `cp-001-m1-001`, preserved accepted CP-001/002/002-R working changes; **read-only and outside this allowlist** |

The four existing proposed writable V files and `go.mod`/`go.sum` were compared byte-for-byte to the cached v0.32.0 module ZIP; all match. The two proposed test files are absent. Module origin metadata records the V SHA above; this is source provenance, not an executed modified-library integration test. [INPUT_VERIFICATION.json](artifacts/cp002-r-close-cp003-approval-20261102/INPUT_VERIFICATION.json) records their SHA256 hashes and preserves input records. Existing pinned R31 excerpts are in [REAL_SOURCE_EXCERPTS.json](artifacts/cp001-close-cp002-assessment-20261102/REAL_SOURCE_EXCERPTS.json); fresh immutable-source reads of enqueue/receive promotion are in [R31_SCHEDULER_EXCERPTS.json](artifacts/cp002-r-close-cp003-approval-20261102/R31_SCHEDULER_EXCERPTS.json). No test was run in this preparation.

## Source reconciliation and minimal semantics

Paths below are relative to V unless prefixed R31. R31 references are to [the pinned scheduler](https://github.com/vllm-project/vllm/blob/db9527a46873454610df6dbedf79a36d6bf1a7f6/vllm/v1/core/sched/scheduler.py). Function names and pinned bytes govern where historical proposal line numbers differ.

| Population / boundary | Authoritative source and proposed interpretation |
|---|---|
| Total versus capacity/deferred | R31 `scheduler.py:211–220`, `skip_request:877–883`, `_enqueue_waiting_request:2398–2404`, `get_request_counts:2549–2555`, `make_stats:2859–2898`: total waiting includes both waiting queues; capacity is the complement of persistent deferred membership. **Capacity here is a scheduler classification, not a proof of KV exhaustion**; token/max-sequence budgets and head-of-line limits also leave non-deferred work. V `engine_metrics.go:53–75` uses `WaitQ.Len()+remoteKVWaiting`, omitting admitted pulls; `contract.go:517 Snapshot` is not a complete owner composition. Reuse actual queues/maps; do not relabel either aggregate |
| Remote before allocation | V `handoff.go:47 addRemote` enters `ho.waiting` and already labels the request `StateWaitingForRemoteKVs`. R31 `scheduler.py:1209–1230` can fail allocation before any async admission/status change. Normal pre-admission `ho.waiting` is non-deferred waiting in this bounded mapping, even though its native label matches allocated remote work |
| Remote allocated/in flight | V `handoff.go:67 admitRemote`, `remote_kv_admission.go:28–76` own actual reservation/admission and `ho.pulls`; R31 allocates, marks remote-wait, adds inflight work and calls `skip_request` at `1258–1288`. Insert observation-only deferred membership on the actual admission transition, with no allocator or admission-policy change |
| Landing versus scheduling | V `handoff.go:114 TransferDone` removes the pull, clears inflight headroom, caches/queues on success. R31 `_update_from_kv_xfer_finished:3133–3158` records receive; `_handle_blocked_waiting_request:3099–3113` promotes only when scanned; `1290–1292` discards deferred membership on actual admission. Keep the interpretation's deferred membership for the landed waiter until it enters the native running population; a Queued label or transfer callback alone cannot clear it |
| Running versus scheduled | V `engine.go:697 scheduleBatch`, `:944 scheduledRequests`; `batch_formation.go:200–224` resets token grants and can retain unscheduled running residents. Report persistent `RunningBatch` and positive-token scheduled subset separately; zero-grant residents are not waiting just because they missed this batch |
| Standalone / DP phase | V `contract.go:148 Schedule` runs `ExecuteStep:180`, reads the batch, then `FinishStep:211` and `PublishStep:221`. **ExecuteStep already calls executeBatchStep→advanceBatch** (`engine.go:671–675,918–939`): that standalone gap is post-execute/pre-finish, not a pure pre-forward decision. DP `engine_lockstep.go:30 LockstepSchedule` only schedules; `:38 LockstepFinish` advances/completes. In `dpgroup.go:185/:222`, capture **all ranks' true decision records before any rank finishes**, then per-rank post-finish records. `contract.go:170–174` idle remote admission also requires a transfer-only/no-forward record |
| Resource ownership | Reuse `ReserveRemoteKV`, `FirstDecodeStepBlocks`, `WaitingHolderBlocks`, `InflightPullBlocks`, native KV usable/used/free and actual request blocks. Prompt allocation and logical future-step headroom have distinct units/ownership; headroom is not another allocated pool. P `ho.held` owns completed-source resources, not destination running/waiting requests |
| Cleanup and identities | Observe existing `Finish:407`, `DrainWaiting:319`, `handoff.go:141 finishRemote`, failed transfer cleanup and ordinary terminal outcomes. **DrainWaiting of landed/preempted queue entries must remove observation membership.** Preserve engine ID from `New(id,cfg)` and DP rank namespace; child request and local TransferID are separate fields. Equal numeric transfer IDs on two ranks must remain distinct. Detect overlapping owners/duplicate IDs explicitly; do not repair production duplicate admission in this increment |

## Exact six-file proposed writable allowlist

These are repository-relative paths in the **future authorized V checkout only**. If `/Users/ayberk/blis-vllm` is approved, prepend that exact root. This is not a permit to edit module-cache copies.

| File | Allowed change |
|---|---|
| `compat/engine/engine_metrics.go` | Add read-only raw running/scheduled/queue/KV helpers and runtime-capability consistency checks; reuse existing engine fields/functions; preserve public metrics |
| `compat/contract/contract.go` | Add opt-in raw API/types/state, immutable domain-capability facts captured at `New(id,cfg)`, decision/post-finish epochs and identity, admission reconciliation and finish/drain cleanup |
| `compat/contract/handoff.go` | Observe existing waiting→pull→land and failure/abort cleanup for persistent classification membership; no ownership/timing/scheduler changes |
| `compat/contract/dpgroup.go` | Capture coherent per-rank decision/state records and forward raw queries via RankView; engine/rank identity; no picker, pricing, sync or group-lifecycle changes |
| `compat/engine/waiting_classification_test.go` — new | Raw queue/running/scheduled/KV helpers, consistency/alias/negative controls |
| `compat/contract/waiting_classification_test.go` — new | Actual contract owner transitions, deferred persistence/cleanup, explicit unsupported API behavior, DP2 rank-pair isolation and observation non-interference |

No host B file, `engine.go`, `batch_formation.go`, `config.go`, shared schema, kernel, .32 core, module lock, published metric, trace or real collector is writable. Public `Metrics()`/`Snapshot()` meanings remain unchanged. The shared compatibility constructor does not carry a .31 selector; make this a **named opt-in bounded .31 interpretation**, not a global .29 relabel or a silent version fallback. Later B integration must gate the interpretation to the selected .31 path under its own approved dependency lane.

## Domain guard and raw record contract

Supported proposal: normal successful pull P/D, FCFS scheduling/preemption, plain full-attention KV, prefix reuse disabled, no offload, active LoRA, speculation, structured-output/streaming-input/priority extensions. No new retry/failure/recompute parity. Existing finish/abort/failed-transfer behavior is exercised only for observation cleanup. No D2 activation or real admission qualification.

**Do not weaken the original fail-closed requirement to whatever flags happen to remain in EngineCore.** Core does not preserve the entire construction config. `contract.New(id,cfg)` is inside the allowlist and receives the config; retain only immutable copied capability facts there, including configured unsupported modes. `NewDPGroup` already calls this constructor for each rank. Combine those facts with actual scheduler/cache capabilities and represented request properties. Unknown/opaque/custom implementations that cannot prove the bounded domain return explicit unsupported/unavailable for this API; legacy engines still construct/execute under existing rules. No constructor refusal added merely because the new observation API cannot support a legacy feature. Lower-level engine helpers collect native facts and must not claim full .31 support without this contract-level validation.

**Six-file sufficiency is conditional, not established for an automatically inferred full domain.** Independent source review identified that `ModelConfig` carries MoE geometry, while attention details are hidden behind the latency backend (`model_hardware_config.go:8–14`); not all richer real-request semantics survive the compatibility request conversion. Capturing cfg cannot reconstruct facts it never contained. Proposed owner choice: require a **trusted, immutable domain witness** as an explicit opt-in API input, with architecture/workload provenance and declared exclusions, validated against every capability the native config/runtime does expose. Types, storage and checks remain in allowed `contract.go`/`engine_metrics.go`; no B caller or schema integration is included. Controlled native tests may supply a witness labelled SYNTHETIC_TEST_DOMAIN; they may not imply Qwen/GPU validation. Missing/contradictory witness or unprovable request/capability means unsupported. The witness is caller-supplied evidence, not an introspected native fact or a loophole for silent assumptions. Future host integration must independently establish its truth. **This witness contract also requires explicit owner approval.** If it is not accepted, or exact config/request provenance cannot be retained in these six files, stop for a separate scope amendment before construction; do not silently expand to `engine.go`, model metadata or request/schema files.

Each raw result must include stable engine/rank namespace, child IDs, local transfer IDs where applicable, native owner phase, classification membership, snapshot phase/epoch, observation availability and effective simulated time with units. Distinguish “no snapshot yet”, “unsupported”, “inconsistent” and a valid empty snapshot. Publish no invented scrape/fetch times or public gauge values. Queries return immutable copies and cannot admit, allocate, poll, finish, wake, schedule or change latency/outcomes. Observation capture must not add latency to the simulated clock.

Freeze separate phases: **DP_DECISION** (all ranks after LockstepSchedule, before any advance/finish), **STANDALONE_POST_EXECUTE_PRE_FINISH**, **POST_FINISH**, and **TRANSFER_ONLY**. They are not interchangeable timestamps or equivalent physical measurements. Retain step start/end as distinct fields; standalone progress already advanced to step end must not be labelled observable at step start. Future-effective state is unavailable to an earlier-as-of query even if the host computed/cached it eagerly. Selected DP2 tests must use actual DPGroup decision capture; a standalone pre-finish sample cannot substitute. If exact standalone pre-execute observation is required, stop for an explicit extra-hook amendment rather than split/reorder ExecuteStep or mislabel the sample within these six files.

## CPU acceptance plan — prospective, no execution here

Use native production contract/DPGroup paths and existing `fixedLatency`, `req`, `newGroup` helpers when compatible. Synthetic latency/requests are component stimuli, not the host CLI/Qwen/GPU path. Suggested new names below are the test contract, not claims that tests already exist or pass.

| Required test(s), proposed prefix `TestWaitingClassification_` | Required assertion / negative control |
|---|---|
| `EmptyAndOrdinaryWaiters`, `BudgetAndHeadOfLine` | Valid empty versus unavailable; ordinary/no-budget/max-sequence/allocation-head waiter stays non-deferred; no fabricated KV cause |
| `RemotePreAdmissionAndPull` | Same native remote-wait state, different authoritative owners/classes before versus after allocation; admitted pull appears in total/deferred; allocation/headroom from native ledgers |
| `IdleTransferOnlyAdmission` | Real early return without forward batch creates a labelled record and correct deferred membership |
| `LandedBeforeSchedulerAdmission` | Successful landing with a genuine token/max-sequence gate retains deferred membership while native queued; actual admission removes it once; repeated query cannot cause admission |
| `RunningVersusScheduled`, `DecisionAndFinishPhases` | Two persistent running/one positive grant under real budget; actual DP decision before any rank finish; completion removes from post-finish state without corrupting decision subset. Standalone post-execute record labelled separately; earlier-as-of query cannot see future-effective data |
| `ConcurrentOwnersAndKV` | Multiple pulls, landed holder, ordinary/capacity waiter and P-held resources; exactly-once composition, logical versus physical reservation, per-rank usable/used/free bounds |
| `FinishAbortFailureAndDrainCleanup` | Terminal completion, existing abort, failed landing and **DrainWaiting** leave no stale observation memberships. Do not add new failure dynamics |
| `DP2AllRankPairs` | Separate P/D DP2 groups; all four P-rank→D-rank combinations; every rank's observations remain visible; repeated local transfer numbers are namespaced, no cross-rank KV contamination. If existing helpers cannot express this, report PARTIAL/stop rather than substitute aggregate DP2 evidence |
| `DuplicateOwnersRejected`, `UnsupportedDomain`, `ReadOnlyAndAvailability` | Duplicate owner IDs explicitly inconsistent (no set-union masking); absent/contradictory domain witness, unsupported config/requests and opaque capability fail closed; synthetic witness never labelled model proof; copied slices/maps have no aliases; repeated reads preserve schedule/KV/terminal outcomes; opt-in off preserves legacy behavior |

Required conservation for one engine/rank and one coherent phase:

1. `W_total = W_capacity ⊎ W_deferred`; every actual waiting owner appears once. A separate deferred-history set is contained in actual waiting ownership; no orphan entries.
2. `Running ∩ W_total = ∅`; `Scheduled ⊆ Running` for the same decision epoch only. Counts reconcile to returned IDs; no silent overlap normalization.
3. Source-held finished P requests own resources outside active scheduler populations. P and D children do not become distinct client-parent counts by addition.
4. `0 ≤ allocated ≤ usable`, `allocated + free = usable`; logical future-step headroom reported separately and checked against its actual inflight/landed owners. No double subtraction, silent clamping or imported synthetic capacity.
5. Admit/land/run/finish/drain changes observation membership once; repeated reads/no-op callbacks cannot double charge or change runtime behavior. Phase mixing is rejected/unavailable.

Relevant existing regressions to retain: the three reservation functions previously run in CP-002-R command005 (`TestAdmitRemoteKVReservesInFlightPullsAndStopsAtTheHead`, `TestAdmitRemoteKVLeavesTheFirstStepOfPullsInFlight`, `TestAdmitRemoteKVLeavesTheFirstStepOfLandedPullsWaitingToRun`), contract law/abort/drain functions in `compat/contract/contract_test.go`, and DP law/rank-view tests in `dpgroup_test.go`. These have no newly executed outcomes here; only the three reservation results are explicitly reused from that increment. After approval, freeze exact names/commands/source hashes before running; retain complete stdout/stderr, failures/skips, environment, source snapshots/patch and cache provenance. Proposed command shape: pinned Go1.27.2 `go test -mod=readonly ./compat/engine ./compat/contract -run '<frozen named new and existing selection>' -count=1 -v`, with `GOTOOLCHAIN=local` and pinned caches; no automatic downloads or module edits. It is intentionally not an executed command or an approved broad suite.

No modified V→B linkage exists in this proposal. Unchanged B CP-001/002/002-R results cannot validate newly edited V; host CLI regression or module replacement requires separately approved immutable dependency integration. External source review must accept the actual tests and snapshots before CP-003 can be called VALIDATED.

## Boundaries, stop conditions and later evidence

The host `inFlightRequests` counts engine-stage bookkeeping. CP-003 neither reads nor changes it. `host inFlight = capacity + deferred + running` is invalid: pre-landing D pulls and completed P holds have different ownership/timing. Native DP front-end inflight, batch `Snapshot.InFlight`, client parents and EPP producer gauges are also distinct. Future joins need phase/window/identity contracts.

Stop on: any seventh writable file; lock/schema/kernel/dependency change; unsupported/unknown capability requiring a guess; missing authoritative phase or transition not capturable in this lane; changed admission/allocator/reservation/scheduling dynamics; need to modify .29 public metrics/host map; inability to test required phase/rank invariants; unexplained conservation/reproducibility regression; or projected **24h** overrun. Preserve failures and request an exact amendment. Do not reinterpret a failed invariant as success or fill absent data with zero. Review/testing count toward the ceiling; no claim that 24h guarantees completion.

Later separately approved work must pin the changed V into B and demonstrate the actual .31 Qwen CLI path; map raw observations into durable traces/collectors with true source/publication/fetch clocks; compare per-rank reason/count transitions against the pinned real stack. M1-007 remains real admission/routing/KV functional qualification, and M1-003 remains overhead/calibration/physical validation. GPU evidence must separately observe worker receive, notification, producer free, consumer readiness and scheduler admission, including received-but-unadmitted work and usable per-rank capacity. The current combined BLIS P-free/D-ready event has no measured physical-equivalence acceptance. These CPU snapshots cannot close timing fidelity, M1-002, M1 or G0.

## Approval disposition

| Item | Current status / required owner action |
|---|---|
| CP-002-R bounded CPU accounting closure | **VALIDATED**, owner accepts external PASS; E-M1-004 |
| CP-003 six-file, opt-in raw API/domain/24h scope | **PROPOSED**; explicit owner approval required |
| Domain capability witness | **PROPOSED / APPROVAL_REQUIRED**; accept explicit provenance-bearing witness plus runtime checks, or request a separately bounded source-scope amendment; no automatic full-domain inference |
| Writable V checkout/setup | **MISSING / NOT_AUTHORIZED**; designate/authorize exact path and pinned setup before implementation |
| Immutable V→B integration / host export | Outside this proposal; later separate approval required |
| Full M1-002 / G0 / real stack and GPU qualification | IN_PROGRESS / NOT_ACCEPTED / NOT_EXECUTED respectively; existing gates preserved |

Recommended next action: external review of this packet, then explicit CP-003, domain-witness and checkout-setup approval if accepted. First future construction step is pre-edit verification of that checkout and immutable domain facts/witness contract, followed by native owner/phase tests in the two approved new test files. **Stop here for review; no CP-003 implementation or tests have begun.**
