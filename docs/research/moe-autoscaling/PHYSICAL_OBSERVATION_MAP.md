# Physical observation and attribution map

## 2026-11-29 H200/OpenShift implementation update

The new native adapters observe exact Scheduler/Worker boundaries and detached CPU records without per-layer GPU synchronization. Private snapshot RPC is fixed/authenticated and does not close writers or certify drain. V1 full-batch rows are not DBO-ubatch mappings; class metadata is not expert execution proof. Native routed-expert auxiliary output is incompatible with selected V1/DBO/NIXL coexistence; missing per-ubatch routes/placement/dependencies, GDN-specific transitions and clocks remain UNVERIFIED. See H200 coverage table; source support is not physical validation.

Current implementation/evidence: [H200 checkpoint](H200_IMPLEMENTATION.md). This dated entry supersedes only conflicting hardware, allocation and execution-status references in the earlier checkpoint below; scientific safeguards and earlier results remain in force. Exact earlier text is preserved in `archive/h200-20261129-before/`.

## Earlier documentation checkpoint — retained history (9c2e8fc)

Status: SOURCE-backed plan, with legacy OLMoE physical coverage only. Exact source
file hashes and pin: [SOURCE_REVIEW_PROVENANCE](archive/SOURCE_REVIEW_PROVENANCE.json).
Paths below are relative to pinned vLLM db9527a46873454610df6dbedf79a36d6bf1a7f6.
Their existence does not mean the current experiment exports them.

## Minimum evidence chain

Request/attempt -> actual Core/DP owner -> grant and state decision -> worker batch/
token position -> layer -> logical expert -> physical slot/rank -> real native work
and communication/shared/hybrid dependencies -> applied progress -> client terminal
and state release. Group/rank alone cannot replace request identity. Fused concurrent
work may support correspondence without an identifiable per-request duration share.

| Observation | Actual producer/location | Availability, attribution and limit |
|---|---|---|
| Acceptance/owner | `v1/engine/core.py:487`; `v1/core/sched/scheduler.py:2557` | Correlate frontend child/attempt with actual Core incarnation and group/DP. Rank hints are not witnesses. |
| Queue/admission/grant | `scheduler.py:562,870-1330` | Native per-engine running/waiting/reason gauges exist; per-request guard outcomes need bounded events. `capacity` is not a KV-specific cause. |
| Submission/application | `v1/engine/core.py:630`; `scheduler.py:1967,2434` | Plan, worker call, GPU completion, output application and frontend delivery are different. Async frontier is optimistic. |
| V1 token rows | `v1/worker/gpu_input_batch.py:90`; `gpu_model_runner.py:1951,2060` | Preserve req_ids, row ranges/positions and schedule/microbatch identity. Old V2 prepare_inputs adapters are not automatically equivalent. |
| Routing/map | `layers/fused_moe/router/base_router.py:203`; `models/qwen3_next.py:763` | Sample logical and physical maps at execution; stamp mapping version/hash. A post-drain map cannot reconstruct past placement. |
| EPLB events | `distributed/eplb/async_worker.py:80`; `eplb_state.py:956,1000` | Intended map, copies, swap/event and effective mapping differ. Existing internal event is not pure network timing. No request-level native receipt assumed. |
| FP8 native work | `layers/quantization/fp8.py:518,675,799`; `fused_moe/routed_experts.py:1250` | Record quant/experts/P-F class, real/padded work and selected native shape metadata. Monolithic routing may be inside the kernel. No generic tile/FLOP or HBM attribution hook assumed. |
| Shared branch | `models/qwen3_next.py:253`; `fused_moe/runner/shared_experts.py:80,123` | Record actual fused/local/aux path and waits. Outer tensors cannot separate fused shared/routed contribution. |
| DBO | `gpu_model_runner.py:3872,5416`; `v1/worker/ubatch_utils.py` | Record requested/actual split, veto and per-ubatch stream/dependency. A single global active-frame observer can misattribute concurrent work. |
| Graphs | `compilation/cuda_graph.py:235,360` | Capture/replay and padding need actual descriptors. Python layer hooks can run during capture only, not every replay. Eager data are a different regime. |
| FA/GDN state | `v1/core/kv_cache_manager.py:371`; `single_type_kv_cache_manager.py:1653`; `mamba/gdn/qwen_gdn_linear_attn.py:1632` | Request/cache-group block and state-index ownership, checkpoint/reuse/copy and logical/physical free boundaries. No dedicated per-request native GDN metric found. |
| Native pool usage | `v1/core/block_pool.py:880`; `v1/metrics/loggers.py:1030` | One shared logical fraction `1-free/(num_gpu_blocks-1)`, not FA/GDN-separated or byte-weighted HBM headroom. |
| Prefix work saved | `scheduler.py:1235`; `kv_cache_manager.py:236` | Local hit stats are counted after admission; remote proposed matches precede async completion. Hits are not completed transfers. |
| P/D state readiness | `nixl/pull_scheduler.py:34`; `base_worker.py:604`; `scheduler.py:3052` | Bind allocation, READ, finished_recving, scheduler consumption, grant and executed continuation. HMA+DS layout required. |
| Speculative progress | `scheduler.py:1583,2038`; `worker/mamba_utils.py:770,1435` | Separate proposed/drafted/verified/rejected/applied/committed, stale output and state precopy. Full executed GPU work needs a worker-side join. |
| GPU activity | DCGM/NVML and bounded CUPTI/Nsight timeline | Device aggregates are live but delayed; per-kernel attribution is diagnostic. Utilization/DRAM activity is not causal bottleneck proof. |

## Essential versus diagnostic

Every run needs source/config/incarnation, offer/send/acceptance/chunk/terminal
accounting, per-rank scheduler summaries and named constraints, transfer outcomes,
state ownership/release coverage and bounded sample joins. Preserve native graph,
async, DBO and EPLB behavior. All-rank group membership is physically qualified.

Selected, predeclared windows add actual routing/placement, native padding/shape
metadata and stream/kernel/dependency evidence. Capture limits, missing samples,
dropped records and UNKNOWN fields remain explicit. Do not select only slow or
post-SLO batches and then call their features prospective predictors.

Do not force modular Triton or AGRS merely because current hooks support them.
If the natural kernel is monolithic or a DeepEP handle is opaque, use a narrowly
justified backend-specific observation or limit the claim. The OLMoE first-layer
FP16 numerical proof does not transfer to FP8; precision-aware validation and
wrong-source/stale-data negative controls are required for a comparable claim.

## Time, publication and causal alignment

Retain run/attempt, Core/Pod incarnation, group, DP/EP rank, GPU UUID, request/child,
schedule/submission/ubatch, token position, layer, placement version and endpoint-
qualified transfer/collective namespace as applicable. Eligibility G/E and EPLB
mapping identity are separate. Never join endpoints by equal numeric transfer IDs.

Record effective observation time, clock domain, producer, publication and fetch
time. Local CUDA spans are not a global clock or pure network cost. Host clocks
across processes/hosts need an established comparability/uncertainty receipt.
Use stream/event/message dependencies for partial order; overlapping timestamp
uncertainty is not proof of order or violation. CPU return is not GPU completion.

Mean TPOT known only after enough output/terminal cannot be backdated as a signal
available at request arrival. Post-drain arrays are retrospective until a separately
qualified low-overhead export exists. Do not warp runs onto observed relief/SLO
times to hide ordering or prediction error.

## Observer perturbation

Per-layer synchronize, large tensor clones, graph breaks/re-capture, event slots,
CPU scheduling and extra VRAM can change the mechanism under study. Compare a
matched reduced-observer reference, preserving terminal outcomes, actual config,
graph mode, batch and mapping behavior. A small timing difference alone does not
prove non-interference. Nsight Compute replay is a different diagnostic condition;
DCGM counter collection can conflict with developer profilers.

Primary measurement limits: [DCGM](https://docs.nvidia.com/datacenter/dcgm/latest/learn/modules/profiling.html),
[CUPTI](https://docs.nvidia.com/cupti/main/main.html),
[Nsight Systems](https://docs.nvidia.com/nsight-systems/UserGuide/index.html),
[Nsight Compute](https://docs.nvidia.com/nsight-compute/ProfilingGuide/).

## 2026-11-30 implementation supplement

The nine-link [native producer/qualification matrix](NATIVE_OBSERVATION_QUALIFICATION.md)
supersedes implementation availability only. Standalone routing capture, two DBO
buffers, same-forward placement, device freshness, native FP8 layout/masks, shared
branch and typed FA/GDN/NIXL lifecycle are implemented with CPU negative controls.
They do not convert the physical UNKNOWNs above into observations. In particular,
LL capacity is not executed tiles; callback return is not GPU completion; per-worker
frame sequence is not a cross-rank event; graph capture is not request replay;
effective mapping is not proof of an expert GEMM or remote numerical contribution.
Some fused state/shared branches remain unseparated. Qualified diagnostic windows
must resolve actual execution/dependency coverage before E0 mechanistic inference.
