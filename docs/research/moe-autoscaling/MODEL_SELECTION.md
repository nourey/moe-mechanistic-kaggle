# Model, precision and topology selection

## 2026-11-29 H200/OpenShift implementation update

Primary FP8 selection is retained. H200 makes BF16/EP2 a plausible matched-width comparison (source-based per-rank weight floor ~76.4 GiB versus ~38.8 GiB FP8, before all runtime/cache/graph/workspace overhead). This removes the old need to conflate BF16 with EP4; it does not establish actual residency or justify silently changing the selected quantized serving regime. No new model or physical precision result is introduced.

Current implementation/evidence: [H200 checkpoint](H200_IMPLEMENTATION.md). This dated entry supersedes only conflicting hardware, allocation and execution-status references in the earlier checkpoint below; scientific safeguards and earlier results remain in force. Exact earlier text is preserved in `archive/h200-20261129-before/`.

## Earlier documentation checkpoint — retained history (9c2e8fc)

Status: primary model/topology owner-selected; exact runtime deployment unqualified.
Original [reconsideration](archive/conversation/2026-11-29-01a22757-fef9-7170-a996-7c2163469139.md)
contains the arguments and counterarguments. [Decision log](DECISION_LOG.md) records authority.

## Models and scientific roles

| Model | Architecture/domain | Role and limit |
|---|---|---|
| OLMoE-1B-7B-0924 | 16 MoE layers, 64 experts/top-8, FP16 T4x2 AGRS | Physically observed component; earlier findings stay valid in this domain only |
| Qwen3-30B-A3B | 48 layers, 128 experts/top-8, ordinary attention, no Next shared/GDN path | Earlier primary candidate; now a possible independent cross-architecture validation/control |
| Next-80B-A3B-Instruct-FP8 | 48 layers, 512 experts/top-10, one shared expert; 36 GDN + 12 full-attention layers | Owner-selected primary physical-discovery target, not yet qualified |

More experts do not automatically imply more per-token GEMM work or worse imbalance:
Next expert intermediate size 512 differs from Qwen30's 768. Sparse working-set,
kernel-shape, shared work and hybrid-state mechanisms are research opportunities,
not predetermined bottlenecks. The strongest objection is identifiability: more
mechanisms can make a trace harder to explain without improving prediction.

## Static weight residency, not runtime memory

The November 29 source audit read official tensor metadata/headers, not weight
payloads, and excluded MTP weights skipped by the main model. In the BF16 model,
the main-model count was 79,674,391,296 parameters; routed experts account for
77,309,411,328 and remaining replicated parameters 2,364,979,968.

Assumptions: TP1/PP1; routed experts sharded across EP; remaining weights replicated;
FP8 calculation includes retained BF16 values and FP32 scales. These are accounting
floors, not measured CUDA allocations:

| Candidate | Weight estimate per GPU | D1+D2 | P+D1+D2 |
|---|---:|---:|---:|
| Qwen30 BF16 DP2/EP2 | 29.9 GiB | 4 GPUs | 6 GPUs |
| Next BF16 DP2/EP2 | 76.4 GiB | 4 GPUs | 6 GPUs |
| Next FP8 DP2/EP2 | 38.8 GiB | 4 GPUs | 6 GPUs |
| Next BF16 DP4/EP4 | 40.4 GiB | 8 GPUs | 12 GPUs |

Attention/GDN cache, checkpoints, activations, graph pools, repacking, workspaces,
EPLB copies and communication buffers are excluded. Actual concurrency/context
headroom is unverified. BF16/EP2 is not a safe default on an 80 GB H100. H100 SXM
80 GB and NVL 94 GB are different physical inputs; no SKU is inferred from 'H100'.
TP2/DP2/EP4 is a different valid layout candidate and changes this accounting and
attention ownership; it must not be described as TP1/DP4.

Observed metadata inputs and selected local source hashes are retained in
[SOURCE_REVIEW_PROVENANCE.json](archive/SOURCE_REVIEW_PROVENANCE.json). That new
receipt is an explicit reconstruction of reviewed inputs, not an original HTTP
capture or a GPU residency result.

## Precision is a physical regime

Official FP8 uses fine-grained 128-block quantization. Weight precision does not
determine KV/GDN state dtype or communication payload dtype. FP8 can alter scale
handling, layout, kernels, routing values and native work. The official FP8 card
states its quality benchmark table comes from the original BF16 model; it is not
evidence of this FP8 deployment's output validity.

Avoiding quantization alone does not justify doubling GPU count. More resources
are justified if essential observation is unavailable in FP8, or a prespecified
precision/EP comparison needs them. FP8/EP2 versus BF16/EP4 changes precision,
ownership count, expert placement and collectives together. Isolate precision at
the same EP/layout when making a precision claim.

## Pins and validation boundaries

- OLMoE: `6d84c48581ece794365f2b8e9cfb043c68ade9c5`, fully hashed in repository model-pin.json.
- Earlier Qwen30 candidate: `ad44e777bcd18fa416d9da3bd8f70d33ebb85d39`.
- Reviewed Next FP8 metadata: `c5f5f263bdd5cc134092897864e8905d8fe7b928`.
- Reviewed Next BF16 metadata: `9c7f2fbe84465e40164a94cc16cd30b6999b0cc7`.
- Local source review: vLLM `db9527a46873454610df6dbedf79a36d6bf1a7f6`.

These source/checkpoint references do not freeze a final image or prove that a
wheel contains the reviewed source. Primary Instruct is non-thinking. A Thinking
checkpoint is a new model factor, not a prompt flag; exact FP8/MTP weights need
their own provenance and qualification.

Cross-architecture validation can use Qwen30 after signal definitions and
configuration-based normalization are frozen. Match precision/backend/layout
where possible. Retuning thresholds on its outcomes is adaptation, not independent
validation. Success on two models is not universal MoE generalization.

Primary sources: [Next FP8 card](https://huggingface.co/Qwen/Qwen3-Next-80B-A3B-Instruct-FP8),
[Next config](https://huggingface.co/Qwen/Qwen3-Next-80B-A3B-Instruct/blob/9c7f2fbe84465e40164a94cc16cd30b6999b0cc7/config.json),
[Qwen30 config](https://huggingface.co/Qwen/Qwen3-30B-A3B/blob/ad44e777bcd18fa416d9da3bd8f70d33ebb85d39/config.json).
