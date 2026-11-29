# OLMoE native model qualification — 22 November 2026

**D model residency PASS; bounded two-request E functional smoke PASS. Full scheduler/request/KV ownership qualification remains NOT VERIFIED.** These are offline findings from the returned physical Kaggle run, not new GPU execution or independent external acceptance.

Original: `/Users/ayberk/Downloads/moe-model-20261122T081958Z-585359fe.zip`. Unchanged copy is alongside this report. SHA-256: `eb75ee3b092313effa3ec16cf0f11227b8b7fc21d4dab41d44cb02fa8ec3fe87`. ZIP CRC passed, all 50 internal hashes and 8 source hashes matched; 51 archive files, no duplicates. Source is published `olmoe-v0.6.0`, commit `cbed9137d07c7d2a68ba55b655273d297eb5b66b`; retained git status is clean. All 14 subprocess commands exited zero without timeout. Selected base package versions remained unchanged. No A/B/C experiment was repeated.

## Direct physical observations

* `raw/logs/gpu-preflight.stdout:1`: T4 UUID `00f5d51f-da4a-f1d1-4733-364891965452`; second line UUID `737db1ec-858e-4b93-2915-5f43b88f9760`. NVIDIA reports 15,360 MiB each, 14,912 MiB initially free, driver `580.178.04`. `raw/cuda-devices.json` independently maps CUDA ordinals 0/1 to these UUIDs and SM75. Its allocatable-memory property is not equated with NVML total memory.
* `raw/model-acquisition.json`: nine files, 13,841,130,907 bytes, model revision `6d84c48581ece794365f2b8e9cfb043c68ade9c5`. Acquisition hashes match the pin. Weight payloads are outside this ZIP and were not downloaded/rehash-verified on the Mac. The runtime's hash calculation is inspectable in the hash-matched source.
* `raw/logs/native-model.stdout:2`: explicit BF16 checkpoint → FP16 conversion. Lines 119–128 select TRITON_ATTN, unquantized Triton MoE/TritonExperts, and report 6.89 GiB model-load memory per worker. This is not quantization, FlashAttention2, BF16 execution or DeepEP.
* `raw/worker-state/loaded-dp0.json` and `loaded-dp1.json`: separate worker PIDs 467/466, distinct GPU UUIDs, native TP1/PP1/DP2/EP2, actual `AgRsAll2AllManager`. All 16 layers have CUDA FP16 weights and complete native expert maps: rank 0 owns experts 0–31; rank 1 owns 32–63. Every global expert has exactly one owner. Offline overlapping-expert negative control is rejected even with aggregate 32+32 counts unchanged.
* Same records expose 2,237 KV capacity blocks and 4,691,329,024 bytes of backing CUDA storage per rank. Storage views are deduplicated by PID/device/pointer. These are reserved capacity, not live request-owned block counts. `after-dp0.json` / `after-dp1.json` retain worker identity, expert ownership and KV backing identity/capacity.
* `raw/qual-dp0-terminal.json`: normal `length` completion, eight output token IDs, text ` Paris.\n\nThe capital of the`. `raw/qual-dp1-terminal.json`: same normal length/eight-token outcome, text ` four.\n\nThe sum of two`. Two distinct request IDs; no missing or duplicate terminal. These are model outputs, not a reference correctness evaluation.
* Raw worker CUDA traces in `raw/profiles/` were decoded again. CPU event PID and CUDA device join the trace to the worker records; filenames alone were not used. **Each GPU:** 2,953 CUDA kernels, 288 `fused_moe_kernel`, 128 AllGather, 48 AllGatherV, 128 ReduceScatter and 16 Reduce kernels. These are events, not token counts, expert traffic bytes or measured scheduler decisions. Distinct rank shards plus native manager and real collective kernels establish bounded physical EP2 execution; they do not independently bind each token/expert dispatch to a request.
* `raw/logs/native-model.stdout:58` onward: eight channel lines select `SHM/direct/direct`, both directions. No NVLink/RDMA/direct-GPU-P2P claim. Log lines 221/231/240/249 report four native communicator `Abort COMPLETE` events. `native-result.json` records shutdown returned. Serving graceful-drain and absence of every possible leaked resource are not inferred.

## Warnings and remaining limits

* `raw/logs/native-model.stdout:117–119`: FA2 is rejected on SM75, then TRITON_ATTN is selected and model execution succeeds. This is a supported selection fallback, not a failed inference or silent prompt recompute observation.
* `raw/logs/native-model.stdout:129,135`: unsupported FlashInfer sampling path and missing tuned T4 MoE config. Native fallback/default configuration was used; no performance acceptance follows.
* `raw/logs/native-model.stderr:1` onward: inherited nonfatal `sitecustomize` missing `wrapt`. No base environment modification was performed.
* **Unresolved:** `raw/logs/native-model.stderr:26`, `ERROR: External init callback must run in same thread as registerClient`. Subsequent profiler start/stop records and both worker CUDA traces exist. Present kernel events are inspectable, but profiler completeness, cross-thread correlations and timing accuracy are not established. Do not use these timings for calibration or performance claims.
* Per-request DP hint is a directly recorded harness input. Native selector source supports the intended destination, but there is no independent runtime request→scheduler/rank receipt. Both ranks execute MoE even when serving another rank's work, so CUDA activity cannot supply that missing join.
* Full request state populations, rank-owned KV page allocation/free histories, abort/timeout/preemption, isolated idle/ragged-rank cases, repeatability and BLIS state/transition comparison remain unqualified. No EngineCore nonce observation in this gate; worker PID is not a nonce.
* No P/D NIXL, EPP, Qwen BF16/DeepEP, six-GPU intervention, physical Q, SLO, BLIS calibration or predictive generalization claim. M1-002/G0 statuses unchanged.

## Reproduce this offline audit

Run `python3 -B audit.py` from this directory on the Mac with the original ZIP and source repository available. It does not execute archived code or access GPUs/network. `VERIFICATION.json` retains computed results; `SHA256SUMS` seals the original-copy/audit-script/verification receipt.

Next bounded step: preserve the existing Kaggle runtime/model cache; collect independently inspectable request→rank/scheduler and request-owned KV lifecycle receipts before claiming full E or multidimensional mechanistic trajectory validation. Reinstalling packages, redoing A/B/C or tuning kernels is unnecessary based on this run. No next GPU run was started by this review.
