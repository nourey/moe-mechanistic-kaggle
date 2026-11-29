# Hosted E0 dependency and fence audit

Scope: pinned router 3ee50d490cd99a5c7c1046b2171f4602e4c133b2 plus preserved accepted changes and this increment. This is a CPU source audit and tested runtime contract; it certifies no physical inference readiness, E1 safety or Real/Hosted parity.

## Construction and bootstrap

BLIS Gateway.Start creates its runtime only after cluster engine construction. Config.Check validates the authoritative StaticPodHost and copies explicit engine/rank/resource state into HostedE0V1. HasSim, non-warming routable lifecycle, positive matching per-rank KV capacity and one actual allocated GPU supply the simulated witness. This is broader than engine existence and is explicitly labelled simulated-engine-state-v1. CP-001 remains unchanged.

pkg/embed.New first runs Check, then deep-copies the staged value. runner.Embed creates its own datastore and invokes PrepareResearch before parseConfigurationPhaseTwo. The adapter reconciles the three explicitly versioned synthetic Pods through the existing PodReconciler, checks all six explicit rank identities against discovery and returns that exact datastore as Source. Factory creates the single authority. Bootstrap validation creates no second authority. No factory waits for discovery, creates an identity, accesses a network service or draws random values. Bootstrap has no retained host callback.

The synthetic: incarnation prefix in EndpointMetadata.PodUID is the existing versioned synthetic-adapter identity domain, not a Kubernetes API UID. The schema, bootstrap scope, provenance and per-decision rank receipts retain this distinction.

## Fenced request closure

Authority.Capture holds the datastore discovery read fence, clones the snapshot, then acquires the per-authority mutex. Validation, metadata comparison and hashing are synchronous memory operations. No command is exposed by embed.Router and the Hosted adapter accepts only E0 receipts.

RequestPath.RequestHeader captures once. Its ReadinessSource is nil in this Hosted E0 binding; Factory rejects retaining a non-nil Hosted readiness callback. E0 policy already excludes D2. E0 does not test a hypothetical readiness callback for E1. Header/screener/admitter passes use the same accepted RequestPath. Unknown request hooks are rejected by the existing LoadProfiles restrictions.

sealedRoleProfile.Run holds the discovery read fence across delegate.Run. Its closure is:

- Existing bylabel.RoleFilter, optional bylabel.Selector: metadata/label reads only.
- Loader-injected utilization.Detector.Filter: endpoint metrics/attribute reads, hosting.Since -> Runtime.Now, arithmetic and slice construction. Its separate Saturation/maybeLogStaleEndpoints path is outside this profile closure. Filter's existing fail-open behavior cannot reintroduce D2 because the private eligibility guard follows it.
- Private roleGuard: reads the captured request and supplied current discovery snapshot; metadata comparisons and copied role receipts. It does not re-enter Source.
- No scorers. Arbitrary scorers/pickers or extra request hooks are refused. The sealed profiles are the exact accepted RequestPath.Profiles objects.
- Existing MaxScorePicker with exactly one endpoint: in-memory stable sort, runtime-local counter and rotation. RandFor uses Hosted Runtime.Local/Rand; counter locking covers no yield or external work. No new picker or independent per-role cursor is implemented.
- Existing scheduler wrappers record metrics/diagnostic durations and use the normal uninitialized/no-exporter tracing path of Embed. Embed does not initialize a tracing exporter. Diagnostic wall-clock durations are not simulation time or experiment telemetry. Arbitrary externally injected logger callbacks are refused in Hosted E0. Out-of-band process modifications installing a third-party synchronous telemetry provider are outside the tested BLIS executable contract.

The local mutexes cannot be held by a parked competitor in this audited closure: the BLIS runtime passes a single baton and none of these closure operations invokes Runtime.Go, Every, Park, HTTP, a timer wait or discovery mutation. This is a source-based argument plus actual coroutine completion/replay/shutdown evidence, not a claim inferred from the race detector.

## Outside the role fence

The disaggregated profile handler/always-disaggregate decider only compose the selected roles and publish existing routing headers. Default parsers are pure request/response transformations. Loader-created FCFS/fairness/static-limit/band policies are inert with flow control disabled; enabling flow control is refused before the bootstrap callback. Generic data-layer defaults are existing metrics source/core extractor. Their background polling uses Hosted Runtime.Every and synthetic HTTP to modelServers, outside request role selection. Every schedules/parks its child and returns to the caller; it does not park the parent holding a discovery mutation lock. No child may invoke a research capture while its parent is registering endpoints. The actual progress tests cover construction, endpoint reconciliation, request routing, polling and cancellation under the DES baton scheduler.

## Refusal boundaries and evidence

Both plugin policy layers now permit group-eligibility conditionally. The factory still refuses absent/wrong bootstrap and non-nil Hosted provider callbacks. Loader closure restrictions reject unaudited dependencies and retain sealed profiles. No alternate global state, authority or BLIS-side D2 routing filter exists.

Tests cover actual loader construction in both stage orders, final candidate receipts, invalid provenance/membership, unknown dependency/scorer/profile bypass, D1 loss, actual BLIS progress and zero live coroutines at shutdown, repeated deterministic runs, native Qwen .31 D2 engine residency and race detection. Bootstrap-disabled external overlay fails the actual BLIS positive test at runtime. This negative control does not advance E and changes no source file.

D1 loss currently aborts BLIS with an explicit unclassified unsupported-capture error. It does not return a normal classified per-request rejection. The abort is the demonstrated fail-closed behavior, with no D2 dispatch; recovery/continuation is not implemented.

Live Real bootstrap, E1 commands/readiness, fixed independent role cursors, mutation while a request coroutine is parked under a discovery fence, dynamic engine replacement, physical transfers and GPU parity remain outside this approval.
