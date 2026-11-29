# EPP request-path eligibility integration preflight

Disposition: AMEND / implementation BLOCKED on composition-contract selection. No source changes. Existing accepted discovery/authority source and locks are preserved exactly. M1-002 remains IN_PROGRESS; G0 remains unapproved.

## Verified baseline

/Users/ayberk/dev/llm-d-router, branch codex/wide-ep-d2-eligibility, base HEAD 3ee50d490cd99a5c7c1046b2171f4602e4c133b2. PRECHECK.json records all eight accepted source hashes, dependency locks and the exact pre-existing working tree. All match after this preflight. source.delta.patch is deliberately empty. No new source files, assertions or runtime eligibility/binding receipts were created.

The accepted atomic-kernel packet and relevant source diff were inspected. That kernel supports local CPUMetadata evidence only, never live inference readiness. The context loader reported no registered workspace CONTEXT/STATE pair; no canonical state files were changed.

## Supported capture path

- pkg/epp/requestcontrol/director.go:233-249 constructs InferenceRequest then calls RequestHeaderProcessor before flow-control admission, candidate lookup or profile selection.
- pkg/epp/framework/interface/requestcontrol/plugins.go:127-135 exposes RequestHeader(ctx, request) error.
- pkg/epp/framework/interface/scheduling/attributes.go:57-79 shallow scoped copies share the initialized attribute store; PutAttribute/GetAttribute/ReadRequestAttribute provide typed-key transport.
- pkg/epp/scheduling/scheduler.go:90-117 scopes each profile handler and runs the selected profiles with the same underlying request and candidate set. Both disagg stage orders reuse that store.
- pkg/epp/framework/plugins/scheduling/profilehandler/disagg/disagg_profile_handler.go:371 and :430 implement the decode-first and prefill-first paths.

An opt-in RequestHeaderProcessor can call the SAME injected Authority.Capture once, retain an immutable value in a request attribute, and make role consumers declare that key through Consumes. It must initialize the store before sharing, distinguish request objects/attempts rather than maintain a global map keyed only by RequestID, and refuse absent/invalid evidence. Consumers must not recapture the authority or overwrite an existing selected binding. These are source-feasible proposals, not implemented or runtime-proven integration.

The request capture precedes a potentially blocking flow-control admission. Its receipt must distinguish capture G/E from a later candidate observation. A delayed capture can be historical by scheduling time; candidate identities must still be checked against the retained value. Replacing it with an unreported fresh capture per role would violate the shared-epoch contract.

## Composition blocker

Director.runScreeners (director.go:768-803) gives EVERY screener an independent clone of the ORIGINAL endpoint list and intersects the outputs. Moving a whole-group screener last cannot make it see or repair another screener's partial result. Existing TestRunScreenersIntersectsIndependentSubsets confirms this generic behavior; it is not an actual new D2 integration test.

Source-derived counterexample, not a newly executed request receipt:

```
Original:         P0 P1 D10 D11 D20 D21
Authority screen: P0 P1 D10 D11 D20 D21
Peer screen:      P0 P1 D10 D11 D20
Intersection:     P0 P1 D10 D11 D20
```

The post-screener Admitter interface (plugins.go:120-125) returns ONLY error. Director invokes it at :309 and passes the unchanged local candidate slice to Scheduler.Schedule at :322. Returning an error rejects the whole request, including otherwise-valid P/D1 traffic. Returning nil leaves a partial D2 candidate set. This does not meet all requested invariants simultaneously. Mutating endpoint metadata, replacing D20 with a duplicate D1 entry, resizing a local slice header or rerunning peer screeners is not an acceptable normalization mechanism.

## Existing Filter alternative and its additional contract

A scheduling Filter is an existing supported extension (scheduling/plugins.go:60-63), so this is NOT a claim that the framework can never implement the requested behavior. SchedulerProfile.runFilterPlugins (scheduler_profile.go:153-199) applies filters SEQUENTIALLY, then scores and picks. An Admitter could retain a derived final-candidate restriction in the request, and a role Filter could remove all D2 on partial membership while retaining P/D1. That restriction is a per-request validation result, not a second eligibility authority.

However, a peer filter after the guard could again remove one D2 rank. SchedulerProfile.WithFilters/AddPlugins currently permit arbitrary ordering; there is no inspected generic terminal-completeness invariant. Proving this alternative requires an explicit restricted P/D profile construction/ordering contract or an extra framework enforcement boundary. It must not be presented as arbitrary-composition support from merely placing a plugin last in a test. This profile-contract choice is the amendment requested before implementation.

Existing bylabel.RoleFilter only reads static role labels (role_filter.go:80-95); it does not consume a request-local normalized membership attribute. No existing role handler behavior will silently supply that contract.

## Recommended smallest amendment: restricted CPU profile composition

Prefer an explicit opt-in CPU configuration using the existing Filter interface, with no Director or profile-handler framework changes. Proposed exact source allowlist (NOT edited, approval requested):

1. pkg/epp/framework/plugins/requestcontrol/screener/groupeligibility/request.go (new)
2. pkg/epp/framework/plugins/requestcontrol/screener/groupeligibility/request_test.go (new)
3. pkg/epp/requestcontrol/group_eligibility_integration_test.go (new)

The production file would contain typed constructor injection of the accepted Authority, one request capture, research screener, post-screener Admitter, readiness-witness validation and role-filter adapters. The supported CPU profile composition must be explicitly fixed/restricted: reuse existing P/D role semantics, ensure the group guard runs after any candidate-reducing role filters, and prohibit an unchecked later endpoint-reducing filter. The exact restriction and how the constructor enforces it must be accepted before implementation. No factory/runner registration or hidden global provider registry is proposed. If this cannot be enforced inside the three-file scope, stop; do not fall back to a documented-only ordering assumption.

Proposed ceiling: eight engineer-hours, including implementation, tests and review; this is not current authorization to start.

Required tests: initial exclusion; complete admission; missing/stale/duplicate/mismatched rank; synthetic witness missing/wrong-G/wrong-UID; independent screener cuts one rank and both D2 ranks are removed while P/D1 still completes selection; both disagg stage orders; shared G/E across role consumers; concurrent commit/capture; immutable old selected D1 destination; repeated request handling without a second capture; same RequestID on distinct requests does not share mutable state; deterministic test replay; configuration refusal when terminal guard/composition cannot be guaranteed; research-disabled regression. Reuse existing picker/test infrastructure; implement no production picker. Run discovery, kernel and request-control regressions and race detection.

CPU readiness witnesses must be explicit synthetic records tied to captured G, exact membership/UID digest and per-rank status/provenance. Missing, unverified or contradictory D2 readiness removes BOTH D2 ranks without converting PodReady into engine readiness. Readiness validation must not mutate E or independently implement admission state. Real witness production remains separate.

Stop conditions: need to change any accepted authority/discovery file, Director/profile-handler behavior, runner registration, module locks, sidecar or production picker; inability to guarantee profile-terminal completeness; inability to preserve valid P/D1; inability to prove one capture; need to invent source readiness/clock evidence; effort ceiling exceeded.

## Alternative amendment if a global final candidate set is required

If the owner requires all-or-none D2 in the Director's actual post-composition list BEFORE any profile executes, a role Filter is insufficient. An opt-in candidate-normalization return-value boundary is needed. Proposed exact alternative scope, requiring separate explicit Director/framework approval:

1. pkg/epp/framework/interface/requestcontrol/plugins.go
2. pkg/epp/requestcontrol/request_control_config.go
3. pkg/epp/requestcontrol/director.go
4. pkg/epp/framework/plugins/requestcontrol/screener/groupeligibility/request.go (new)
5. pkg/epp/framework/plugins/requestcontrol/screener/groupeligibility/request_test.go (new)
6. pkg/epp/requestcontrol/group_eligibility_integration_test.go (new)

That design must define a single finalization authority, order after all screeners, returned-slice ownership, optional/disabled compatibility and refusal of competing normalizers; do not introduce another independently intersected chain. It can then remove both D2 ranks and retain P/D1 before DataProducer/Admitter/Scheduler. No implementation of this broader alternative was made.

## Real / Embedded boundary

plugin.Handle (framework/interface/plugin/handle.go:29-64) exposes PodList identities and plugin lookup, not the required typed fenced discovery Source/Authority provider. runner.go:643 registers built-ins; this authority is not registered. embed.go:43-47 permits AfterRegister overrides, but :88-96 creates the actual datastore after that callback and then constructs the configuration. Registering an arbitrary external factory does not by itself establish that it receives the same current provider or authority instance.

A separately scoped provider/factory/runner review is needed for normal real and Embedded startup, including the external embedder's policy. This preflight did not inspect every external embedder policy and makes no parity claim. A directly injected CPU Director test can be genuine request-path evidence if labeled as such; it must not be presented as configured runner registration parity. No context-value hack or global state registry is proposed.

## Executed evidence

Only existing targeted tests were run. Both normal and race commands passed the same 18 top-level functions: 14 authority, three runScreeners, one Config.AddPlugins screener registration test. No failures or skips. Counts overlap; do not report 36 independent tests. Commands, pinned Go1.27.2 environment, complete stdout/stderr and exit codes are retained. Race success covers those exercised existing paths only.

No new request-path assertions, new epoch/binding receipts, KV-transfer evidence, real readiness evidence, deterministic picker, production ingress, Kind or GPU qualification was produced. The counterexample is a source-derived composition argument. The test evidence validates the existing API behavior and preservation, not a failed new integration implementation.

## Owner decision

AMEND: choose the restricted terminal role-filter contract (smaller, no Director edits) or authorize the global post-screener normalization seam (broader). Specify whether all-or-none membership must hold in the global Director slice or at each role's final pre-selection boundary. Keep real/Embedded registration outside this increment unless separately scoped. Stop here for review.
