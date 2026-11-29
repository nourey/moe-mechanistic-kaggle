# Proposed natural reference deployment

## 2026-11-29 H200/OpenShift implementation update

Current executable candidate is in deploy/openshift/h200. Stage 1 has two independent EP2 Pods P/D1 pinned to one four-GPU H200 node; Stage 2 adds a resident independent EP2 D2 Pod on another node. Every group uses TP1/PP1/DP2 with two exact rank ports and its own rendezvous. Full GPUs, no MIG. Reference flags preserve natural mechanisms; immutable images/site inputs and physical activation are still unqualified. The earlier H100/six-group deployment discussion below is historical where allocation differs.

Current implementation/evidence: [H200 checkpoint](H200_IMPLEMENTATION.md). This dated entry supersedes only conflicting hardware, allocation and execution-status references in the earlier checkpoint below; scientific safeguards and earlier results remain in force. Exact earlier text is preserved in `archive/h200-20261129-before/`.

## Earlier documentation checkpoint — retained history (9c2e8fc)

Status: **PROPOSED / NOT PHYSICALLY QUALIFIED**. Owner chose model and topology,
not every setting below. Existing OLMoE/BF16-Qwen code is not this deployment.

## Owner-selected substrate

Six full H100 GPUs, provisionally 80 GB, no simulated duplication: P2, D1_2 and
D2_2 are separate TP1/PP1/DP2/EP2 groups with isolated rendezvous. Each DP rank
has its own request/scheduler/state ownership; both EP ranks cooperate in expert
execution. Exact GPU UUIDs, SKU, placement, NVLink/NVSwitch/RDMA paths and allocation
permission remain required inputs. A shared fabric/CPU/NIC can still couple groups.

All groups remain resident in both arms. D2 starts excluded; old D1 bindings and
transfers do not migrate. E0 discovery changes no eligibility. Startup/cold scaling
is outside this experiment. Readiness must distinguish Pod/discovery, Core identity,
model service, EP group execution and P/D hybrid-state continuation.

## Recommended reference, awaiting freeze

| Item | Proposed behavior | Reason / qualification |
|---|---|---|
| Model | Next Instruct-FP8, reviewed checkpoint pin | Final model/tokenizer/image must be sealed before execution |
| P backend | Version-matched DeepEP high-throughput + suitable native FP8/DeepGEMM path | Guide-supported pattern; Next-specific load not proven |
| D1/D2 backend | Version-matched DeepEP low-latency + suitable FP8/DeepGEMM, DBO requested | Keep realistic decode overlap; exact kernel and worker receipts required |
| Runner | Record effective P runner; DBO Next candidate uses ModelRunnerV1 | Forcing V2 with hybrid+DBO fails; do not switch runners silently |
| Prefix caching / chunked prefill | Retain enabled native behavior | Include reuse and actual processed work, not just offered tokens |
| Async scheduling | Retain supported resolved behavior | Record executor and in-flight batches; optimistic state is not completion |
| CUDA Graphs | Retain supported effective mode | P HT+DP2 is automatically NONE; D LL is a candidate for graphs |
| EPLB | Explicitly enabled proposal | Study pressure after local mitigation; standard FP8 method supports it in source |
| Redundant experts | Native zero initially; no invented extra memory budget | EPLB does not imply extra expert copies; any redundancy is an explicit factor |
| Shared expert | Preserve native fusion/stream choice and safety restrictions | EPLB with legacy HT/LL selects NO_OVERLAP in the inspected helper |
| Hybrid state | HMA and valid Next cache mode/layout | NIXL GDN path requires HMA and `VLLM_SSM_CONV_STATE_LAYOUT=DS` |
| NIXL | Real P/D transfer and explicit failure outcome | No silent full-prompt fallback; expected trailing-token work is different |
| MTP | Not silently enabled; source-qualified separate branch | MTP changes work/state/transfer contract; exact coexistence remains open |
| Thinking | Not in this Instruct checkpoint | Different checkpoint and workload domain, not enable_thinking on this model |

## Verified source constraints

- Native defaults: APC true, chunked prefill true, async resolved by guards;
  EPLB false, DBO false, redundant count zero. Thus enabling EPLB/DBO is an explicit
  research configuration, not a claim that all stock deployments use them.
- `config/vllm.py:700-761,3235-3275`: Next hybrid+DBO blocks V2; unset runner may
  fall back to V1. Explicit V2 validation fails. V1 source paths are candidates,
  not physical support for all combined flags.
- `config/compilation.py:1237-1253`: HT+DP>1 forces graph NONE. Do not disable D
  graphs simply to make a shared observer easier.
- `runner/shared_experts.py:80-121`: EPLB with legacy HT/LL disables shared-expert
  overlap for correctness. DBO and shared-expert overlap are distinct mechanisms.
- `quantization/fp8.py:795-846`: standard Fp8MoEMethod advertises EPLB; actual quant
  methods without support are rejected. Monolithic/modular and fusion are runtime
  choices, with different observability.
- Next rejects cache mode `all`; supported none/align paths differ. APC resolution
  normally uses align. Align tables/checkpoints are not token-linear KV bytes.
- DP>1 disables dynamic speculative-token-per-batch choices in favor of static
  counts (`config/vllm.py:1084-1100`). No universal V1 DBO+MTP ban was found in the
  bounded audit, which is not proof that the selected combination works.

## Reuse versus missing inputs

The llm-d Wide-EP guide provides P HT and D LL+DeepGEMM+DBO with multi-port ranks,
sidecar nixlv2 and NixlConnector. It targets DeepSeek and different image builds;
copying it does not qualify Next. Reuse benchmark existing-stack workload/reporting,
not a second CI framework. No job was dispatched by this task.

Before execution: immutable image digest and source/build receipts; compatible
CUDA/torch/NCCL/DeepEP/DeepGEMM/NIXL/UCX; pinned model files; sidecar/router config;
six rank endpoints (P 8000/8001, decode sidecar 8000/8001 -> serving 8200/8201 as
the proposed addressing contract); namespaces/access; resources and shared memory;
effective scheduler limits; graph/EPLB workspace memory; all-rank collection and
named GPU/spending authorization. No actual infrastructure addresses are invented.

Current DeepEP main and the pinned vLLM wrapper have different API/dependency
expectations. Do not install latest as a compatibility shortcut. Alternative
backends or runners are separate qualified regimes, not hidden fixes.

## Qualification output

Emit effective config plus instantiated runner/quant/experts/P-F classes; GPU and
group membership; actual EP forward; graph/DBO behavior; hybrid payload/continuation;
request/state accounting and shutdown. Missing producer/provenance is UNKNOWN or
BLOCKED. A Core nonce alone does not qualify inference or authorize ENABLE_D2.
