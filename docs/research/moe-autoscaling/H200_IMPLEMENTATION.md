# H200/OpenShift implementation checkpoint — 2026-11-29

Authority: explicit owner implementation request after documentation commit
`9c2e8fc28b6917dfad036699df25720cf18abe68`. This authorizes local implementation,
CPU/static checks, documentation and commit/push; **not GPU/cluster execution**.

## Current selection and allocation

Retain Qwen3-Next-80B-A3B-Instruct-FP8, immutable checkpoint revision
`c5f5f263bdd5cc134092897864e8905d8fe7b928`. FP8 is a scientifically relevant serving
regime, not merely a fit workaround. H200 memory now makes BF16/EP2 plausible
without increasing EP width; keep it as a separate precision comparison, subject
to actual residency/workspace qualification. No BF16 switch or precision effect
is approved by this implementation.

Owner facts supersede the initial six-H100 discovery proposal: OpenShift,
four full H200s per node, no primary MIG. Stage 1 uses P2+D1_2 on one node for
E0-A/B and discovery; Stage 2 uses P2+D1_2+D2_2 across two nodes for independent
validation/intervention, potentially eight billed/reserved GPUs. No D2 in Stage 1.
The H100/six-resident-group proposals remain historical below and in Git/archive.

Stage-2 matched arms both retain six GPUs, model residency and placement. Crossing
the node boundary for P-to-D2 changes NIXL/fabric/shared-resource exposure. It must
be qualified and retained in the validity domain, not confused with a placement-
invariant effect or inferred from Stage 1. All eight rank paths are required then.

## Implemented boundaries

| Component | Implemented | Unproven or blocked |
|---|---|---|
| `h200_research.contract/deployment` | Strict source/model/topology contracts; candidate scheduling gates; two-GPU group Pods with independent rendezvous; per-rank listeners; one EPP, Gateway/FailClose pool, private observation route; Stage-2 static D2 exclusion | Immutable derived/EPP/sidecar images, SCC/RBAC/CRDs/site values and actual controller behavior |
| `h200_research.model/runtime` | Pinned snapshot/hash preparation and tokenizer-bound corpus; in-image import/driver/fabric/UCX probe commands | No weights downloaded, image built or H200 kernel executed locally; optional native packages may be absent |
| `h200_research.native*` | Native AsyncScheduler/Worker subclasses preserve return values; acceptance, grants/frontiers, allocation/free results, host submission/application and actual V1 batch-row mapping; bounded nonblocking evidence sink | No qualified per-ubatch logical/physical expert routing, effective EPLB mapping, padded/tiled work, GPU completion or communication critical path |
| `h200_research.endpoint` | Private credential, fixed read-only worker snapshot RPC; no arbitrary method, no writer shutdown on snapshot | Not a readiness/eligibility/EngineCore-attestation API; actual frontend/process lifecycle still needs image/GPU verification |
| `h200_research.workload/replay` | Sealed open-loop E0-A/B calendar, natural EOS, explicit caps, client delay/censor/error ledger and hard in-flight/context/population bounds; direct four/eight rank-pair probes | Actual rank/transfer joins, complete native terminal/release accounting and pure-decode attribution need physical evidence |
| `h200_research.metrics/analysis` | Raw exact-listener metrics with fetch clocks; conservative TTFT/TPOT/accounting/coverage analysis; no automatic signal or bottleneck selection | Source timestamp/cross-host comparability, causal limiter, approved SLO thresholds and numerical overhead remain unknown |
| `h200_research.benchmark` | Pinned real RenderSpecification/RenderPlans reuse; no cluster activity, no standup/teardown | Not execution of the default benchmark sanity profile as E0; no full benchmark CLI lifecycle claim |
| `h200_research.operations` | Namespaced/run-labelled collection, command failures, Pod UID recheck; strict UID deletion plan and evidence ZIP/hash | Actual persistence, collector overhead, shutdown/GPU release must be measured |

Full commands, image/model pins, admin requirements and acceptance/stop conditions:
[OpenShift runbook](../../../deploy/openshift/h200/README.md).
Source lock: [runtime.lock.json](../../../deploy/openshift/h200/runtime.lock.json).

## Genuine mechanistic blocker

Pinned vLLM's `enable_return_routed_experts` checks in `vllm/config/vllm.py`
require ModelRunnerV2 and reject NixlConnector; Next DBO needs the V1 path.
The present package does not bypass that guard or substitute an eager/AGRS kernel.
Native capturer classes and modular DeepGEMM support are source opportunities,
not a qualified V1/DBO/NIXL request-to-ubatch-to-expert producer. A narrow
backend-specific producer and actual H200 correspondence/overhead checks remain
necessary for the full chain. Kernel/class presence alone cannot close it.

Functional physical qualification can be authorized first. Automatic reports remain
PARTIAL/BLOCKED for unknown physical links; full E0 discovery release is not minted
by the local tests. Do not change that status by hand to bypass missing evidence.
Keep grant, optimistic worker preparation, executed work, output application and
client delivery distinct. Unknown observations are null/UNVERIFIED, never zeros.

## Routing, SLO and scope restrictions

Stage 1's ordinary P/D EPP configuration is explicit queue/max-score routing;
it is not the earlier six-member shared authority/fixed picker. Its exact image
and loader composition, actual ownership/balance and policy freeze need review.
Stage 2's static E0 selector is not an atomic E1 gate. No accepted router authority,
picker, BLIS, sidecar or vLLM source was changed; Real live readiness and no-bypass
complete-group admission remain separate prerequisites for intervention.

Proposed primary SLO: valid terminal AND TTFT AND mean TPOT, with all planned
offers in the denominator and a fixed follow-up horizon. Numeric thresholds and
their external/D1-reference derivation remain owner decisions. Coalesced chunks
leave token timing unknown. No discovery-data fit, BLIS or controller is added.
The unresolved OLMoE approximately 300 ms content/routing effect remains open.

## Evidence and preservation

Executed CPU/static validation: **32 new tests, 176 total tests passed** in isolated
Python 3.14.10 with the documented legacy fixture import path and process-local
Git filename setting. Earlier default-context failures (five legacy fixtures)
are retained, not erased or repaired by changing old code. Both stage Kustomize
renders and actual two-stack benchmark RenderPlans passed. No local OpenShift
schema/server validator was available. Exact counts, commands and failures:
[validation report](h200-validation/README.md).

External review root on the original Mac:
`/Users/ayberk/.codex/visualizations/2026/10/29/01a1889a-6f18-73c1-b09b-01f7a2241cbf/h200-openshift-20261129/`.
It contains the 13-file pre-existing hash baseline, render attempts, command logs
and validation output. Public result receipts/source manifests are retained in
`h200-validation/` beside this file. No physical H200 result is present.

Before changing the active documents, exact pre-H200 copies and hashes were saved
under `archive/h200-20261129-before/`. The original `archive/SHA256SUMS` remains the
9c2e8fc documentation checkpoint manifest; verify those active-file entries against
that Git revision or the before-copies, not against intentionally updated live docs.
Existing raw evidence, failures, decisions and 13 unrelated dirty Qwen files are
preserved and excluded from this commit.

M1-002 IN_PROGRESS; M1-007 target physical Q unexecuted; G0 NOT_ACCEPTED.
No FD-001, protocol, SLO, allocation spending or GPU execution is silently approved.

## 2026-11-30 supplement — native observation producer implemented offline

The source-opportunity assessment above describes `eb1952f`; it is retained rather
than rewritten. The new [native qualification contract](NATIVE_OBSERVATION_QUALIFICATION.md)
records the implemented V1/DBO tape, execution-time logical/physical maps, native
EPLB boundaries, DeepGEMM work-layout witnesses, shared branch, NIXL handle lifecycle
and FA/GDN attribution. Fixed graph buffers, generation stamps and query-gated
pinned-host snapshots avoid treating old routing or host return as completed work.
The patch manifest pins 11 original/patched source files; image assembly verifies
them without modifying the local vLLM checkout or installing alternate backends.

This is CPU/source-contract evidence only. Native compilation, graph/DBO behavior,
real execution/dependencies, correct hybrid continuation and observation overhead
remain H200 gates. Full E0 discovery remains gated; a separately authorized bounded
`qualify-observation` path allows physical observation qualification first.
New receipts are in `native-observation-validation/`; historical `h200-validation/`
and its original counts/failures remain unchanged.
