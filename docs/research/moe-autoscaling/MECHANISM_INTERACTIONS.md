# Mechanism interactions and competing explanations

## 2026-11-29 H200/OpenShift implementation update

H200 changes headroom and achievable native kernels; these remain measured conditions. Preserve EPLB/DBO/APC/graphs/async/shared/hybrid/DeepEP compatibility decisions rather than force-enable or disable for hooks. Stage-2 inter-node NIXL and shared NIC/CPU/storage/fabric can alter relief. Both intervention arms must share that placement; Stage-1 versus Stage-2 is not itself a causal D2 contrast. The OLMoE ~300 ms content effect remains unresolved and is not imposed as a Next mechanism.

Current implementation/evidence: [H200 checkpoint](H200_IMPLEMENTATION.md). This dated entry supersedes only conflicting hardware, allocation and execution-status references in the earlier checkpoint below; scientific safeguards and earlier results remain in force. Exact earlier text is preserved in `archive/h200-20261129-before/`.

## Earlier documentation checkpoint — retained history (9c2e8fc)

Status: SOURCE findings plus HYPOTHESES, not measured Next effects. Use the
[reference](DEPLOYMENT_CONFIGURATION.md) and [observation map](PHYSICAL_OBSERVATION_MAP.md).
All detailed original reasoning remains in the [full-regime report](archive/conversation/2026-11-29-01a22773-54e6-7cc0-b2c5-e9f459b81372.md).

| Relationship | Source-supported dependency | What must be measured / rival explanation |
|---|---|---|
| Routing -> EPLB -> placement -> progress | Standard FP8 Next can expose EPLB maps; async rebalancing copies/swaps layer state | Mapping valid at execution, real copy/swap boundaries, load and subsequent progress. A placement change may cost more than it saves. |
| EPLB -> shared expert overlap | Legacy DeepEP HT/LL is outside the helper's EPLB overlap-safe set | EPLB on/off is a compound policy change, not an isolated placement intervention. Do not bypass the safety gate. |
| Batch -> FP8 tile/padding -> service rate | Selected FP8 kernel/layout depends on actual classes and token shapes | Logical assignments, real/padded rows and native work differ. More active experts need not mean exposed latency. |
| Shared+routed work -> overlap -> owner progress | Shared work may run separately, overlap internally or be fused | Dependency waits and stream completion; outer layer duration cannot identify shared/routed contribution in all kernels. |
| Prefix reuse -> P work -> D arrivals | Cache hits skip work and change preparation timing | Offered prompt tok/s is not processed P tok/s. Hit bursts may increase D pressure while P gets faster. |
| Prefix writer/reader -> DBO veto | V1 `_allow_microbatching` protects same-step prefix reads from unfurnished writes | Enabled DBO need not execute; record per-batch veto and collective agreement, not only flags. |
| Async -> in-flight state -> admission | CPU scheduling may run ahead of GPU application; frees can remain fenced | Distinguish logical progress/reservation, actual execution and pool availability. |
| Hybrid state -> admission -> decode | FA pages and GDN checkpoints/conv states have different requirements | Shared block-pool usage is not the binding group or physical HBM bytes. Allocation branches and state ownership are needed. |
| MTP -> executed/accepted work -> GDN state | Draft/verify/reject causes rollback and extra state slots | More executed tokens may yield less useful progress; stale async output may be discarded. |
| Context mix -> graph shapes -> launch/memory | Capture/replay mode and padding follow batch descriptors | New shapes/capture work can cause transient pressure; initialization-only profiling cannot explain all load-time behavior. |
| NIXL readiness -> scheduler grant | Completed READ is consumed through scheduler state before execution | Transfer time, late receive handling and lack of ready work have different remedies. |
| D2 admission -> smaller per-group batches -> cost | New bindings redistribute requests but not old state | Lower batch efficiency, unchanged shared-resource limit, cache coldness or D2 placement history can reduce benefit. |

## Identities that must remain separate

Request owner DP rank, expert execution EP rank, expert logical/physical slot,
EPLB mapping version, Core/Pod incarnation, discovery generation G, eligibility
epoch E, batch/microbatch, CUDA stream and collective/transfer namespace are
different identities. Placement updates do not themselves change G/E. The
same numerical transfer ID at different endpoints is not a cross-endpoint join.

## Prospective versus retrospective

Recent completed routing histograms or placement events could be causal inputs
for a future decision only if exported in time. Post-drain arrays currently used
by OLMoE establish retrospective mechanisms, not online signal availability.
Record observation/effective/publication/fetch times and missing coverage. Never
derive future routing or remaining output from a completed request and relabel it
as known before generation.

## Interpretation controls

Do not add overlapping intervals as if serial. A long collective can reflect peer
lateness or polling. Device utilization, count imbalance, padded rows and native
kernel work are different observations. A bottleneck may be initiated upstream
and become binding elsewhere; several dependencies can bind at once. Rank-idle
request queues do not prove idle GPUs.

The OLMoE ~300 ms content difference is retained as an unresolved predecessor,
not evidence that any row above is the dominant Next mechanism. One trace can
motivate a small discriminating follow-up, not certify a universal bottleneck
classifier. All autoscaling policies must be compared under the same chosen
EPLB/DBO/cache/precision regime and information budget.
