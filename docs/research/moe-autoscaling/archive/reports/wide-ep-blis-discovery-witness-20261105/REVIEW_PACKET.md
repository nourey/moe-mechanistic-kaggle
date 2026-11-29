# Bounded discovery-witness propagation

Disposition: PASS for Pod UID propagation and bounded CPU regression evidence. This is not readiness, freshness, stale-event protection or complete-group eligibility validation. External review pending. M1-002 IN_PROGRESS; G0 unapproved. No canonical tracker status was changed.

## Change

Exactly four approved files changed. Production changes add the optional PodUID types.UID field, copy pod.UID during rank expansion, preserve it in Clone, and compare it in Equal. Endpoint keys, names, ports and rank indices remain unchanged. No getter, provenance-approval flag, container map, scheduler behavior, Director hook, candidate-cache invalidation, control endpoint or eligibility gate was introduced. No constants were added.

PodUID is a value propagated from the supplied Pod observation. A nonempty field does not authenticate an arbitrary caller or prove live readiness. Empty means Pod-incarnation provenance unavailable; equality of two empty values is retained for non-Kubernetes compatibility and must not become a future eligibility proof.

## Tests and execution paths

| Requirement | Source path and test evidence | Result |
|---|---|---|
| Two ranks carry the same supplied UID and have distinct stable keys/ports | PodUpdateOrAddIfNotExist -> podUpdateOrAddIfNotExist -> upsertEndpoint; TestPodDiscoveryWitnessRankExpansion with UID and empty-UID cases | PASS |
| Clone all metadata including UID without aliasing labels | EndpointMetadata.Clone; TestEndpointMetadataPodUIDCloneAndMissingProvenance, existing TestEndpointMetadataClone | PASS |
| Equality detects UID-only change | EndpointMetadata.Equal; existing TestEndpointMetadataEqual extended by one UID case | PASS |
| Same-name/address replacement emits updates | TestPodDiscoveryWitnessUIDOnlyReplacementNotifies -> actual datastore upsert -> mock EndpointFactory.UpdateEndpoint; initial fixture produced zero update calls, final produces exactly two; repeat same UID produces no additional calls | PASS |
| Old retained metadata snapshot remains old while endpoint metadata changes | Same replacement test clones before/after and validates the only changed field is UID | PASS |
| Missing provenance/non-Kubernetes upsert | TestEndpointUpsertMissingPodProvenance and empty-UID expansion/clone checks | PASS |
| Existing behavior in relevant packages | Complete interface/datalayer (38), datastore (28), controller (14) top-level tests; total80 PASS, zeroFAIL/SKIP in final run | PASS |
| Stale-event rejection and UID-aware deletion | Source inspection only; no protective implementation or adversarial controller test | NOT IMPLEMENTED / NOT TESTED |
| Live rank readiness, engine identity, transport/EP or D2 eligibility | No runtime qualification | NOT TESTED |

Four new top-level test functions and one new UID equality subcase were added; 76 existing top-level functions also pass in the final relevant package run. Focused selection passed eight functions; it is a subset and is not added to80. The earlier offline cache setup failure and module-graph failure are retained independently from the actual pre-fix runtime assertion failure.

The factory in new datastore tests is the existing mockEndpointFactory. Update calls are directly asserted. This does not execute a real data-source collector, publish production telemetry, or prove a current readiness timestamp. Existing controller tests run fake local clients; no Kubernetes server was contacted.

## Authoritative fields inspected

Pinned k8s.io/apimachinery v0.37.1 ObjectMeta.UID (types.go:171-181) is system-populated and immutable for the object's lifetime. ObjectMeta.ResourceVersion is opaque (types.go:183 onward); neither UID nor ResourceVersion was treated as numerically ordered.

Pinned k8s.io/api v0.37.1 ContainerStatus.Name, ContainerID, RestartCount and Ready are named-container status observations (core/v1/types.go:3533-3574). ContainerID may be empty. RestartCount can reset to zero after lost kubelet state. Regular/init/ephemeral container statuses are separate fields. These can support a future explicitly scoped container-observation contract, but cannot establish vLLM API-child start, a rank process, an NIXL engine identity or EP participation. They were not added to rank metadata in this minimum UID increment. Container restart within the same Pod is therefore not detected by PodUID.

## Replacement, stale updates and late deletion

- A UID-only same-name replacement now differs in metadata equality and emits an update for both rank endpoints. This is executed CPU evidence.
- upsertEndpoint still accepts the supplied metadata without a source-order/expected-incarnation precondition (datastore.go:435 onward). A direct stale A-after-B Pod upsert can overwrite B's stored UID and associated fields. UID propagation is not monotonic event ordering. This is a source-derived consequence; no adversarial event-delivery test was executed.
- PodDelete(podName string) compares only metadata.Name and releases matching entries (datastore.go:401). After A is replaced by same-name B, a direct call with A.Name is indistinguishable from a request to delete B. Namespace/UID are not passed through this API. This is a source-derived API limitation, not proof that an ordinary delayed Kubernetes delete event takes that path with stale data.
- PodReconciler.Reconcile re-fetches the object by namespaced key before deciding to upsert/delete (controller/pod_reconciler.go:44-66). Its queued delete event does not directly pass the old tombstone Pod to PodDelete. A delayed old notification can therefore fetch current B. Existing passing controller tests do not establish adversarial replacement/deletion interleavings.
- NotFound and unready branches nevertheless call the name-only API (:57 and :101). An incarnation-conditioned repair needs caller/interface and lifecycle semantics beyond mere UID propagation. No such repair was attempted. Stop for scope review before changing controller/caller files or promising a stale-event safety guarantee.

A proposed next verification scope would add controller/pod_reconciler_test.go to inspect/reproduce actual current-object fetch versus late-event behavior, while retaining datastore tests. Any conditional deletion API repair must explicitly authorize controller/pod_reconciler.go, datastore interfaces/implementation and affected callers/tests. Do not choose lexicographic UID ordering or numerical ResourceVersion ordering as a shortcut.

## Future fail-closed readiness and cache requirements

The later registry must join expected group/rank identities to current discovery provenance, reject empty/mismatched/mixed incarnations, define freshness/source-order evidence, and revalidate cached candidate membership. Rank updates are sequential, not an atomic two-rank group snapshot. No cache generation, invalidation or membership epoch was added.

The existing endpoint object and collector/metrics state are retained on upsert; this patch emits an UpdateEndpoint notification and does not establish that old metric/attribute state is cleared. Existing data-layer Runtime.UpdateEndpoint dispatches an add/update event; production collector adoption was not tested by the mock.

A readiness witness, complete expected membership and safe old-binding treatment require a separately approved contract. No live engine identity, first-packet readiness or complete EP2 world can be inferred from PodUID or PodReady. No gate/control/picker/BLIS/benchmark changes occurred.

## Evidence and effort

VERIFICATION.json records exact final four-file and unchanged lock hashes. source.patch and source/ contain the full final diff and snapshots. baseline/ contains pinned originals. RANK_METADATA_RECEIPT.json contains the logged before/after two-rank metadata. All stdout/stderr and failed attempts are retained. COMMANDS.md documents reproduction and CACHE_RECOVERY.json records local-only dependency recovery.

The recorded interval from scratch PRECHECK creation to source receipt was about10.3 minutes, plus preceding source preflight and evidence packaging. Total interactive effort in this run was under one hour, below the eight-hour ceiling; this is elapsed session effort, not a claim of billed human engineering time. No commits, pushes, PRs, Kind, cluster, GPU or infrastructure operation was performed.
