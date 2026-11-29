# Atomic eligibility authority kernel — bounded CPU review

Disposition: PASS for the four-file internal CPU kernel. No routing, network ingress, inference readiness or GPU qualification claim. M1-002 remains IN_PROGRESS; G0 remains unapproved. Owner review is pending.

## Source and boundary

Checkout: /Users/ayberk/dev/llm-d-router. Branch codex/wide-ep-d2-eligibility. HEAD 3ee50d490cd99a5c7c1046b2171f4602e4c133b2.

Changed only:

1. pkg/epp/datastore/datastore.go — WithDiscoverySnapshot callback fence and shared copied-snapshot helper.
2. pkg/epp/datastore/datastore_test.go — additive callback error/panic/fence-release test.
3. pkg/epp/framework/plugins/requestcontrol/screener/groupeligibility/authority.go — new internal typed kernel, not a registered screener.
4. pkg/epp/framework/plugins/requestcontrol/screener/groupeligibility/authority_test.go — new tests using real datastore and fake Kubernetes Pods.

source.patch is incremental against the accepted uncommitted discovery baseline; it explicitly includes both new untracked files. cumulative-source.patch includes the prior accepted UID/ordering changes plus this increment. before/ and final/ permit reconstruction without relying on the original checkout. VERIFICATION.json contains all exact SHA-256 identities. Controller, endpoint metadata, go.mod and go.sum are unchanged from preflight. No commits, source resets, network fetches, canonical status edits or deployment operations were performed.

## API and semantics

New(Source, Config) freezes one explicit authority/provider incarnation and six exact expected metadata identities. The supported domain is one local two-rank Pod per group, TP1/PP1/DP2/EP2. Distinct groups cannot share Pod UIDs; ranks share their own group's Pod UID but retain separate IDs/ports. Exact metadata equality is intentionally stricter than UID equality. Any expected metadata change requires a separately reviewed new authority/configuration, not automatic identity rebinding.

Only Scope=cpu-discovery-metadata with nonempty provenance is supported. This permits CPU tests against a committed discovery view; it is not a live-readiness assertion. JSON snapshots explicitly set InferenceReadinessVerified=false. Pod UID is neither engine incarnation nor evidence of MoE execution. Authority/provider identity strings are trusted constructor provenance, not cryptographic authentication or a proof of unique process registration.

Commit(Command) handles enable-d2 and no-change through the same path. Both require coherent, exact P+D1+D2 resident metadata, configured pool domain, no failed resync, matching expected G/E/configuration digest, unique command ID semantics and valid scope. Initially E=0, D2 is excluded. First valid enable advances E to 1 and admits both ranks. No-change and subsequent enable with a new command ID do not advance E. Malformed, conflicting, stale or incomplete proposals are rejected without policy mutation.

Exact repeat command IDs return the original immutable receipt with Replay=true, including historical G/E and rejection if applicable. Reusing an ID with different content rejects COMMAND_ID_CONFLICT. A replay is not fresh admission/readiness validation. To retry a rejected command with fresh preconditions, use a new command ID. The in-memory journal is lifetime-scoped and unbounded in this bounded kernel; retention/durable command transport is future work.

ExpectedDigest hashes the complete frozen configuration including provenance. CommittedDigest hashes policy membership (four or six members). Decision.EffectiveDigest hashes the current usable membership; do not conflate these digests after discovery invalidation.

Capture() returns one immutable current (G,E,effective membership, IDs, Pod UIDs) tuple. Both returned metadata and caller-owned constructor inputs are deep-copied. Current invalid D2 removes BOTH ranks, retains verified P+D1 and keeps the policy epoch unchanged. D2Admitted is policy intent; D2Effective is current locally validated membership. If P/D1 or discovery domain is uncertain, capture errors with an invalid result. A later return of the exact configured D2 identities can validate under the existing policy at a newer G; no routing implementation consumes that behavior yet. Previously captured snapshots are historical binding candidates and never mutate.

## Concurrency and generation fence

All supported discovery writers take the existing datastore write fence. WithDiscoverySnapshot holds its read fence through the supplied callback, including authority validation and policy publication. Both Capture and Commit acquire locks in the order discovery read fence -> authority mutex. The authority never calls the provider while holding its mutex. This makes local discovery membership, generation, policy epoch and copied output linearizable at the callback's protected phase. A writer before the fence causes a generation conflict; a writer attempting during commit completes after publication. Subsequent captures revalidate the newer generation and fail closed on wrong UID/partial D2.

The callback contract is deliberately synchronous, exactly-once and non-reentrant. Callbacks must not re-enter datastore APIs, perform discovery writes or invert the lock order. The actual datastore implementation propagates callback results directly and releases its fence on error/panic. An arbitrary provider violating this contract is unsupported. Source identity/lifetime and a single authority instance must be enforced by future dependency injection, not inferred from interface satisfaction. This fence coordinates local committed discovery only; it cannot atomically fence changes not yet reconciled from Kubernetes, prove API-server freshness, or fence engine restarts.

## Test evidence and acceptance

Pinned go version go1.27.2 darwin/arm64. GOWORK=off, GOPROXY=off, GOSUMDB=off, GOFLAGS=-mod=readonly, external exact cache. Commands, complete environment, exit status and elapsed times: COMMANDS.md and per-command JSON. Full output and all failed attempts are retained.

Final normal and race runs each passed the same 163 distinct top-level functions across five packages (35 datastore, 22 controller, 38 interface/datalayer, 54 requestcontrol, 14 authority). Do not add overlapping normal/race totals. No final failing or skipped test functions. Race detection used CGO_ENABLED=1 and passed the exercised paths; this is not proof of all possible races or distributed correctness.

| Requirement | Evidence | Status |
|---|---|---|
| Initial D2 exclusion / control and complete enable | TestAuthorityInitialControlTreatmentAndReceipts | PASS |
| Wrong/missing UID, rank, role, address, duplicate member | TestAuthorityMemberFailuresPreserveD1; TestAuthorityDuplicateAndUncertainDiscovery | PASS |
| Replacement between proposal and commit | TestAuthorityGenerationAndUIDReplacementRejection | PASS |
| G fence independent of UID equality | TestAuthorityGenerationFenceWithUnchangedMembership | PASS |
| Pod UID replacement attempts during commit | TestAuthorityDiscoveryWriterCannotCrossCommitFence | PASS |
| Torn E/G or partial D2 under capture/commit | TestAuthorityConcurrentCaptureAndCommit | PASS |
| Concurrent discovery delete/upsert and coherent G/member count | TestAuthorityConcurrentCaptureAndDiscovery | PASS |
| Deep immutable snapshot/configuration | TestAuthoritySnapshotsAndConfigAreImmutable | PASS |
| Both D2 ranks excluded after membership loss | TestAuthorityDiscoveryLossExcludesWholeD2 | PASS |
| Retry, ID conflict, rejected, no-change, epoch/digest preconditions | TestAuthorityCommandReplayAndConflicts | PASS |
| Deterministic internal command replay | TestAuthorityDeterministicCommandReplay | PASS |
| Unsupported domain/provenance/provider refusal | TestAuthorityUnsupportedInputs; TestAuthorityProviderFailureIsExplicit | PASS |
| Discovery callback error/panic cleanup | TestWithDiscoverySnapshotCallbackAndRelease | PASS |
| Previous ordering, cache and metadata regressions | Full selected package suites; passing-functions.json | PASS |
| Real/embedded role composition and immutable request binding | No integration implemented | NOT TESTED |
| HTTP ingress, acknowledgment delivery, production timestamp | No transport implemented | NOT TESTED |
| Live rank readiness, KV transfer, MoE/EP, Kind/GPU | No physical execution | NOT TESTED |

Final fence negative control uses an EXTERNAL Go overlay which preserves the copied discovery snapshot but unlocks before calling the authority. The final focused test fails with 'discovery writer crossed the validation/publication fence', write_completed_before_commit=true, G4->G5. The real source test passes with the writer blocked until publication. This establishes the exercised fence dependency; the 100ms bounded scheduling check is not an exhaustive interleaving proof. The mutation never changed repository source. The strengthened final case performs Pod UID replacement through actual ReconcilePod with a fake client; direct synthetic endpoint mutation cases are separately labeled by test source.

Initial history: seam-before was an expected build failure because the approved new API did not exist yet (not a runtime regression). focused initially failed compilation due to an unused test import, then focused-fixed passed. Earlier normal/race/mutation logs precede the strengthened Pod replacement test; final-* runs are authoritative for final source. No assertions were weakened or warnings suppressed.

receipts.json contains actual emitted control/treatment decisions, full rank metadata and provenance. The control observes G4/E0 with four effective ranks; treatment G4/E1 with six. No production effective timestamp was invented: linearization is bounded by the synchronous fenced call, without an external clock/publication contract.

## Future seams and limitations

A future RequestHeaderProcessor must call the SAME injected authority once at binding entry and retain the resulting immutable snapshot on request context. P and D screeners must consume that same captured object, never recapture by role, never treat generic cached candidates as authority, and fail closed on unknown/mismatched group composition. A future Admitter must validate profile-wide candidate completeness and the snapshot identity before establishing a binding/reservation. Real and embedded runners must inject the same typed provider/authority contract, with explicit refusal when unavailable. These extensions require separate exact scopes and tests for both profile orders, cache/flow-control paths, stale candidates and old D1 binding preservation. They were not implemented here.

No existing routing, scheduling, sidecar or D1 binding code was changed. That absence of changes is not a binding-preservation integration proof. No picker, Director or runner registration was added. Network command authentication, durable receipts, publication clocks, authority restart semantics and live readiness qualification remain separate gates. Kind/GPU must later qualify actual discovery, process incarnation, traffic readiness and physical serving behavior.

## Effort and disposition

PRECHECK and packaging UTC timestamps are in VERIFICATION.json. This single task occupied roughly 20 minutes including preflight, implementation, repeated tests and evidence review; use a conservative 0.5 engineer-hour debit against the eight-hour ceiling, leaving 7.5 hours. This is agent-session accounting, not a human labor measurement. Work is stopped for owner review. The smallest next gate is a separately scoped request-capture and role-composition integration preflight with real/embedded provider injection. No later work is authorized or started.

## Portable verification

Run `python3 verify.py` from this extracted directory. It verifies every inventoried file, reconstructs the exact four-file incremental patch over the preserved accepted baseline in a temporary directory and checks final hashes. It does not run tests or access a cluster/network. To rerun tests, provision the exact pinned Go/cache environment from COMMANDS.md; caches and Go binaries are deliberately not inside this source/log archive. The original mutation-overlay.json has historical absolute paths; reconstruct those two paths in an external scratch directory for a replay. Source/log integrity alone does not rerun or independently establish test outcomes.
