# Wide-EP MoE causal mechanism and evidence reference

Revision 1 · 2026-11-19 · SOURCE_INSPECTION + preserved conversation analysis. No target GPU experiment was performed. [Handoff](RESEARCH_HANDOFF.md) · [contract draft](PD1_GPU_MEASUREMENT_CONTRACT.md) · [decision register](DECISIONS.md#research-continuity-register-2026-11-19).

## Source and claim conventions

**SOURCE** means a dependency/decision exists in the inspected implementation. **RETAINED_RESULT** means a previously executed result in EVIDENCE with its original limits. **INFERENCE** means a conditional physical explanation. **HYPOTHESIS** requires measurement. **UNKNOWN** means current observations do not distinguish alternatives. None of these labels automatically grants execution permission.

Local revisions are recorded in the [source receipt](artifacts/research-continuity-20261119/SOURCE_MANIFEST.json). vLLM is `db9527a46873454610df6dbedf79a36d6bf1a7f6`; router is `3ee50d490cd99a5c7c1046b2171f4602e4c133b2`; BLIS host is `5281fc964fb6053af40ffea24ddb3307374f1943`; blis-vllm is `99d3fd73d0814bfcb54ff263d7f79accbaccba2e` plus accepted local changes. Its module/native identity is 0.32.0; the selected research engine is the separate 0.31 compatibility path (`cmd/engine_build.go:compatContractFactory`). Do not equate a module tag with the executed engine semantics.

## Architecture and active path

**SOURCE:** In vLLM `model_executor/layers/fused_moe/config.py:FusedMoEParallelConfig.make`, the flattened DP/PCP/TP world becomes the expert world when EP is enabled. With TP1/PP1/PCP1/DP2, EP spans the two devices. Each device holds whole local experts; this does not make each DP request owner a self-contained expert model. [Native config](/Users/ayberk/dev/vllm/vllm/model_executor/layers/fused_moe/config.py:1182).

Each EngineCore has its scheduler, request membership and KV manager. Qwen's MoE block holds expert placement and routes hidden-state work through the expert layer. A request-owned token can execute experts on the peer GPU. Request/KV imbalance, expert destination-count imbalance, expert execution-time imbalance and critical-path delay are distinct quantities. [Qwen block](/Users/ayberk/dev/vllm/vllm/model_executor/models/qwen3_moe.py:133).

DeepEP HT uses `get_dispatch_layout`, `dispatch`, received expert metadata and `combine`; CUDA event dependencies connect these stages. Source token-to-rank counts and received per-local-expert counts have different scopes. A total expert count needs the appropriate participating ranks, mapping and real/padding token treatment. The transient arrays are not a verified online exporter. [HT adapter](/Users/ayberk/dev/vllm/vllm/model_executor/layers/fused_moe/prepare_finalize/deepep_ht.py:125); [pinned legacy Buffer](https://github.com/deepseek-ai/DeepEP/blob/d4f41e4e93602a15e95f55f6ee8df8f1aaa0e4bb/deep_ep/buffers/legacy.py#L293).

`DPEngineCoreProc.run_busy_loop` can execute a dummy forward when no local ready work ran while the group is active. Thus zero local request work does not prove zero GPU/expert work. Global unfinished-work synchronization is not a universal simultaneous scheduler snapshot: `_has_global_unfinished_reqs` uses the first step and configured intervals, alongside the execution collectives. [Core loop](/Users/ayberk/dev/vllm/vllm/v1/engine/core.py:2274); [dummy worker](/Users/ayberk/dev/vllm/vllm/v1/worker/gpu_worker.py:1376); [DP state sync](/Users/ayberk/dev/vllm/vllm/v1/engine/core.py:2356).

**Active candidate, not measured execution:** current four-GPU driver requires BF16, DP2/EP2, DeepEP HT, `cudagraph_mode=NONE`, APC off and no DBO/EPLB enablement. Native DP max-token padding is conditional on graph or microbatching. Graph-driven padding is not an explanation for this candidate unless runtime evidence contradicts the pinned configuration. Kernel-internal tiling/padding and dummy participation are separate. [Driver](/Users/ayberk/dev/llm-d/.github/scripts/e2e/research-1525-ep2-smoke.py:143); [padding condition](/Users/ayberk/dev/vllm/vllm/v1/worker/dp_utils.py:172).

P, D1 and eventual D2 are independent EP worlds. D2 admission does not enlarge D1's expert world or repartition D1 experts. DP2/EP2 findings do not automatically generalize to wide multi-node groups, other model formats or layouts.

## Causal claims and units of diagnosis

Keep initiating condition, currently binding constraint and D2-relievable dependency separate. The scope of a constraint can be one allocation attempt, one request, one completion path or sustained group service. A local denial does not prove lost system capacity. Multiple paths can be binding together; speeding one may leave completion unchanged.

Evidence levels:

1. **L1 decision:** an identified request was skipped, denied allocation, granted work or completed.
2. **L2 execution:** an operation/dependency contributed to the execution of identified work.
3. **L3 capacity:** under defined demand/resources, the mechanism constrained useful service.
4. **L4 intervention:** changing the condition/action changed service or SLO-goodput.

Code can establish a local decision dependency. Passive traces may locate an observed critical path, if complete enough. They do not automatically establish the quantitative effect of relaxing it: overlap, resource contention, tied paths and future batch changes can alter the response. Temporal order alone does not exclude common causes.

## Causal discrimination

| Mechanism: condition -> physical behavior -> symptom | Minimum discriminating evidence | Competing explanation and falsification | Inference limit / conceptual perturbation |
|---|---|---|---|
| KV: context/concurrency/reservation -> request cannot acquire required blocks -> allocation refusal, waiting/preemption | Same request/decision: allocation was attempted; arguments, required/free/reserved blocks, rejecting branch and subsequent grant result | A slow EP path caused long residency; workload increased both context cost and memory. If scan stopped before allocation, occupancy cannot explain that decision | L1 refusal is identifiable; lost group capacity is not. Frozen-decision change of allocation feasibility isolates a software decision, not whole-system goodput |
| Scheduler: eligible demand -> token/active-sequence/order boundary -> no grant | Considered/not-considered, readiness, scan stop, budgets/slots at the relevant point, per-request positive grants | Remote pending or no new work may explain zero grant. If eligibility never held, budget diagnosis is unsupported | More grants can worsen TPOT. Raising a budget changes batch shape; do not assume a pure capacity increase |
| Context/batch: admitted shape -> attention reads/kernel amortization -> changed execution and token service | Real membership/context and GPU operation timing/dependencies at matched shapes | Expert/comm/host delay or hardware clock differs. If attention is unchanged and delay lies elsewhere, attention explanation weakens | Long operations outside the completion path need not limit service. Context variation also changes KV; confirm allocation is not simultaneously binding |
| Experts: routing plus placement -> grouped expert work -> combine result delayed | Per-layer destination counts and placement, expert kernel shapes/times, preceding/following dependencies across ranks | Count skew may improve amortization or touch fewer weights; late attention/communication may dominate. Skew without relevant time/path change does not establish bottleneck | Count != work != time != critical path. Captured post-dispatch operator analysis can isolate component cost, not automatically full serving effect |
| Communication: payload/layout/peer readiness -> dispatch/combine/wait -> group progression delayed | All relevant ranks' submission, prior compute, stream/event dependencies, payload and completion | A long interval on an early rank may wait for late peer compute or host submission. That excludes a transport-only explanation if it accounts for the delay | Matched ready-input communication comparison can narrow the cause; shared-load changes remain confounders |
| Remote KV: P completion plus destination allocation -> handshake/READ/receive consumption -> delayed grant and source hold | Request/descriptor/engine join and separate allocation, READ DONE, scheduler receive, first grant and source free boundaries | Fast payload with late scheduler consumption is not payload bandwidth limitation; P may not have finished producing KV | Aggregate NIXL data cannot identify the whole interval. Ownership release and decode readiness are separate observations |

For native decision details see [scheduler scan](/Users/ayberk/dev/vllm/vllm/v1/core/sched/scheduler.py:875), [allocation](/Users/ayberk/dev/vllm/vllm/v1/core/kv_cache_manager.py:565) and [preemption](/Users/ayberk/dev/vllm/vllm/v1/core/sched/scheduler.py:1538). The variations above describe what could distinguish explanations; no perturbation, benchmark or instrumentation is authorized here.

## Scheduler observations and their limits

Waiting, deferred, running, eligibility, considered-by-scan, allocation attempt, allocation result, positive grant, worker submission, actual execution, token generation and delivery are different events/states.

`SchedulerStats` derives capacity waiting as total waiting minus deferred membership. The metric is **non-deferred waiting**, not an authoritative KV-shortage reason. `running` is persistent scheduler membership and may have zero positive grant in a decision. `SchedulerOutput.num_scheduled_tokens` carries request grants internally. Allocation success for a remote request may only start the pull; positive work does not yet prove generated or delivered output. [Stats producer](/Users/ayberk/dev/vllm/vllm/v1/core/sched/scheduler.py:2887); [grant schema](/Users/ayberk/dev/vllm/vllm/v1/core/sched/output.py:232).

`kv_cache_usage_perc` is an allocated/unavailable-block fraction (0..1), not GPU HBM utilization or an allocation-failure event. Cached blocks, refcounts, reservations and reusable free-list state matter. Paged allocation does not justify importing generic contiguous-memory fragmentation claims. [Block usage](/Users/ayberk/dev/vllm/vllm/v1/core/block_pool.py:880).

## Feedback and counterexamples

- Slow execution can lengthen allocation lifetime while slowing new KV creation. Admission, release, generated length and reservations determine net occupancy; it need not rise.
- KV restrictions change batch shape. Larger batches may amortize weights better while lengthening a step and degrading latency. Smaller D2 batches may reverse the efficiency gain.
- A workload/context change can cause both memory demand and expensive execution. Even correctly ordered observations may share that cause.
- Long collective waiting can be downstream of attention/expert/host delay. Balanced expert counts do not imply balanced execution time or fast links.
- Source holds and destination reservations can propagate a transfer delay into both P and D admission. A shrinking D queue can instead reflect upstream failure to supply work.
- Fixed round-robin balances counts, not context or remaining service. Apparent rank capacity loss can arise from binding policy or candidate invalidation. [Picker](/Users/ayberk/dev/llm-d-router/pkg/epp/framework/plugins/requestcontrol/screener/groupeligibility/rank_picker.go:153).
- High utilization or occupancy can coexist with adequate SLO service. Pressure relief can leave goodput unchanged. Goodput can increase while occupancy rises because more useful work is admitted.
- A P throughput limit does not logically imply zero D2 SLO benefit: D-side tail latency may improve without higher aggregate throughput.

These are conditional physical inferences/hypotheses, not new empirical findings on the target. The most important observational ambiguity remains allocation-first, execution-first and a common workload cause; those are competing explanations, not fixed categories. No classifier or threshold taxonomy follows.

## Remote KV lifecycle

Preserve the following partial order, with identities and clock domains:

`P terminal/prefill completion -> retained source ownership; D allocation -> pull metadata/handshake -> READ -> worker DONE -> scheduler receive consumption -> readiness check -> first positive decode grant`.

The source notification/release branch is separate. Native `_pop_done_transfers` records telemetry after observing `DONE`; `record_transfer` converts NIXL microseconds to seconds and stores bytes/descriptors. Histogram counts represent recorded successful transfers/handles, not inherently parent requests. Polling/publication latency is outside that payload duration. [Telemetry](/Users/ayberk/dev/vllm/vllm/distributed/kv_transfer/kv_connector/v1/nixl/base_worker.py:3108); [units](/Users/ayberk/dev/vllm/vllm/distributed/kv_transfer/kv_connector/v1/nixl/stats.py:46).

`_update_from_kv_xfer_finished` adds receive IDs; `_handle_blocked_waiting_request` consumes readiness later. `Finished sending` is logged before `_free_blocks`; a log matching that string is evidence of completion processing/free-path entry, not an independent post-free refcount measurement. [Scheduler transitions](/Users/ayberk/dev/vllm/vllm/v1/core/sched/scheduler.py:3100); [free path](/Users/ayberk/dev/vllm/vllm/v1/core/sched/scheduler.py:3140).

## Timing, profiling and identity

Native `iteration elapsed` uses a CPU monotonic timer around future/result work after nonblocking submission, including queued-future behavior. It is not a GPU kernel/forward-duration substitute. [Native step](/Users/ayberk/dev/vllm/vllm/v1/engine/core.py:631); [batch queue](/Users/ayberk/dev/vllm/vllm/v1/engine/core.py:738).

QUEUED/SCHEDULED/PREEMPTED events exist when stats are enabled. SCHEDULED is not a per-token grant export; frontend timing retains the first scheduled timestamp. Server histograms do not retain the joint per-request TTFT/TPOT/terminal membership. Optional `llm_request` tracing has request-level server attributes, but must be enabled and collected; it does not establish client delivery or GPU operation joins. [Events](/Users/ayberk/dev/vllm/vllm/v1/engine/__init__.py:172); [server tracing](/Users/ayberk/dev/vllm/vllm/v1/engine/output_processor.py:799).

Use run/core incarnation/rank/local sequence, not a bare iteration integer. Preserve client attempt, sidecar UUID, frontend ID, internal child ID and transfer-owner namespaces. Sidecar creates a UUID and adds headers; vLLM can use an existing request header and creates an internal suffix. The actual wire/response/descriptor relation is evidence; assumed string equality is not. Local program order and explicit dependencies can support happens-before without a global timeline. Cross-host/core/GPU subtraction needs validated alignment/error. Native monotonic event docs explicitly warn against arbitrary cross-process comparison.

Profiler CPU/CUDA activities and optional shapes exist; expensive stack/shape/tensor copies, synchronization and log volume can perturb execution. Keep raw all-rank traces and distinguish kernel busy time, end-to-end completion and overlapped work. Enabling EPLB merely to obtain load statistics changes the studied configuration and may alter expert placement.

## D2 intervention

E0/E1 contain the same resident P/D1/D2 resources. The accepted fixed role picker and authority change new-binding eligibility; existing captured requests and selected D1 results retain their semantics. No D1 request/KV migration, D1 expert resharding or cursor reset is implied. [Old-result preservation](/Users/ayberk/dev/llm-d-router/pkg/epp/framework/plugins/requestcontrol/screener/groupeligibility/request.go:405).

Command/commit receipt -> effective candidate set -> selection -> binding -> successful dispatch -> physical execution -> terminal outcome are separate evidence boundaries. Current Real production treatment is closed with `LIVE_READINESS_UNAVAILABLE`; CPU witnesses are not live inference readiness. A Core nonce proves incarnation/utility response only. [Real boundary](/Users/ayberk/dev/llm-d-router/cmd/epp/runner/research_control.go:314).

New D2 work can relieve local admission/KV and distribute expert work; effects on old D1 jobs emerge indirectly. It cannot repair a single oversized request, add P compute or remove a shared network limit. It can introduce smaller batches/shared contention. Short and long H effects differ. The chain pressure -> service -> latency -> goodput is a set of distinct questions, not a monotone law.

D2 changes several mediators simultaneously. A valid matched E0/E1 outcome identifies a total effect under its controls; it does not isolate a KV/expert/communication mechanism. Detailed mediation is conditional on the claim, not mandatory for every first result. Source code plus a trace does not alone identify that intervention effect.

## BLIS representation

BLIS explicitly separates batch formation/KV decisions from positive-grant execution. Thus allocation-limited scheduling and slow execution leading to longer state residence can be represented as different processes. This is SOURCE support, not a newly executed experiment. [Scheduling](/Users/ayberk/dev/blis-vllm/compat/engine/engine.go:699); [execution](/Users/ayberk/dev/blis-vllm/compat/engine/engine.go:920).

`NativeWaitingState` returns waiting/running/scheduled and KV resource views, not a proof of the initiating physical cause. `DPGroup` prices a common step using rank prices and a maximum. Batch/context costs, graph padding/dummy shapes and pool routing profiles are implemented; actual Qwen gating and full real stream/collective scheduling are not reproduced. [Observation](/Users/ayberk/dev/blis-vllm/compat/engine/engine_metrics.go:142); [group price](/Users/ayberk/dev/blis-vllm/compat/contract/dpgroup.go:176); [routing](/Users/ayberk/dev/blis-vllm/compat/kernelmodel/routing.go:24).

The pinned latency dependency has approximate expert/DeepEP costs and documented coefficient/fallback behavior: [kernel v0.4.0 DeepEP source](https://github.com/inference-sim/blis-latency-kernel/blob/726f64b8327fcdff932c51cd84053b13141ed997/deepep.go), [DP/expert cost](https://github.com/inference-sim/blis-latency-kernel/blob/726f64b8327fcdff932c51cd84053b13141ed997/step.go#L475). These immutable remote sources were inspected during the preserved rounds; no new module installation/linkage test occurred here.

The host models P/D holds, reservations and landing, with optional max-min fair link sharing between transfers. EP and NIXL competition for the same physical resource is not independently validated by that capability. P release and D readiness are combined at modeled completion while real worker notification and scheduler transitions can differ. [Host transfer event](/Users/ayberk/dev/inference-sim/sim/cluster/pd_events.go:389); [link model](/Users/ayberk/dev/inference-sim/sim/cluster/pd_links.go:12).

An explanatory replay supplied with observed expert distribution can test conditional cost. It is not an autonomous prospective prediction. Multiple parameter decompositions can fit the same E0 queue/KV/step totals and diverge under E1's changed shapes/contention. Fixed configuration/capacity is measured, not freely fitted. A simpler rank-aware queue/service/ownership model may preserve all necessary dependencies; require independent value before retaining greater complexity.

## What is and is not established

The architecture and decision dependencies above are source-backed. Existing CPU evidence establishes its bounded logical mechanics. Kaggle establishes a small-model NIXL functional diagnostic only. Target expert critical paths, their performance impact, shared-fabric effects, effective capacity and D2 SLO benefit remain unmeasured. No unique root cause has been identified.

The next observational gap is the join between blocked/eligible/granted work and its actual execution/transfer/client outcome. A narrow measurement contract is now defensible; conclusions about dominant mechanisms or BLIS superiority are not. See [the contract](PD1_GPU_MEASUREMENT_CONTRACT.md) and the [open register](DECISIONS.md#research-continuity-register-2026-11-19).
