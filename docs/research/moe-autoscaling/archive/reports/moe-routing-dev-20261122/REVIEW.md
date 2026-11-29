# Experiment 2 — local implementation review, 2026-11-22

Scope: fixed OLMoE FP16 DP2/EP2, Triton/AGRS. No GPU experiment executed here.

Part A: one warmup plus six 32-token diagnostic prompts at verified DP0 ownership, max one output token. Retain all routing and all fifteen pair distances. Selection uses routing only; nonzero contrast is not practical significance. Comparison is not launched automatically.

Part B: a separate invocation requires the exact frozen-file digest, source identities, driver and predetermined eighteen-record matrix. Evaluation inputs are distinct from screening inputs. Three repeats per family/mode are descriptive, not statistical equivalence. No timing-based re-selection.

Timing: CUDA events on one validated device/current stream, post-drain materialization, no per-layer synchronization or profiler. Same-stream/device and completion failures remain unsupported. All expected paired timed observations must qualify for full collection PASS; otherwise retain structural data and PARTIAL. GPU sanity and measurement accuracy remain to be tested physically. No cross-device clock alignment or critical-path claim. Logical collective bytes are not wire bytes.

Modes: diagnostic output evidence; smaller timed routing/events; ledger-only overhead control. Signed client-window differences are overhead proxies. Common instrumentation overhead, cache/thermal and activation-content differences remain confounders.

Validation: 84 CPU tests passed, including negative controls for timing, frozen input/source drift and absent routing contrast. Python/README-cell AST checks passed. Eighteen native hashes match pinned vLLM base. Accepted runtime/model locks and earlier mechanism source files are unchanged. See tests-final.log, STATIC_CHECKS.json, SOURCE_SHA256SUMS and source.patch.

No BLIS fitting, GPU execution, D2/Qwen changes or milestone approval. Existing Experiment 1 evidence remains intact.
