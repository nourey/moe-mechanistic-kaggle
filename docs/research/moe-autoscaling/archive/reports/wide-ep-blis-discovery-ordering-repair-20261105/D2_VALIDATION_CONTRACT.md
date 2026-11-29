# Proposed future D2 validation contract

This is a decision contract for a separately approved eligibility component. No D2 eligibility state, epoch commit, picker or control transport is implemented in this gate.

## 1. Membership authority

Use one reviewed EPP authority incarnation bound to one configured datastore/provider lifetime and one qualified discovery source. DiscoverySnapshot supplies the current locally committed metadata set at generation G. It does not supply a claim that the Kubernetes API server, container or rank engine is live at that instant.

The real source configuration must establish which Kubernetes Reader supplies Pod Get and pool List observations, synchronization/watch health, and permissible source age. Missing/unknown source freshness fails closed. Numerical age tolerances remain unapproved. A cache insertion time or its50ms TTL is not an observation-age bound.

File/synthetic input remains explicitly unverified for a real Kubernetes witness. Nonempty PodUID alone cannot authenticate an arbitrary EndpointUpsert caller. A real verified-member domain must restrict its source adapters and must not mix unqualified direct metadata writers into that authority.

## 2. UID and generation binding

A future immutable decision receipt must bind at least:

- Authority incarnation and provider identity.
- Eligibility epoch E and expected-group digest.
- Committed local discovery generation G and the frozen pool configuration identity.
- Exact expected group/rank endpoint IDs, namespace, PodUID, address, port and role/group mapping.
- Supported readiness/incarnation evidence and explicit unsupported fields.
- Effective/publication timestamps with their actual clock domains when produced by the future component.

Generation G is local and conservatively advances even for no-op discovery mutations. It is not an eligibility version, timestamp or Kubernetes resourceVersion. It cannot be compared across datastore lifetimes. Each decision uses one copied snapshot for both ranks; it must not combine separate per-rank reads from different generations or retain mutable candidate pointers as historical evidence.

## 3. Fail-closed validation

Validate the expected D2 subset within the full six-endpoint pool. Both expected rank IDs must be present exactly once, have supported nonempty matching PodUID provenance, and match the pinned group/role/rank/address/port/configuration contract. The two-rank local deployment must match its expected Pod incarnation. Reject the complete group for a missing, duplicate, unexpected, stale, mixed-incarnation or partial member, unknown source status, missing required evidence, failed/pending resync or unsupported configuration.

Cached and uncached candidate lists are input hints. Validate their relevant members against the same current copied authority snapshot. A matching name/IP/port without the expected UID is insufficient. A historical snapshot can remain internally consistent after replacement; callers must obtain a current authority snapshot at the decision boundary rather than reuse it as a readiness lease.

PoolConfigured says that local pool configuration exists. ResyncRequired reports a pending failed pool resync. Neither flag certifies per-rank model/engine readiness. A partial snapshot is a legitimate observation of a partial set; the future validator must not upgrade it to a complete group.

## 4. Immutable eligibility epoch

Both role profiles must consume the same immutable (authority,E,G,expected-digest,member-records) decision tuple captured before target selection. They must not independently fetch live eligibility state. A concurrent commit cannot give P one epoch and D another. Existing bound D1 work must retain its original tuple and selected destination; revalidation of new admissions is separate from rerouting established work.

Current DiscoverySnapshot returns after releasing its read guard. Reading it and later publishing an eligibility epoch are two separate operations. This API alone does NOT establish atomic eligibility commit or atomic capture across both authorities.

A future kernel therefore needs a reviewed generation-fenced compare-and-publish/capture seam. One candidate is a datastore-held read fence which copies G and invokes a narrowly constrained authority callback. The callback validates expected E and membership, then publishes/captures the immutable tuple before a discovery writer can interleave. A stale expected E/G is rejected or retried. The joint operation must have one explicit lock order, for example discovery fence before authority state; callbacks must not re-enter datastore mutation/snapshot APIs. An ordinary check-then-commit after releasing the fence leaves a race and is insufficient.

This seam is proposed, not implemented. Do not claim the fixture-only identity join supplies it. The pinned plugin Handle currently does not expose DiscoverySnapshot. Typed per-runner provider injection, plugin registration and the embedded audit need separate review; no process-global lookup or independent second authority should be introduced as a workaround.

## 5. Qualification boundaries

| Layer | Later evidence required |
|---|---|
| CPU authority kernel | Atomic E/G compare-and-publish/capture, conflicting generation/epoch rejection, unsupported witness refusal, immutable record retention and negative concurrency tests |
| CPU real/Hosted runner integration | Common registration/provider injection, both P/D profile orders, complete composed candidates, one epoch across role selections, old binding preservation and independent fixed-picker behavior when that picker is separately approved |
| Kind | Actual watch/discovery synchronization, deployment/incarnation observations, stale/partial membership rejection through EPP and sidecar paths, control/adoption receipts and preservation of fake in-flight D1 bindings |
| GPU Q | Real six-rank residency, native DP2/EP2 participation, engine identities, per-rank inference readiness, actual NIXL transfer/notification/KV ownership and physical binding preservation |

PodReady is an asynchronous Kubernetes status condition. PodUID does not change on every container restart and does not identify a vLLM child or NIXL engine. None of these current CPU tests proves physical readiness, clock parity, collector overhead or performance fidelity.
