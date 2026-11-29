# Restricted role-level D2 completeness — CPU review

Disposition: PASS for the directly injected CPU integration seam using production request-path code. Configured real/Embedded runner integration is NOT IMPLEMENTED. No claim of deployed EPP integration, live readiness, KV-transfer, MoE or GPU behavior. M1-002 remains IN_PROGRESS and G0 remains unapproved. Owner review is pending.

## Source scope and preservation

Checkout /Users/ayberk/dev/llm-d-router, branch codex/wide-ep-d2-eligibility, pinned HEAD 3ee50d490cd99a5c7c1046b2171f4602e4c133b2. Only the three approved NEW source files were created:

- pkg/epp/framework/plugins/requestcontrol/screener/groupeligibility/request.go
- pkg/epp/framework/plugins/requestcontrol/screener/groupeligibility/request_test.go
- pkg/epp/requestcontrol/group_eligibility_integration_test.go

source.patch contains every line, including the new untracked files that normal git diff omits. cumulative-source.patch includes the accepted discovery/authority work plus this increment. The existing tracked git diff is byte-identical to PRECHECK/accepted.patch. All eight accepted source SHA-256 hashes, go.mod and go.sum remain unchanged; identities are in VERIFICATION.json and accepted-baseline/. HEAD/branch and the final working-tree inventory were verified. No Director, framework, runner, benchmark, native library, deployment or sidecar files changed. No commit, push, PR, cluster/Kind/GPU operation or dependency acquisition occurred.

## Preflight conclusion and construction contract

The three-file scope can enforce the owner's role-selection boundary by constructing sealed implementations of the existing SchedulerProfile interface. No mutable profile is exported. This is production Go code in request.go, invoked by actual Director and Scheduler tests; the gate itself is not a test-local imitation.

NewRequestPath (request.go:101) requires the accepted typed Authority, two distinct named role plans and existing picker instances. It refuses any screener before eligibility, a second eligibility path among peer screeners, nil/missing plugins and ANY filter after the terminal guard. Earlier filters are copied into an internal list, followed by a private role guard. Caller mutations to the supplied list or returned profile map do not alter that internal list. The returned profile exposes Run only, with no WithFilters/AddPlugins or delegate accessor. This guarantees guard placement for configurations built by this constructor; it does not audit or restrict unrelated profiles a caller constructs outside it.

The path exports RequestHeaderProcessor, Screener and Admitter through the existing interfaces, plus Screeners() and Profiles() for explicit injection. Research-disabled requests are unaffected because no factory is registered and existing source/configuration paths remain unchanged. Future configuration loading must use this constructor and inject all matching components; merely naming a plugin in arbitrary existing YAML is not equivalent. That wiring is outside this slice.

Supported execution order:

1. Director constructs InferenceRequest and calls RequestHeader once before flow admission.
2. RequestPath captures Authority.Capture exactly once into an immutable request-owned record. Repeated entry reads it without recapture. A request with a selected result but no captured record is refused. Request IDs reused on distinct request objects do not share records.
3. The research screener and peer screeners run under the unchanged independent-intersection Director semantics.
4. Admitter verifies a captured route exists. It does not reject a request solely because D2 is partial or unqualified when valid P/D1 candidates remain.
5. The existing disaggregated profile handler executes P/D in either stage order. Each sealed role profile reads current discovery under the accepted provider fence, runs the normal role filter, all configured earlier filters, the FINAL guard, normal scoring and the EXISTING picker.
6. The guard normalizes D2 to two exact candidates or zero, preserving otherwise valid captured P/D1 candidates. Selecting one rank from the complete D2 pair is then normal picker behavior.

## Policy capture versus current discovery validation

There is one captured authority (G,E,membership) per request. There are also read-only current-discovery validation reads during role selection. These do NOT call Authority.Capture and never substitute a newer E or overwrite the captured tuple.

RoleReceipt.Request.Snapshot.Generation/Epoch identify the immutable policy capture. RoleReceipt.ObservedDiscoveryGeneration identifies the distinct source generation used to validate current candidate identities. Both P and D share the captured G/E even if discovery changes between role executions. Those two fields must not be relabeled as a single observation clock or an atomic physical P/D serving measurement.

D2 requires exact equality to the captured endpoints, full pair cardinality with no duplicates, captured synthetic readiness and current discovery generation equal to captured G. Any generation change conservatively removes D2 for that request even when metadata appears unchanged. A replaced UID cannot pass through an old cached endpoint list. Valid matching P/D1 candidates remain. No new authority state or automatic epoch transition is introduced. A newer request may capture the newer G with the same policy E.

The discovery read fence extends through filters, scoring and picker invocation, so a discovery write cannot invalidate D2 between final validation and rank selection. The lock order is inherited source read fence before any authority commit mutex; role selection reads immutable authority configuration and does not acquire the authority mutex. Plugins inside that fence must not re-enter datastore APIs, perform discovery writes or invert lock order. Constructor ordering validation cannot prove arbitrary third-party plugin bodies safe; supported filters/scorers/pickers must obey this callback contract. This can delay discovery writers; no performance overhead/freshness bound was measured.

Missing current-provider callback/result or invalid captured ownership is explicit refusal, not a guessed classification. This fence covers the local committed discovery view only. It cannot prove API-server currency, engine liveness or physical transfer fencing after a request has been selected.

## Synthetic readiness evidence

ReadinessSource is supplied by the constructor. Evidence must have scope synthetic-cpu-readiness, nonempty provenance, exact authority/provider incarnation, captured G/E, captured effective-membership digest and exactly two ready D2 members with exact endpoint metadata and Pod UIDs. Missing source, provider refusal, wrong scope/provenance/lifetime/G/E/digest/UID, an unready member or duplicate rank removes D2 while preserving valid D1.

RequestReceipt.SyntheticReadinessAccepted means only that CPU witness contract passed. The embedded authority Snapshot continues to publish InferenceReadinessVerified=false. PodReady, PodUID and discovery membership do not establish inference readiness. No live-readiness producer, timestamps, TTL, engine incarnation, GPU or NIXL qualification was fabricated. The test fixture's model label qwen-fixture loads no model.

## Binding semantics

The existing Director places the actual scheduling result and destination on RequestContext. After the treatment commit, retained D1 request contexts, endpoints, receipts and selected results remain unchanged. Re-entering the path for the same captured SchedulingRequest does not consult a newer eligibility epoch; a sealed role Run with a stored selected result returns that same result without selecting again. Distinct requests with the same string ID remain independent.

The test proves request-control object/result preservation. It does not prove sidecar reservations, transfer IDs, actual in-flight KV traffic, retries, client reconnects, cross-replica state, general reroute or graceful drain. Re-invoking Director.HandleRequest with a new request/attempt is not claimed to recover an old binding by string ID.

## CPU acceptance evidence

Final normal and race suites each passed the SAME 262 top-level test functions in seven packages. They are not 524 independent functions. Sixteen new functions were added (12 unit/seam, four Director integration); 246 existing functions passed in the selected packages. Full package/function inventory is in passing-functions.json. No final test failures or skips; no data-race report. Race success covers exercised executions only.

Package counts: datastore 35; controller 22; interface/datalayer 38; requestcontrol 58; groupeligibility 26; scheduling 29; disagg profile handler 54.

| Owner invariant | Source and executed evidence | Status |
|---|---|---|
| Exactly one immutable entry capture | RequestHeader/Receipt; TestRequestCaptureReceiptReplay counts one provider read across repeated headers, then exactly two separate role-validation reads | PASS |
| Same captured G/E in P/D, both orders | TestEligibilityDirectorBothOrdersAndComposition; TestEligibilityDirectorCommitAfterCapture; TestRequestCommitBetweenRolesDoesNotRecapture | PASS |
| Initial exclusion and complete admission | TestRequestInitialAndCompleteAdmission; actual Director both-order cases | PASS |
| Partial/stale/duplicate/mismatched D2 removed | TestRequestMalformedD2IsRemovedBeforePicker; TestRequestStaleCachedEndpointsPreserveD1; source-fenced candidates | PASS |
| Preserve D1 after peer/earlier filter removes one D2 rank | Actual Director screener and filter subcases in both orders; actual selected endpoint is D1 | PASS |
| Final guard cannot be followed by another filter | NewRequestPath validation; sealedRoleProfile; TestRequestRejectsFiltersAfterGuard; TestRequestSealedConfigurationAndReceipts | PASS |
| Explicit unsupported screener/filter ordering rejection | TestRequestConstructionRestrictions; no ordering assumption from plugin registration | PASS within constructor contract |
| Concurrent commit/capture and discovery replacement | TestRequestConcurrentCaptureUsesOneEpoch (32 requests); forced commit after header; sequential between-role case; forced discovery writer test | PASS for exercised CPU interleavings |
| Missing/invalid readiness fails closed for D2 | TestRequestReadinessFailsClosedForD2Only (12 subcases); Director missing-readiness case selects D1 | PASS |
| Two eligible ranks before picking one D2 DP rank | Actual final RoleReceipt has D1=2/D2=2, real ScoredCandidates has four, existing MaxScore picker selects one D2 | PASS |
| Existing selected D1 result preserved | Director before/after commit checks, repeated header and same-result sealed Run | PASS at request-control level |
| Deterministic replay | TestEligibilityDirectorDeterministicReplay; test-only unique scores with existing MaxScore picker | PASS for fixture |
| Existing discovery/authority/default request behavior | Full selected regressions, preserved accepted hashes | PASS |
| Configured real/Embedded startup and plugin policies | No factory/provider/loader/runner wiring implemented | NOT TESTED / NOT IMPLEMENTED |
| Live readiness, physical KV transfer, MoE/EP and GPU | No physical execution | NOT TESTED |

These are real Director.HandleRequest -> request-control hooks -> actual Scheduler -> actual disagg handler -> sealed role profile -> existing SchedulerProfile -> final guard -> scoring -> existing MaxScore picker calls. The integration fixture uses actual datastore and synthetic direct Pod upserts through FakeEndpointFactory. It does not run Kubernetes reconcilers or load Qwen. Existing controller regressions separately retain discovery-ordering evidence. Unit tests reuse the accepted authority fixture's fake-client ReconcilePod path for UID replacement.

The deterministic test uses a test-only scorer with unique endpoint scores and the existing MaxScore picker. No new deterministic picker or production balancing policy was implemented. No sidecar or HTTP server was started.

## Mutation controls and failed-attempt history

External Go overlays only; repository source was never mutated for these controls:

- final-mutation-order removes constructor rejection of AfterGuard filters. TestRequestRejectsFiltersAfterGuard fails because no error was returned.
- final-mutation-selection-fence releases discovery protection before filtering/picking. TestRequestDiscoveryFenceCoversPicker fails with 'discovery writer crossed the role selection fence' and write_completed_before_selection=true. The real source records false. The bounded 100ms waiter is evidence for this forced execution, not an exhaustive interleaving proof.

Both final negative controls compiled and failed the intended assertions. Mutation files, overlays, original source hashes, commands and complete output are retained. Normal/race final-* runs use unmodified final source and no overlay.

History retained without reclassifying failures as successes:

- before-api: expected setup/build failure before NewRequestPath existed; initial test stub also used a temporary FilterStage type, replaced by existing fwksched.Filter. This was not a runtime correctness red test. The mutation controls supply executable negative evidence.
- integrated: test fixture used map[string]string where Request.Metadata is map[string]any; corrected within the approved integration test file.
- integrated-fixed: an exploratory command overlapped expansion of the new unit-test file. That package failed compilation with missing imports/import configuration; the Director package passed. No dependency drift was inferred and that command is not the final evidence baseline.
- constructor, request-unit and focused-final are intermediate successful checks. The final normal/race runs were executed after source was frozen. All earlier raw stdout/stderr remains available.

## Receipt examples

binding-receipts.json is extracted directly from final-regressions.stdout with source log, line and qualified subtest identity. String IDs such as after repeat across subtests; do not join them without that origin.

Both decode-first/none and prefill-first/none: captured G4/E1; final decode D1=2, D2=2; observed discovery G4; selected endpoint ADDRESS_4e50f98a756e:8000 (synthetic D2 rank 0).

For either stage order with the one-rank screener or earlier-filter cut: captured G4/E1; final decode D1=2, D2=0; observed discovery G4; selected endpoint ADDRESS_cbb122b02f23:8000 (synthetic D1 rank 0).

A separate stale-cache test captures an old tuple and replaces D2, then verifies the newer observed generation excludes both cached old D2 ranks without changing the captured G/E. Receipts are in-memory CPU request/control observations, not producer/consumer KV-transfer receipts. No physical/publication timestamps are exported or inferred.

## Remaining integration boundary and smallest next gate

Recommend a read-only typed-provider/configuration wiring preflight before another implementation. Inspect exactly:

- pkg/epp/framework/interface/plugin/handle.go — Handle has PodList but no typed fenced authority/readiness provider.
- pkg/epp/config/loader/configloader.go — buildSchedulerConfig creates ordinary mutable profiles and AddPlugins; it does not consume sealed RequestPath.Profiles.
- cmd/epp/runner/runner.go — registerInTreePlugins/parseConfigurationPhaseTwo currently instantiate plugins without this authority injection and use the ordinary loader profiles.
- cmd/epp/runner/embed.go — AfterRegister precedes datastore creation; registration alone cannot provide the correct current store.

Proposed next gate: at most four engineer-hours of read-only source/configuration assessment, with an exact implementation allowlist requested afterward. Determine one typed provider lifetime, readiness refusal, constructor-only profile assembly, configuration-time rejection of incompatible profiles, request-hook injection, real/Embedded parity, shutdown and source absence behavior. It must preserve the final-role choice and avoid introducing a global registry/context-value workaround or another eligibility state machine. No production wiring changes were started in this increment.

Later network control ingress, acknowledgment/publication receipts, intended fixed picker, paired-run orchestration and Kind/GPU functional readiness remain separate approvals. This gate does not authorize them.

## Reproduction, integrity and effort

COMMANDS.md and per-run JSON record exact pinned Go1.27.2 commands, full environments, readonly module mode, GOWORK=off, offline proxy/checksum settings, external cache locations, elapsed durations and exit codes. Complete stdout/stderr is retained, including failures. Tests use CGO_ENABLED=1 only for race detection. Required caches/toolchain are not inside the portable archive; replay requires those exact dependencies and pinned repository source.

Run python3 verify.py in the extracted bundle to verify inventory, accepted-baseline hashes and reconstruct all three new files from source.patch in a temporary directory. This verification performs no tests/network/cluster operations. For mutation replay, rewrite the historical absolute overlay paths to external scratch copies; do not modify the checkout.

PRECHECK/packaging UTC values are in VERIFICATION.json. Conservative effort debit: one engineer-hour including preflight, implementation, CPU execution and evidence review, within the proposed eight-hour envelope. This is agent-session accounting, not a human labor measurement. No canonical milestones or decisions were changed. Stop for external review.
