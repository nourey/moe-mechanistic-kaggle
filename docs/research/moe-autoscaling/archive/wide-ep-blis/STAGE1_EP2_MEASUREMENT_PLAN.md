# Minimum two GPU EP2 observation experiment

Version 0.1 · 2026-11-20 · **SPECIFIED_NOT_RELEASED**. This is the Stage 1 physical-measurement specification, not a launch script or GPU authorization. [State contract](STAGE1_STATE_TRANSITION_CONTRACT.md) · [Run manifest template](artifacts/stage1-mechanistic-20261120/two-gpu-run-manifest.template.json).

## Purpose and topology

Run one Qwen3-30B-A3B BF16 DP2/EP2 group on two same-node compatible GPUs. Observe whether local request/KV transitions plus a reduced shared-execution representation can explain progression under changed request ownership and content. This is neither P/D disaggregation nor D2 activation.

Reuse the pinned vLLM multi-port external-LB supervisor path, one local two-rank world, two exact rank ports and no internal hybrid balancing. The existing research recipe and native CLI agree on `--data-parallel-multi-port-external-lb`, local size 2, DP size 2 and api-server-count 1; the supervisor starts rank-local frontends. This is source feasibility, not a deployed listener proof. Direct HTTP port-to-rank identity must be qualified before asymmetric request tests.

No sidecar, Gateway, EPP, NIXL connector, Kubernetes CRD or project GPU Actions workflow is intrinsically required for this component experiment. An operator-approved standalone Linux machine is sufficient if the same stack/hardware domain and private access are established. The already prepared four-GPU candidate is source/configuration reuse, not a directly deployable two-GPU manifest.

## Inputs that block the first physical run

| Missing input | Owner | Required action and evidence |
|---|---|---|
| Approved two-GPU allocation/access | Research owner + infrastructure operator | Approve the expected GPU SKU/memory and same-node NVLink/CUDA peer capability for pinned legacy HT, Linux/driver/device access, named operator and time/retry/spend ceiling. Actual UUIDs, peer tests and device receipts are qualification outputs after allocation, not invented pre-approval facts. H100 80 GB pair is the existing candidate, not confirmed inventory. |
| Immutable runnable image | Image/operator owner | Platform digest and build receipt for pinned vLLM, accepted local patch disposition and exact DeepEP/PyTorch/CUDA/NCCL/NVSHMEM versions. Verify host compatibility. Do not silently substitute Kaggle/T4 or current main. NIXL/UCX qualification is not needed while that connector is unused. |
| Complete model/tokenizer storage | Operator | Revision `ad44e777bcd18fa416d9da3bd8f70d33ebb85d39`, config/index/all-shard checksums and readable storage for both ranks. Residency and actual usable KV are measured, not inferred from a weight floor. |
| Bounded episode and launch inputs | Research owner + execution engineer | Freeze prompt material/hash, generation/stop settings, offered arrivals, rank assignment, scheduler limits, memory setting, preparation, collection bound and cleanup. Fill the manifest nulls before release. These are an episode definition, not SLO thresholds. |
| Explicit execution release | Research owner / project maintainer where relevant | Named two-GPU observation authorization, applicable G0 disposition or dated narrow exception, and any expenditure approval. The current Stage 1 authorization is offline only. |

The manifest separates pre-start inputs from `qualification_outputs`: actual host/GPU identity, runtime port-to-core mapping, usable KV and post-cleanup receipts are collected by the authorized attempt. They are required for the corresponding PASS claims, not circular prerequisites for authorizing their own measurement.

GPU hardware availability, image digest and access are currently unverified. This plan does not claim any quotation or reservation. No full collector or new Real readiness framework is required merely to start this direct-endpoint experiment.

## Candidate launch shape for separate operator review

The source-derived [argument template](artifacts/stage1-mechanistic-20261120/launch-arguments.template.json) reuses the pinned supervisor path, with one group and **without** `--kv-transfer-config` or sidecar settings. It is data for operator review, not a launched process or released deployment:

- TP1/PP1/PCP1/DCP1; DP size 2 and local size 2; start rank 0; mp backend.
- Multi-port external LB, api-server-count 1, private rank HTTP ports 8000/8001 and supervisor/rendezvous ports reserved within the isolated environment.
- EP enabled, `deepep_high_throughput`, BF16, graph NONE, APC off, DBO/EPLB/speculation/offload off.
- Effective async mode and all memory/context/token/sequence limits recorded. Values are REQUIRED in the manifest; this plan does not choose new values.
- No router epoch, no production treatment and no synthetic readiness substitution.

Do not execute the current P+D1 driver or point its cleanup at this one-group job unchanged. A narrowly reviewed wrapper/manifest is the next implementation boundary. The serving code remains the accepted implementation.

## Collection levels and minimal cases

**Level A can begin learning from physical execution:** actual startup/rank mapping, prompt/offer/attempt and terminal ledger, per-rank existing stats with publication/fetch semantics, all-rank logs, bounded real EP kernel traces, and comparable profiler-off episodes. First episodes may be non-streaming; they establish terminal/progression facts, not client TTFT/TPOT or SLO-goodput. No streaming capability expansion is required in the accepted native observer.

**Level B is needed only for the corresponding detailed transition claim:** bounded authoritative per-request scheduler membership/order, grant/submit/output-applied fields, allocation attempt/result and enough KV ownership to evaluate the claim. These exist internally in part, not as a demonstrated complete export. Missing Level B blocks that subclaim, not unrelated rank/model/EP observations. Add only the exact missing receipt fields under a separate runtime-instrumentation approval; do not build a general collector first.

**Optional deeper diagnostics:** per-layer expert demand/placement, stream dependencies, shared-resource counters or cache/frequency details when a particular residual requires them. A long dispatch interval is not automatically bandwidth time. Expert counts are not execution time.

Start with one bounded baseline and two independent condition changes rather than a full factorial sweep:

| Episode family | Change | What it tests | Confounding/limit |
|---|---|---|---|
| Baseline | Low/moderate declared input, balanced request ownership | Stable identity, normal completion, basic progression and collection feasibility | No saturation or capacity claim |
| Ownership | Same prompt/generation materials and planned arrivals; asymmetric endpoint assignments | Whether request-local imbalance and group participation are represented | Batch shapes and scheduling change too; not an isolated expert intervention |
| Content | Different frozen prompts with comparable token lengths and the same assignment recipe | Whether length/state summaries miss content-dependent execution/routing | Same lengths do not guarantee different or matched expert demand; observe rather than assert |

Increasing offered load, new context distributions and batch mixtures are extensions only after baseline collection is usable. Do not select a favorable condition from scored outcomes. Initial exploratory episodes are not later relabelled untouched holdout.

## Execution and evidence sequence after separate authorization

1. Record the completed release manifest, source/image/model hashes, host/GPU identity and private access. Stop on a pin or device mismatch.
2. Start one isolated group. Verify both actual rank identities, complete model residency/startup, EP2 initialization, correct endpoint dispatch and normal inference. Retain startup failures and cleanup state. Stop on rank mapping ambiguity, restart or group failure.
3. Run a short predeclared diagnostic episode bracketed by profiler controls on both participating ranks. The traced requests must be the actual episode requests. Record prefill/prepare history and the analyzed decode window. Existing direct-rank probe traces are functional evidence, not automatically a multirequest batch join.
4. Collect the same recipe without profiling. Keep profiled and unprofiled results separate and retain requested versus delivered arrivals and all terminal/unknown attempts. Do not assume zero overhead or deterministic GPU execution from a fixed seed.
5. Export available state/event receipts using original namespaces and declared canonical joins. Apply only the comparison claims supported by actual coverage; report absent fields, not fabricated values.
6. Stop work, collect full success/failure logs and pending state, then perform the separately reviewed bounded job cleanup. Record surviving processes/device allocations and cleanup failures; never delete unrelated workloads.

## Acceptance evidence and stops

Functional evidence: two distinct devices; one actual two-rank EP world; exact HTTP-rank ownership; real model inference; positive DeepEP dispatch/combine activity on participating ranks; complete ledger for the bounded offers and outcomes. This does not establish causal expert imbalance or accurate durations.

Representation evidence: authoritative corresponding owners/grants/allocations and progress match or expose named failures; timing errors and unknown coverage are reported separately. Wrong owners/decisions are failures despite matching aggregates. A lack of allocation refusals means NOT_OBSERVED, not proof that KV never limits admission.

Do not claim an SLO knee, goodput uplift, BLIS calibration or compositional fidelity from these exploratory observations. No numerical accuracy or useful-benefit threshold is chosen. Fixed-length conditional execution and measured-routing replay must be labelled as such; autonomous prediction cannot use future realized lengths or routing.

Block the affected inference for missing joins/unsupported phases. Stop the run for unauthorized spend, pin drift, unstable/replaced engine identity, rank failure, invalid dispatch or evidence-loss making the approved bounded purpose unattainable. Do not expand retries or replace the dependency stack without review.

## Data and existing approval conflict

Reserve functional qualification separately and exclude it from performance fitting. Proposed component-characterization data and independent two-GPU holdout need prospective lineage before Stage 3. Numeric partitions are not invented here.

The old six-GPU M1-007-before-C prerequisite conflicts with new Stage 3 component calibration. This requires an owner-approved scoped distinction or dependency amendment **before calibration**. It is not silently waived, and it is not a claim that six GPUs are physically required for this separately authorized two-GPU observation. G0 remains NOT_ACCEPTED and M1-002 remains IN_PROGRESS.

## Smallest next implementation request

An operator can perform the first separately authorized Level A functional observation with the native launch shape and existing HTTP/profiler controls; a new general framework is not a prerequisite. The smallest engineering convenience increment is a single-group collection wrapper using those controls, a complete client/run/rank ledger, and a capped output directory. Keep runtime code unchanged. Separately request any indispensable Level B producer fields; do not make full instrumentation or P/D work a prerequisite for the first Level A observation. The next approval must name files, environment, time/spend and cleanup limits.
