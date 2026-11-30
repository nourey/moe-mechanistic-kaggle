# Prior experimental evidence

## 2026-11-29 H200/OpenShift implementation update

E-H200-001 is CPU/static implementation evidence only: new contract, loader-independent OpenShift rendering, exact-calendar/reduced-observer boundaries, private read-only RPC fixtures and pinned benchmark RenderPlans. See the H200 checkpoint and public validation receipts for exact counts/failures. No H200 serving, model download, image build, EP/NIXL/FA-GDN transfer, D2 effect or physical SLO result is added. Existing OLMoE/Kaggle/CPU evidence remains bounded and unchanged.

Current implementation/evidence: [H200 checkpoint](H200_IMPLEMENTATION.md). This dated entry supersedes only conflicting hardware, allocation and execution-status references in the earlier checkpoint below; scientific safeguards and earlier results remain in force. Exact earlier text is preserved in `archive/h200-20261129-before/`.

## Earlier documentation checkpoint — retained history (9c2e8fc)

Checkpoint: 2026-11-29. This register records retained audits, not new experiment
execution. Local original ZIPs were copied, hashed and CRC-checked during
preservation; their inner scientific verifiers were not rerun. Exact archive
SHA-256, size and local path: [EVIDENCE_ARCHIVES.json](archive/EVIDENCE_ARCHIVES.json).
Full reports and failures remain in [archive](archive/README.md).

## Historical CPU and preparation evidence

| Evidence | Retained finding | Boundary/source |
|---|---|---|
| CP-001/002/002-R/003, native drain, host linkage and terminal receipts | Bounded construction, resource/accounting, phase and terminal joins accepted in their named CPU scopes | [Legacy evidence register](archive/wide-ep-blis/EVIDENCE.md). Released/replacement linkage is not physical vLLM parity. |
| E-M1-011 | Six-rank overlay and full Python-3.14 benchmark RenderPlans passed offline | [Render report](archive/reports/wide-ep-blis-render314-20261105/REPORT.md). Images, deployment and GPUs not qualified. |
| E-M1-012 | Six simulated engines; 8/8 terminal requests per arm, D2 dispatch 0 vs 4; precommit D1 bindings preserved | [Review](archive/reports/wide-ep-hosted-intervention-20261107/REVIEW_PACKET.md). Synthetic readiness/simulation time only. |
| E-M1-012 broad regression | **577 PASS / 1 FAIL / 2 SKIP**, PARTIAL | Baseline-reproducible TestINV1_NoInlineClusterConservationSums; host warning counts 0 focused, 20 selected normal, 22 selected race, 40 broad. Their variation remains unresolved. |
| E-M1-013/014 | Configured CPU control transport; controlled discovery E0 and NO_CHANGE | [Control](archive/reports/wide-ep-real-control-20261107/REVIEW_PACKET.md), [bootstrap](archive/reports/wide-ep-real-bootstrap-20261107/REVIEW_PACKET.md). E1 used synthetic fixtures only; production ENABLE_D2 refused LIVE_READINESS_UNAVAILABLE. |
| E-M1-015 | Linux ARM64 vLLM 0.31 producer tests 20/20; separate native ZeroMQ utility RPC probe | [Review](archive/reports/wide-ep-native-producer-mac-linux-20261107/REVIEW.md). Identity/IPC is not model serving, physical restart, EP or KV-readiness proof. |

M0-001/002/003 and M1-001 retain their earlier bounded scopes. M1-002 and physical
M1-007 acceptance remain incomplete; G0 NOT_ACCEPTED. Do not reinterpret these
preparation results as complete Real/Hosted parity or deployed watch freshness.

## E-M1-016 — separate Kaggle NIXL diagnostic

Qwen3-0.6B FP16, two Tesla T4s, one prefill and one decode process. The retained
successful archive is `kaggle-1525-t4-cuda-import-evidence.zip`, not the earlier
failed bootstrap archives. Native evidence joins request/child/producer-engine
identity to one completed READ, **29,360,128 bytes**, zero new transfer/notification
errors and HTTP 200 with eight generated tokens. Runtime used Python 3.13.16,
torch 2.13.0+cu129, vLLM 0.31.0, NIXL 1.4.1 and UCX 1.22.0.

The selected UCX physical payload transport remains unresolved. This establishes
neither DeepEP nor Qwen Next hybrid-state transfer. There is no justification to
repeat Kaggle solely to resolve transport unless a later claim needs it. Full
provenance and original failure chain are in the [legacy register](archive/wide-ep-blis/EVIDENCE.md)
and preserved ZIP inventory; no old failure is converted to PASS.

## OLMoE physical experiments

Common qualified domain: `allenai/OLMoE-1B-7B-0924` revision
`6d84c48581ece794365f2b8e9cfb043c68ade9c5`, T4x2, FP16, TP1/PP1/DP2/EP2,
Triton experts and AGRS. The 199-wheel lock includes vLLM 0.31.0,
torch 2.13.0+cu130 and Triton 3.7.1. This wheel lineage is not proof that the
whole build equals the separate local vLLM commit or contains its producer patch.

| Result | Source | Physical finding and limitation |
|---|---|---|
| Model qualification | `cbed9137d07c7d2a68ba55b655273d297eb5b66b`, olmoe-v0.6.0 | Real expert shards, MoE kernels, NCCL collectives and two eight-token completions. Request ownership/KV lifecycle were not independently established yet. [Review](archive/reports/moe-kaggle-model-pass-20261122/REVIEW.md). |
| Owner reversal A-B-B-A | `f1acf515d012b33060ad39261770cad4d2aff311`, observation-v0.7.0 | Actual owners DP0-DP1-DP1-DP0; grants [32,1,1,1,1,1,1,1]; three owned KV blocks released and free population returned to 2236. [Review](archive/reports/moe-kaggle-observation-pass-20261122/REVIEW.md). |
| Routing/content comparison | `aaea832329e81a057769ed19298b2e06714e70ea`, routing-v0.8.0 | Different routing distributions with complete bounded collection. Approximately 599 vs 900 ms completion medians; cause unresolved. [Findings](archive/reports/moe-routing-comparison-audit-20261122-36ca5850/FINDINGS.txt). |
| Load/recovery | `433c7316829118cac726bf7998e64a89ba08d2b7`, load-v0.9.0 | 127 normal completions including preparation; 85 main offers. Backlog 1->10->22; 3.915958 s drain. maxseq=4 bound with waiting work; no observed KV refusal/token-budget exhaustion. [Findings](archive/reports/moe-load-audit-20261123-e65b60bf/FINDINGS.txt). |
| maxseq4/8 | `18b255594a6a1037c9c3d3e6f183ee5c4090348d`, load-sensitivity-v0.10.1 | Same frozen 85-offer trace; 404/404 total completions. Guards/native waiting decreased at 8. Collection PASS, not uniform performance dominance. [Findings](archive/reports/moe-load-sensitivity-audit-20261123-c32dd920/FINDINGS.txt). |
| Capacity B smoke | `1d274fcc12057fe1c6b91803fba8cef04128460e`, capacity-v0.11.0 | Eight main offers completed; no allocation refusal; minimum/final free blocks 2224/2236. No A, C0/C1 or four-GPU result. [Audit](archive/reports/moe-capacity-smoke-audit-20261126T183753Z-ee0cfcf2/AUDIT.json). |

### What the owner-reversal numerical check proved

The 4096 first-prompt assignments split 2030/2066 across ranks and were invariant
under owner reversal. For the first prompt layer, **262,144 FP16 values** were
checked: native combined output equalled the two partial contributions, mismatch
zero. Omitting the remote contribution changed 65,518/65,514 values in the
corresponding episodes. A rank without a local request performed real work that
contributed numerically to the owner's result. This is not a measured critical-path
delay, general all-layer numerical proof, rank-failure ablation or load result.

### The approximately 300 ms question remains open

Both content families produced 4096 assignments. Mean active experts per layer
were 31.75 vs 50.37. Completion medians were about 599 vs 900 ms. Added timed
observation work alone did not explain the difference; observed timed/control
differences were roughly -0.771 to +2.296 ms. This does not certify total observer
non-interference or identify active experts, padding, tiling, attention, clock/cache
effects or synchronization as the cause. No causal interpretation transfers to Next.

### Active-limit sensitivity is not a hardware-capacity proof

| Cell | Mean residence | Median | p95 | Drain |
|---|---:|---:|---:|---:|
| 4 observed | 11.262935 s | 9.993234 s | 19.500525 s | 2.274154 s |
| 8 observed | 10.504870 s | 9.623661 s | 22.098133 s | 1.817564 s |
| 4 reference | 11.118194 s | 10.001171 s | 19.503838 s | 2.277479 s |
| 8 reference | 9.751152 s | 10.741001 s | 15.071529 s | 1.783614 s |

By 100 s the 4 cells completed 82, the 8 cells 84; all drained later. Mean improved,
but observed p95 and reference median did not uniformly improve. Buffer sizing and
native KV profiling changed too (one-block capacity difference), so this was not
a pure admission-only intervention. Prefill/decode were combined in these engines.

## Integrity and unavailable claims

The capacity ZIP includes a retained erroneous source-prefix integrity classification
and its corrected receipt; both are preserved. See
[INTEGRITY_CORRECTED](archive/reports/moe-capacity-smoke-audit-20261126T183753Z-ee0cfcf2/INTEGRITY_CORRECTED.json).
Earlier profiler thread failure remains unresolved; later event-based measurements
do not establish its repair. None of the OLMoE results proves Next, FP8, DeepEP,
disaggregated NIXL, six-GPU D2 benefit, SLO superiority or BLIS accuracy.

## E-H200-002 — 2026-11-30 native observation CPU/source checkpoint

New bounded evidence: standalone V1 capturer construction contract, exact native
source patch application/compilation, request/row/ubatch and placement negative
controls, graph freshness receipts, query-gated pinned-copy ordering, NIXL partial
handle/release semantics, pre-reset GDN copy-plan boundary and sealed image context.
See [validation logs/hashes](native-observation-validation/README.md) and
[physical acceptance](NATIVE_OBSERVATION_QUALIFICATION.md). Synthetic CPU tensors,
AST-executed native methods and source hashes are not native GPU execution.
No H200 inference, image build, EP2 collective, physical FP8 work, hybrid continuation,
observer non-interference, SLO or D2 benefit has passed. Failed attempts are retained.
