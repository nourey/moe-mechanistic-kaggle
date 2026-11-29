# Real E0 bootstrap and authoritative discovery binding

## Result and implementation

The configured Real runner qualified three expected Kubernetes Pod identities and six rank endpoints against its own locally applied datastore generations in a controlled CPU fixture. Both configured P/D stage orders began with empty discovery, refused readiness and route selection until complete, and exercised loopback NO_CHANGE at G4/E0. The command reached the shared Authority.Commit, kept E0, and left D2 excluded. Production ENABLE_D2 returned LIVE_READINESS_UNAVAILABLE.

Five files carry the incremental patch. The accepted Authority, RequestPath, Hosted transport and picker source are unchanged. The runner loads the operator record before starting controllers. Plugin construction uses a source wrapper tied to that runner's datastore and proceeds without waiting for discovery. The factory creates one authority with the expected membership and a fresh authority incarnation. CPU tests confirm pointer identity across the configured binding and HTTP listener. File discovery, standalone selector mode, leader election and programmatic bootstrap substitution are excluded from this production mode.

The datastore publishes an optional single observer at initialization and after every locally applied mutation while the discovery write fence is held. The observer validates the copied snapshot and publishes immutable cached bootstrap state. It performs no external work and creates no goroutine. The production health checker reads this cache, while the authority source checks the cached verdict against the exact generation held under the same datastore read fence. Existing RequestHeader capture and sealed role selection both use that source. Status combines bootstrap and authority snapshots only when G agrees. A concurrent change can cause a 503 with the current bootstrap receipt and no mixed authority snapshot.

## Status and lifecycle

| State | Meaning | New routing and commands |
| --- | --- | --- |
| pending | No pool, resync required, or an exact subset only, before qualification | Unavailable |
| rejected | Conflicting local pool or identity evidence before qualification | Unavailable for this run |
| verified | Exactly six expected rank identities at the published local generation | P/D1 routing and NO_CHANGE permitted at E0 |
| invalidated | Missing, uncertain or conflicting identity evidence after verification | Unavailable for this run |

The first rejected/invalidated generation and its copied discovery snapshot are retained even after local metadata returns to the expected set. An unchanged identity set can qualify at a newer generation. A command carrying the previous generation still receives the existing GENERATION_CONFLICT. An already selected binding stays intact. A pre-captured request without a binding cannot newly select after invalidation. A fresh runner begins pending, needs a fresh exact qualification, and starts at E0 with a new incarnation. There is no silent re-bootstrap.

The authorized GET /status can return pending, rejected and invalidated receipts without an authoritative Snapshot field. In such states a NO_CHANGE reaches the existing backend through the guarded source and returns PROVIDER_FAILURE. That backend receipt uses generation zero when its provider did not supply a snapshot. The bootstrap status carries the actual last locally applied generation and first failure generation. Valid command replay and conflicting ID behavior after qualification remain delegated to the accepted authority.

## Retained CPU evidence

- Actual Runner.setup and configured loader created the director, registered controllers and installed the real gRPC health checker. The Kubernetes REST discovery transport was faked and the controller manager/watch loop was not started. The fixture applied pool and Pod reconciliation through the runner's own datastore using a fake Kubernetes client, and used real loopback HTTP and gRPC connections for commands/status and health.
- Both profile orders showed 0 ranks at G0, four ranks at G3, and six exact ranks at G4. Only G4/E0 had an authority snapshot. Health moved from NOT_SERVING to SERVING and the configured route admitted P/D1 candidates while excluding D2.
- The valid NO_CHANGE returned HTTP 200 at G4/E0 and did not apply a transition. Replay retained the original effective order. Conflicting ID reuse returned COMMAND_ID_CONFLICT. A fresh ENABLE_D2 ID returned HTTP 503 and LIVE_READINESS_UNAVAILABLE.
- Wrong UID, wrong rank port, duplicate address, unexpected group member, wrong pool selector, and wrong pool port set each produced a rejected receipt. The focused test injects malformed endpoint metadata directly for wrong-port and duplicate-address cases because normal rank expansion constrains those fields.
- Applied rank loss via the Pod active-ports annotation and applied UID replacement both invalidated the run at G5 after qualification at G4. Status remained invalidated at G6 after the exact six rows returned. The retained failure snapshot contains five rows in the loss case and both replacement D2 UIDs in the replacement case.
- A controlled pool resync exposed pending status while the write fence was held. The completed resync and subsequent capture agreed on G1 and six identities. A later identity-preserving reapply advanced G4→G5 and kept verification. Old-G command and old-incarnation command tests failed closed.
- CLI smoke checks built the actual executable offline and verified explicit refusal for missing record, synthetic record and file discovery. These checks stopped before cluster access.
- The initial compile attempt used the wrong API GroupVersion Go type in the fixture. The initial focused run caught a test assertion assuming a sort position for D2. The corrected assertion verifies both D2 ranks by identity. Initial logs are retained.

## Limits and next scope

This qualifies identities against locally applied Kubernetes discovery in the CPU fixture. It establishes neither deployed watch freshness nor a bound on notification lag. An external conflict that never appears as an applied datastore generation cannot be detected by this observer. Pod identity and PodReady are discovery evidence. They do not qualify model residency, process incarnation, EP health, KV receipt readiness, or live inference.

The next bounded gate should define a rank-local live-readiness receipt tied to the current Pod UID, engine/process incarnation, exact address, and discovery generation. Verify complete-group evidence, expiry, and replacement rejection while production treatment stays disabled. A separate approved deployment test should then qualify controller-watch behavior and the actual vLLM signal before connecting it to ENABLE_D2.

No broad re-run was needed for this increment. The accepted baseline-reproducible TestINV1_NoInlineClusterConservationSums failure remains recorded and broad status stays PARTIAL. M1-002 remains IN_PROGRESS and G0 remains unapproved.

## Reproduction

Extract the review ZIP and run `python3 verify.py`. The verifier checks the five-file patch and hashes, exact fixture-manifest byte digest, retained normal/race logs, E0 and NO_CHANGE receipts, sticky invalidation, and the Hosted comparison. COMMANDS.md has the full offline Go test and build invocations. Go build metadata and source receipts verify the selected local router and the unchanged workspace locks. BOOTSTRAP_EXAMPLE.json is formatted for review and BOOTSTRAP_FIXTURE_BYTES.json holds the exact bytes hashed by the tests.

The final normal and race selections each reported 201 top-level passes, zero failures and one skip of the legacy child-process helper. Six new bootstrap tests passed in each mode. The separately selected Hosted C/T subprocess replay ran and the accepted Hosted pair matched. There were zero race reports. The offline module graph still has 373 entries and matches the accepted input.
