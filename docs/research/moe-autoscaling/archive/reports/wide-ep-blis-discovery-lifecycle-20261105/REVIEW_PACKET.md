# Discovery lifecycle consistency gate

Disposition: PARTIAL / SCOPE BLOCKED. Five new test functions pass and two fail, with four failing subcases. No production repair was made. Failing regressions remain present. M1-002 remains IN_PROGRESS and G0 remains unapproved.

## Preserved source

- Checkout: /Users/ayberk/dev/llm-d-router.
- Branch: codex/wide-ep-d2-eligibility.
- Base HEAD: 3ee50d490cd99a5c7c1046b2171f4602e4c133b2.
- All four accepted discovery-witness source hashes still match exactly, including the two accepted test files. The module locks and PodReconciler production file are unchanged.
- This gate changes only pkg/epp/controller/pod_reconciler_test.go, adding focused CPU tests and helpers. Incremental SHA256: e84e6f058400ed8b4e527b70e3a80eacd9a1a45cc076c9120dcef8236f110b0e.
- incremental.patch is this gate's exact one-file patch. cumulative.patch includes the accepted four-file patch plus this new test-file change. before/ preserves the complete pre-gate source state.

## Test execution

The retained Go1.27.2 darwin/arm64 toolchain ran with GOTOOLCHAIN=local, GOWORK=off, GOPROXY=off, GOSUMDB=off, GOFLAGS=-mod=readonly, GOENV=off, CGO_ENABLED=0 and GOMAXPROCS=4. Exact cached dependencies from the preceding accepted UID increment were reused; no network acquisition or module declaration change occurred.

Command:

```sh
/private/tmp/host-gate-recovery-20261104.xUzvU8/downloads/golang.org/toolchain@v0.0.1-go1.27.2.darwin-arm64/bin/go test -p 2 -count=1 -v ./pkg/epp/controller -run '^TestPodDiscoveryLifecycle'
```

run_go.py and lifecycle-pre-repair.json record the complete command, environment, cwd, exit1 and elapsed62.85 seconds, including compilation. lifecycle-pre-repair.stdout/stderr retain the complete output. No assertions were weakened or skipped. Full package regression, race detector, Kind, API server and GPU execution were not performed after reaching the scope stop. The preceding task's80 passing functions are historical accepted evidence, not additional executions in this gate.

| Test | Outcome | Actual evidence |
|---|---|---|
| TestPodDiscoveryLifecycleDelayedKeysUseCurrentPod | PASS | Delete A and create ready B at the same name/address; processing the old namespaced key twice re-fetches B and retains B on both ranks. No UID is carried in ctrl.Request. |
| TestPodDiscoveryLifecycleCurrentRemoval | PASS, two subcases | Current unready Pod and current NotFound each remove both ranks from the actual datastore through PodReconciler. |
| TestPodDiscoveryLifecycleCacheDoesNotVerifyCurrentMembership | FAIL, two subcases | After normal reconciliation, the optional cached locator returns A while the datastore is empty/unready or contains B. Advancing the controlled clock beyond TTL refreshes to the datastore result. |
| TestPodDiscoveryLifecycleInPlaceUpdateChangesCachedObject | PASS | Without an intervening removal reconcile, same-key replacement updates the same endpoint objects; an existing cached reference reads B, while a previously copied UID remains A. The cache is not an immutable binding witness. |
| TestPodDiscoveryLifecycleMissingUIDStaysUnverified | PASS | An empty supplied UID remains empty after fake-client fetch and normal Pod reconciliation/rank expansion. |
| TestPodDiscoveryLifecycleQueueSerializesSameKey | PASS | The pinned client-go typed workqueue does not dispatch a dirty same key again until Done. This is queue behavior, not a live Manager test. |
| TestPodDiscoveryLifecyclePoolResyncOvertakesPodRead | FAIL, two subcases | Actual PodReconciler and InferencePoolReconciler share the real datastore. A delayed older Pod read overwrites or deletes a newer pool-resynced incarnation. |

Top-level counts: 5 PASS, 2 FAIL, 0 SKIP. Four failing leaf cases belong to those two failing functions; do not sum parent and child failures as independent tests.

## Reproduced cross-controller defect

The test uses a local controller-runtime fake client as the object store. A Reader wrapper first performs a genuine Get against that store, then pauses delivery of its result using channels. It never fabricates an old object or calls Pod upsert directly. While the old Pod reconcile is paused, the fake object store is changed to same-name/same-address Pod B, and the real InferencePoolReconciler processes a selector change from group=d2 to group=d2,role=decode. Both selectors select the same Pod; both target ports remain8000/8001. B's ready status is a synthetic fixture input representing a Pod that has become ready; the fake client does not model API-server status enforcement, model loading or time to readiness.

The pool reconcile calls Datastore.PoolSet -> podResyncAll and reads B from the object store. Both datastore endpoints are asserted to contain UID B before the older Pod reconcile is released.

Observed results:

| Earlier Pod read | After newer pool resync | After older Pod reconcile resumes |
|---|---|---|
| Ready Pod A | [pod-b,pod-b] | [pod-a,pod-a] |
| NotFound, observed after A deletion and before B creation | [pod-b,pod-b] | [] |

The first path reaches PodUpdateOrAddIfNotExist -> upsertEndpoint, which has no source-order precondition. The second reaches PodDelete(req.Name), which has no namespace/incarnation precondition.

PoolSet holds ds.mu across its resync, but the PodReconciler fetch happens outside that synchronization. Its later upsert only takes ds.mu long enough to copy the pool pointer. The lock does not serialize the source read and its application across the two controllers.

Same-key workqueue serialization does not prevent this interleaving: Pod and InferencePool have separate controllers and queues. Controller-runtime v0.25.2 creates a queue per controller; the worker calls Done for that controller's item. Source snapshots for controller-runtime and client-go are retained under dependencies/.

This is an executable code-path reachability result under an explicitly controlled ordering. It is not a claim that a live Kubernetes deployment exhibited the race or an estimate of its frequency. The reproducer requires a pool resync triggered by selector change. It does not establish the same failure under a permanently frozen pool with no resync. No replica or GPU topology change occurs in the fixture. Do not silently declare pool mutation excluded from the research domain; freeze or qualify that condition explicitly.

## Candidate-cache finding and its limits

Runner.initAdmissionControl wraps the locator in CachedEndpointCandidates with a50ms TTL only when FlowControl is enabled (runner.go:1087-1100). The pinned registration default is false (runner.go:846). These tests explicitly instantiate that same cache class; they do not boot the full runner or assert that an unselected research configuration enables it.

The test clock overrides Now and disables background cleanup; time advances explicitly. No wall-clock or GPU latency is inferred. It establishes cache behavior within a TTL window, not whether a real GPU Pod can restart, reload and become ready within50ms.

For an unready Pod, the datastore is empty while cached candidates still contain A. For deletion/recreation with an observed removal, cached old endpoint objects can outlive the removed objects' datastore membership and disagree with current B. Cache expiry then refreshes the list. With in-place replacement, cached object references instead change UID without a new cache entry. Both behaviors rule out treating cached entries as immutable/current verification receipts. Director.toSchedulerEndpoints already calls scheduling.NewEndpoint, which clones metadata (director.go:569; framework/interface/scheduling/types.go:117). The raw-cache mutation test does not show that an existing RequestContext binding changes. Reuse that existing clone boundary when defining a binding witness rather than assuming no metadata copy exists.

The cache is documented as a TTL optimization. Its red test checks a stronger freshness property needed by a future verification gate; it is not evidence that TTL caching violates its own documented contract. No current verified-D2 state or complete-group eligibility API exists here, so these tests do not show that an implemented D2 gate actually admitted a stale rank.

## Why implementation stopped

A controller-only correction cannot turn cached locator output into a current-membership witness. Correcting that property needs a separately approved cache invalidation/revalidation boundary, or an authoritative group witness that treats cached candidates only as hints. Editing candidates.go or implementing a registry/gate is outside this task's four-file repair allowlist. No workaround clearing UID, mutating detached endpoint objects, shrinking TTL, disabling FlowControl, comparing UID/RV values, or adding readiness labels was made.

The cross-controller race is a separate reproduced defect. No repair was attempted after the combined gate reached the cache/freshness scope boundary. This report does not assert that repairing the race alone is impossible within the original four files. A separately reviewed repair must serialize/fence source reads and their application across Pod reconciliation and pool resync; a second Get by itself leaves a new read/apply race.

## Other discovery sources

The embedded adapter SetEndpoint creates synthetic Pod objects without Kubernetes Pod UIDs and invokes the router's PodReconciler. RemoveEndpoint deletes the fake object and reconciles the key. The adapter's contract says calls are serialized by its host. These facts are source inspection, not new full embedded-runner test evidence.

File discovery constructs EndpointMetadata directly with no PodUID. Its ordinary upsert/delete semantics remain unchanged. Neither a synthetic object nor file endpoint is promoted to verified Kubernetes provenance. No source in this gate infers a rank process or NIXL engine incarnation from a Pod UID.

See FRESHNESS_CONTRACT.md for the future gate's required identity/freshness boundary and SCOPE_AMENDMENT.md for the proposed next review scope. No milestone or canonical decision status was changed.
