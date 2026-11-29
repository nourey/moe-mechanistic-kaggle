# Scaling latency and later integration

## 2026-11-29 H200/OpenShift implementation update

Stage 1 contains no D2. Stage 2 must preload D2 before either matched arm; its actual start/readiness cost is outside the initial admission contrast. Six requested GPUs may mean eight reserved/billed on four-GPU nodes. No KEDA/LWS/controller, Real activation, autoscaling policy or startup-latency experiment was implemented in this change.

Current implementation/evidence: [H200 checkpoint](H200_IMPLEMENTATION.md). This dated entry supersedes only conflicting hardware, allocation and execution-status references in the earlier checkpoint below; scientific safeguards and earlier results remain in force. Exact earlier text is preserved in `archive/h200-20261129-before/`.

## Earlier documentation checkpoint — retained history (9c2e8fc)

Status: explicitly deferred physical/controller scope, not removed from the goal.
The immediate experiment keeps D2 fully resident and prepared while controlling
new-binding eligibility. No deployment, drain or autoscaler implementation is
authorized by this documentation checkpoint.

## What resident admission isolates

The measured response can include decision/command/commit delay, new request binding,
P/D preparation, per-group batching, cache/placement behavior and old D1 carry-in.
It excludes allocation, image/model load, group initialization and cold engine
startup by construction. Existing requests stay on their original group. Therefore
eligibility activation is neither arbitrary rerouting nor migration of existing
attention/GDN state.

Both matched arms allocate six GPUs. A better outcome can show capacity use or
eligibility benefit; it cannot alone demonstrate lower billable GPU time, startup-
aware savings or an economical scaling policy. D2-idle background work and shared
host/NIC/fabric effects must still be measured, not assumed zero.

## Later physical latency decomposition

After signal usefulness is independently established, measure provision/queue,
scheduling/placement, image download, model I/O, Core and EP startup, per-rank
serving readiness, NIXL/hybrid-state qualification, registration/discovery,
authority admission and first successful useful request. Effective readiness and
HTTP acknowledgment/publication are separate times. Different warm/cold states
need separate receipts and claims.

The required warning horizon must then cover the appropriate latency distribution
and uncertainty, not an assumed instantaneous scale-up. The frozen signal may
need a new, explicitly evaluated decision rule; do not claim the resident result
already solved cold scaling.

## Scale-down and ownership

Eligibility removal for new requests is not graceful drain. Later qualification
must show existing request completion, KV/GDN and transfer ownership release,
source holds/reservations, no duplicate/orphan lifecycle, endpoint/cache invalidation,
safe group termination and reset/restart incarnations. Test increasing and decreasing
demand and independent repetitions. The old CPU accounting and simulated DrainWaiting
evidence do not establish real-vLLM graceful drain.

## Controller integration

Reuse current supported llm-d benchmarking, routing and orchestration interfaces.
Do not revive deprecated WVA simply because historical mechanics used it. KEDA/HPA,
LWS/group lifecycle, permissions and fault policy are later bounded scopes. Keep
the complete EP group as the unit and protect against stale/partial membership,
old epochs and bypass paths. Any production ENABLE_D2 requires its own qualified
Real readiness/authority path; Hosted and fixture receipts are not substitutes.

## Return conditions

Reopen this scope when the owner accepts a frozen physical signal evaluation and
authorizes lifecycle testing on named infrastructure. Required inputs include
startup/warm-state definitions, safety/drain policy, SLO and cost objective, resource
and retry ceiling, access and spending approval. Preserve null/adverse results.
No thresholds, budgets or production integration decisions are silently approved.
