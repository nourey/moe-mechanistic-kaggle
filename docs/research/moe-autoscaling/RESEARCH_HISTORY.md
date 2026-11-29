# Research history and evolution

## 2026-11-29 H200/OpenShift implementation update

After the preserved H100/six-group proposal, the owner confirmed H200/OpenShift and four GPUs per node. Implementation now targets four-GPU discovery first and six-GPU independent validation later. Earlier six-resident D2 reasoning remains applicable to matched intervention arms, not the initial discovery allocation. Original decisions and rejected alternatives remain in the before-snapshot and Git.

Current implementation/evidence: [H200 checkpoint](H200_IMPLEMENTATION.md). This dated entry supersedes only conflicting hardware, allocation and execution-status references in the earlier checkpoint below; scientific safeguards and earlier results remain in force. Exact earlier text is preserved in `archive/h200-20261129-before/`.

## Earlier documentation checkpoint — retained history (9c2e8fc)

This is a dated synthesis with links to original material, not a replacement for
it. The [archive](archive/README.md) preserves the accessible conversation projection,
prompts, detailed reviews, superseded proposals and prior canonical Markdown.

## Original motivation and bounded mechanics

llm-d issue [#1525](https://github.com/llm-d/llm-d-autoscaling/issues/1525) asked
how complete Wide-EP serving groups should be scaled using suitable metrics.
Earlier work distinguished request/rank pressure from expert work and investigated
whole-group routing and lifecycle mechanics. The historical issue archive contains
371 indexed records; its existing locator is retained rather than recursively
copied or treated as current instruction. WVA-era prototypes are not a mandate to
revive deprecated infrastructure.

The BLIS direction sought to reduce repeated GPU experimentation: calibrate a
mechanistic simulator on D1-only measurements, freeze it, and predict marginal
D2 SLO-goodput before treatment. CPU/native/host work then established construction,
KV source/destination ownership, landed-but-unadmitted state, scheduler phases,
terminal receipts and deterministic eligibility mechanics. November 7 records
show Hosted E0/E1 and controlled Real E0, while retaining a broad baseline failure.
These were engineering achievements within CPU scopes, not GPU fidelity.

Original canonical records: [roadmap](archive/wide-ep-blis/ROADMAP.md),
[decisions](archive/wide-ep-blis/DECISIONS.md), [evidence](archive/wide-ep-blis/EVIDENCE.md).

## Physical preparation and the Kaggle NIXL diagnostic

Offline benchmark work produced six-rank and later four-GPU candidates, existing-stack
runner plans, isolated manual Actions preparation and reviewed infra patches.
Rendering was eventually run with Python 3.14; manifest/render success never meant
allocation or physical inference. Maintainer authorization, images, models, network
and G0 inputs remained separate.

Kaggle T4x2 first hit environment bootstrap/import failures. A later small Qwen
FP16 P/D diagnostic completed one 29,360,128-byte NIXL READ and an eight-token
response. The physical UCX payload path remained unresolved. This was E-M1-016,
not EP2/DeepEP qualification. Failed archives are preserved alongside the success.

## Mechanistic reformulation and Stage 1

The question became whether a smaller physical state/transition representation
preserves ownership, allocation and execution dependencies across conditions.
Stage 1 explicitly separated deterministic transitions, hidden information and
genuine variability; a stochastic model was not mandatory. Aggregate agreement
with incorrect physical ownership counted as failure. Conditional replay using
observed routing/output lengths was distinguished from independent prediction.

Preserved [Stage 1 contract](archive/wide-ep-blis/STAGE1_STATE_TRANSITION_CONTRACT.md)
and [measurement plan](archive/wide-ep-blis/STAGE1_EP2_MEASUREMENT_PLAN.md) retain the
six-GPU pre-calibration conflict instead of silently rewriting the old protocol.

## OLMoE on T4x2, November 21-26

OLMoE offered a feasible physical component on the available GPUs. Environment,
kernel, NCCL, storage and model stages were separately qualified, with failures
and profiler uncertainty retained. Real FP16 DP2/EP2 inference preceded the
owner-reversal experiment. That experiment joined request/KV ownership to routing
and numerical remote expert contribution. It established that a request-idle rank
can perform consequential expert computation.

Routing discovery and a held-out content comparison then observed a roughly 300 ms
completion difference. Equal token/assignment counts were not equal physical work;
its cause was deliberately left open. A load/recovery trajectory found a binding
maxseq=4 guard. Matched maxseq4/8 collection changed admission and waiting without
uniform latency dominance. The later four-GPU-capable harness was only physically
smoked in two-GPU B. Exact evidence and limitations are in
[PRIOR_EXPERIMENTAL_EVIDENCE](PRIOR_EXPERIMENTAL_EVIDENCE.md).

## H100 access and Qwen model reconsideration, November 29

The owner reported H100 access and prioritized physical mechanism discovery and
validation; BLIS was removed from the active method. This is a change of research
strategy, not a claim that prior simulator findings were wrong or that a production
GPU allocation has been verified.

The first H100 recommendation favored Qwen3-30B-A3B BF16 for observer continuity,
simpler cache semantics and lower residency requirements. The owner challenged its
scientific emphasis. Reconsideration recognized Next's higher sparsity, shared
work, GDN/attention state and FP8 paths as valuable mechanisms rather than reasons
to avoid the model automatically. The owner selected Next-80B-A3B-Instruct-FP8,
six H100s and three independent EP2 groups.

Original [initial recommendation](archive/conversation/2026-11-29-01a22741-b050-75f3-b717-1adc0ecc1f20.md)
and [reconsideration](archive/conversation/2026-11-29-01a22757-fef9-7170-a996-7c2163469139.md)
are preserved together. The interrupted BF16 Qwen migration is uncommitted work,
not accepted Next support.

## Full-regime revision and current boundary

The initial narrow load staircase was retained as a controlled component, then
expanded with heterogeneous E0-B and explicit runtime interactions. Natural
optimizations must not be disabled merely to recover old hooks. DBO/runner guards,
HT graph restrictions, EPLB/shared-overlap interactions, graph-safe observation,
speculation and prefix reuse are now explicit dependencies.

The [first A/B design](archive/conversation/2026-11-29-01a22765-1b5f-7d03-aa48-06f26cd1e66f.md)
and [full-regime revision](archive/conversation/2026-11-29-01a22773-54e6-7cc0-b2c5-e9f459b81372.md)
remain originals. EPLB-on/DBO and exact workload settings are proposals, not new
physical results or approvals. This documentation task preserves the checkpoint
before implementation. [Progress](RESEARCH_PROGRESS.md) and [open questions](OPEN_QUESTIONS.md)
define the next boundary.
