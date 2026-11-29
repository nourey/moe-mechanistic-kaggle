# A–B–B–A owner reversal: bounded physical observation PASS

22 November 2026. This is an offline examination of the user's returned Kaggle GPU run. No new GPU execution or experiment-source repair was performed. No external owner acceptance or milestone promotion is inferred.

## Integrity and source provenance

Original: `/Users/ayberk/Downloads/moe-observation-20261122T164710Z-5ebcfc6e.zip`. Byte-identical copy is retained alongside this report; all 68 archive files are preserved in `raw/`. SHA-256: **`9f1256a2a236753b6976051af7c5c95b0bf6400161298689dd0c88ef90694966`**.

ZIP CRC and all 67 internal hashes passed. All 14 experiment-source hashes and included source copies match Git commit `f1acf515d012b33060ad39261770cad4d2aff311` / `observation-v0.7.0`. The 15 recorded native file hashes match pinned vLLM source `db9527a46873454610df6dbedf79a36d6bf1a7f6`. The nested preparation ZIP CRC/manifests passed; its 199 artifact version/hash pairs match the frozen wheel lock. Nine checkpoint acquisition records match the fixed model revision `6d84c48581ece794365f2b8e9cfb043c68ade9c5` and available pinned hashes. Weight payloads are not in the archive and were not re-downloaded/rehashed on the Mac.

The session had to restore the pinned runtime (`install` was executed). Preparation reports `NOT_REPEATED` for the old model qualification, leaves selected base packages unchanged, and introduces no alternate stack. Native observation process exited 0, no timeout. Baseline `AsyncScheduler` versus `ObservedAsyncScheduler` retain async=true, two concurrent batches, APC=false and profiler=false. Exact commands/provenance are retained in `raw/command.json`, `raw/configuration.json` and `raw/runtime-preparation.zip`.

## Reconstructed physical chain

1. `raw/request-identity-joins.json` records native external-to-internal ID assignment. No suffix inference. Core 0 PID **427**, core 1 PID **428** accept exactly the four intended internal IDs in owner order **0,1,1,0**. Worker 0 PID **475** has parent PID 427; worker 1 PID **474** has parent PID 428. Worker GPU UUIDs and initial/final placement/KV backing are unchanged.
2. `raw/core-dp0.jsonl` / `raw/core-dp1.jsonl`: each request has **eight positive grants `[32,1,1,1,1,1,1,1]`**, corresponding actual worker token positions, and the matching native output-application decisions. No orphan/duplicate admissions. There is one accepted request per episode; the other core never accepts its internal ID.
3. Request-owned KV grows to **three blocks**, released with refcount zero and empty remaining request block lists. The free population returns to **2,236** per rank after each completed request. Capacity is **2,237**: native BlockPool deliberately removes a permanent null block from the free queue (`vllm/v1/core/block_pool.py:185–188`); the one-block difference is not a leak. End state is FINISHED_LENGTH_CAPPED, computed frontier 39, in-flight tokens 0, output tokens 8.
4. First-prompt owner positions are exactly 0–31, with actual worker token IDs equal to the fixed prompt. Actual DP gather sizes are `[32,1]` for A and `[1,32]` for B. The single dummy row has eight `-1` expert IDs and is excluded. Both workers' post-dispatch routing/layout records match uniquely for all 16 prompt layers. This join does not equate local forward indices or timestamps.
5. Actual expert placement assigns 0–31 to rank 0 and 32–63 to rank 1. Routing is identical across all four episodes for all 16 real-prompt layers. Across `32 tokens × top8 × 16 layers = 4,096 assignments`, fixed rank 0 receives **2,030** assignments and fixed rank 1 **2,066** in every episode. Thus request/KV ownership changes while prompt expert-assignment demand remains the same. Assignment counts are not FLOPs or runtime.
6. Native Triton expert output buffers feed the native combine input with matching within-worker pointer/shape/dtype identities. Their completion markers and native call returns are recorded. First-layer partial/combined NPY payloads permit a separate standard-library numerical check; no archived verifier code is imported.

| Episode | Actual request owner | Remote real expert assignments, 16 prompt layers | First-layer FP16 sum mismatches / 65,536 values | Omitting remote contribution: mismatches |
|---|---:|---:|---:|---:|
| A1 | DP0 | 2,066 | 0 | 65,518 |
| B2 | DP1 | 2,030 | 0 | 65,514 |
| B3 | DP1 | 2,030 | 0 | 65,514 |
| A4 | DP0 | 2,066 | 0 | 65,518 |

**262,144 real-token scalar values** were checked with exact two-input addition rounded to FP16, no fitted tolerance. Omitting remote input fails on most values. The real-token first-layer partial payload for each fixed GPU is bitwise identical across owner reversals; the combined real-token payload is also bitwise identical across all four episodes. All four terminal sequences are identical, eight tokens, normal length completion: ` notes about a small experiment. Every observation`.

The valid conclusion is that the nominally request-idle rank executes experts for real tokens owned by the other rank, and its numerical contribution participates in the collective result returned to the owner. Owner progress follows the native compute/combine/output-application dependency; this dependency is supported by observed dataflow plus pinned source semantics, not a rank-disable ablation or precise cross-process timing.

## Additional state/transition distinctions

Per episode, owner has eight real model forwards, eight dummy forwards and two no-layer execute_model calls. The non-owner has sixteen dummy forwards and no real request grants. These local call counts are not automatically a globally aligned step calendar. They demonstrate why running membership, positive grants, pending output and group participation must remain separate. Dummy labels do not imply absence of useful work when a real token from the other owner is gathered.

Thirty-two prompt tokens plus eight generated outputs do not require forty computed input positions: the actual computed frontier is 39; the final generated token is not fed into another forward before length termination. This is not a conservation failure or future-output-length input.

## Boundaries and warnings

* Numerical contribution proof covers **the first layer of the first prompt forward**. All 16 prompt layers have routing/dataflow records and contribution summaries; the same full-vector numerical proof is not claimed for every layer or decode event.
* Routing is observed after it occurs. No prospective routing predictor, BLIS calibration, simulator fidelity, bottleneck, marginal capacity or D2 result is established.
* APC is off, no shared-prefix domain, four sequential normal requests. Abort, timeout, preemption, pressure, multiple concurrent owners, other content, other GPUs/backends and general lifecycle correctness remain outside the evidence.
* The GPU model is OLMoE FP16/AGRS on T4×2, not Qwen BF16/DeepEP, P/D NIXL, HTTP/EPP, six-GPU Q or G0.
* This is an instrumented run. Clone/event/logging overhead and observer-on/off behavioural equivalence were not measured. No kernel-cost calibration or precise GPU timing claim.
* Full profiler was disabled. The previous external-init callback thread error does not appear here; that does not mean its root cause or profiler timing accuracy was fixed/qualified.
* Stdout retains T4 FA2 rejection followed by Triton selection, FlashInfer sampling fallback, missing tuned T4 MoE configuration, custom-scheduler API and raw-prompt deprecation warnings. The actual resolved async setting remains true. Native NCCL channels select SHM/direct/direct; no direct-GPU-P2P, NVLink or RDMA claim.
* Native shutdown returned and process exited zero. This does not certify general graceful drain or absence of every system resource leak.

## Reproduce the offline checks

Run `python3 -B audit.py` on the Mac with the original archive and pinned source checkout available. It performs no network/GPU access and never imports archived experiment code. `VERIFICATION.json` contains recomputed results, including both numerical checks and raw-payload equality checks. Original ZIP/raw files are preserved unchanged. M1-002/G0 and other canonical milestones are unchanged.

No rerun is required to resolve this experiment's essential question. Any next workload, timing, causal intervention or BLIS comparison needs its own bounded decision.
