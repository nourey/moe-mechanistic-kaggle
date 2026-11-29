# Proposed discovery identity and freshness contract

This defines required evidence for a future complete-group gate. It is not an implemented API, an accepted staleness budget or a claim of live qualification.

| Fact | Authority/meaning today | Remaining requirement |
|---|---|---|
| Endpoint ID | Namespace + Pod name + target-port position/rank; stable across same-name recreation | Do not confuse the lookup key with incarnation identity. Validate group, role, rank, address and port against expected members. |
| PodUID | Value propagated from the supplied Kubernetes Pod object's metadata.uid | Nonempty provenance is necessary for a real Kubernetes incarnation witness; field presence alone does not authenticate the caller or prove that the observation is current. Empty must be explicitly unsupported for a real verified-member decision. |
| Pod readiness | Observed PodReady=True and no deletion timestamp, as evaluated by IsPodReady | It is an asynchronous Kubernetes status observation. Preserve source identity, ordering and observation provenance. Do not treat it as independent per-rank inference or EP readiness. |
| Container incarnation | Named-container status can expose ContainerID, RestartCount and state; none is propagated by this increment | RestartCount is not a monotonic universal epoch and may reset. PodUID can remain unchanged across container restarts. Child PID/start and vLLM/NIXL engine identity require additional authoritative evidence. |
| Discovery freshness | Current datastore membership is the latest applied local state, which can regress in the reproduced cross-controller ordering | Establish a shared ordering/fencing rule across all writers and pool resync. Define source liveness and observable staleness. Local insertion time is not Kubernetes observation time. |
| Candidate-cache freshness | Time since cached lookup, on the hosting clock | TTL is not a readiness lease or a bound on source-observation age. A fresh lookup can read a stale datastore. Revalidate against the authoritative committed discovery witness. |
| Rank ready to receive inference | Not established by metadata propagation or these tests | Later Q must validate rank HTTP identity, model residency, native DP/EP participation, KV/transport endpoints and actual traffic. GPU residency/collectives/NIXL require physical qualification. |

## Required future witness

For the selected single authority, define an immutable observation containing:

- Authority incarnation and a committed local discovery generation, with its source kind.
- Expected group/rank/member identities, endpoint keys, PodUIDs and observed addresses/ports.
- Readiness/deletion observations and the source object versions, carried opaquely.
- Source-observation and publication times with explicit clock domains when available, plus source synchronization/liveness evidence.
- Explicit missing/unsupported fields, including container/process/engine identity.

The generation must be assigned by the authority's validated application order. Do not numerically or lexicographically order Pod UIDs, or compare Kubernetes resourceVersion as a universal integer across objects. A local generation attached after an out-of-order write does not repair the ordering defect.

The initial topology has one Pod per two-rank group. Both ranks must join to that group's expected current Pod incarnation, while their endpoint/rank identities remain distinct. Independent group membership must not collapse P, D1 and D2 into one collective world.

## Admission and binding requirements

1. A binding captures one immutable eligibility epoch and committed discovery witness before either role profile selects a target. The eligibility version and discovery generation are distinct concepts; the witness must relate them explicitly.
2. Compare every candidate with that captured authoritative member record. Cached endpoint pointers and equality of unknown UIDs are insufficient. Reuse the existing per-request scheduling metadata clone where applicable, and preserve copied receipt identity values rather than retaining a mutable raw-cache endpoint as a historical binding record.
3. A missing, stale, duplicate, mixed-incarnation, unready or unsupported D2 member excludes the complete group. An in-progress resync or unestablished source-freshness condition cannot certify readiness. Numerical freshness limits remain an owner/qualification decision, not invented values.
4. The composed candidate set must remain complete after screening and role filtering. Existing Admitter can reject a bad screened set; downstream filters/pickers need a reviewed restricted recipe or an explicit final validation boundary.
5. New discovery observations and commits must not reinterpret established D1 bindings or transfers. Fail-closed new admission is separate from terminating, migrating or rerouting old work; no such lifecycle policy is approved here.
6. Matching PodUID and PodReady is insufficient when the required container/engine incarnation or rank readiness evidence is unavailable. The gate must report unsupported evidence rather than fabricate it.

## Real versus embedded boundary

The real authority can observe Kubernetes metadata through its discovery source; it still needs ordering and source-liveness guarantees. File and embedded synthetic endpoints need a separately typed witness and must not claim genuine Kubernetes UID provenance. A deterministic fake UID may be a test identity only if explicitly labelled as synthetic.

Real wall-clock and Hosted simulated times must carry separate clock-domain labels. This gate tested an injected cache clock only, not full Real/Hosted runner parity. Later CPU parity tests must exercise common registration, supported source adapters, capture/commit boundaries, both P/D profile orders and immutable binding receipts. Later Kind qualification tests the deployed watch/routing path; later GPU Q establishes physical rank/EP/KV readiness. None was executed here.
