# Discovery ordering repair and candidate freshness

Disposition: PASS for the bounded ordering repair and copied local-discovery observation contract. External review pending. Atomic eligibility, live rank readiness, full Real/Hosted parity, Kind and GPU fidelity are not validated. M1-002 remains IN_PROGRESS and G0 remains unapproved.

## Source boundary

Repository /Users/ayberk/dev/llm-d-router, branch codex/wide-ep-d2-eligibility, base HEAD3ee50d490cd99a5c7c1046b2171f4602e4c133b2.

Only these four approved files changed relative to the pre-gate source:

- pkg/epp/datastore/datastore.go
- pkg/epp/datastore/datastore_test.go
- pkg/epp/controller/pod_reconciler.go
- pkg/epp/controller/pod_reconciler_test.go

candidates.go and candidates_test.go are byte-identical to their pre-gate versions. The accepted UID field/clone/equality files are unchanged. The accepted PodUID assignment and its tests remain present and pass. before/ preserves all existing uncommitted work. incremental.patch is this gate's exact delta; cumulative.patch includes the prior accepted UID/lifecycle work relative to base HEAD. Module declarations and locks are unchanged. No constants were added.

## Reproduced defect and repair

pre-repair.stdout reproduces the two original cases through actual PodReconciler and InferencePoolReconciler methods over a local fake client. A Reader pauses after obtaining A or NotFound. A newer pool resync then installs B. Applying the older result restores A or deletes B.

The repair introduces a datastore-local discovery generation and a common discovery mutation guard. Pod reconciliation captures generation G before calling Reader.Get. It performs that read outside the mutation guard. Before applying its result, it acquires the guard and compares G with the committed generation. A mismatch discards the result and re-fetches the Pod. The generation check and application cannot be interleaved by another guarded writer.

PoolSet holds the same guard across its Pod list/read and resync application. Clear, WithEndpointPool, public Pod upsert/delete and non-Kubernetes endpoint upsert/delete also participate. A single Pod's two-rank update is covered by one mutation. Even a no-op mutation conservatively advances the generation. UID and Kubernetes resourceVersion values are never numerically ordered.

PodReconciler uses the fenced ReconcilePod entry point. Current NotFound/unready removal is namespace scoped there. The legacy name-only PodDelete API retains its existing behavior for direct callers; it is not used by the repaired controller path. Direct caller-supplied stale Pod objects remain outside the authoritative re-fetch guarantee.

The source reads are not held under a long-lived datastore write lock. The original forced interleaving can still occur, but the losing Pod read is rejected by generation and re-fetched. Tests retain the final expected B assertion and require two Reader.Get calls. Stale ready, NotFound and unready cases all preserve B.

The mutation overlay disables only the generation comparison, retaining the writer locks and all other repair code. All three cases fail again. This demonstrates why write serialization alone is insufficient. The final mutation source and overlay mapping are retained; the real checkout was not mutated by that experiment.

## Copied discovery observations

DiscoverySnapshot returns copied endpoint metadata, namespace, selector, target ports, PoolConfigured, ResyncRequired and one local Generation. It holds the discovery read guard while copying both ranks and sorts by endpoint ID. Caller mutation cannot change stored metadata, labels or target-port arrays. Observation alone does not advance generation.

This API describes locally applied state, not Kubernetes watch freshness or GPU/inference readiness. Generation is scoped to one datastore lifetime, is not a Kubernetes resourceVersion, and is not an eligibility epoch. A future authority must bind it to its own incarnation. EndpointFactory callbacks must not synchronously re-enter the discovery mutation guard; the API documents that boundary. Future consumers should read at the request/control decision boundary rather than from those callbacks.

The Datastore interface adds ReconcilePod and DiscoverySnapshot. Known in-repository consumers compile in the executed package/runner tests. Independently implemented external Datastore substitutes may need corresponding methods; this is not a claim of universal third-party source compatibility.

## Cache contract and preserved counterexamples

The generic cache implementation was not changed, disabled or globally invalidated. Its documented TTL behavior remains. FlowControl defaults off in the pinned runner; enabling it installs the50ms cache. The real runner wiring test covers the registered default, enabled/disabled configuration and flag overrides.

The earlier cache regressions asserted raw cached membership equals current membership, which is stronger than the approved hint contract. Their exact source is preserved under before/ and their original complete failing output under prior-cache-counterexamples/. The current tests explicitly require the original stale [pod-a,pod-a] list and require disagreement with the current empty/B list. They then verify that a fixture-only identity join against DiscoverySnapshot rejects it. This is an explicit contract correction with stronger negative join checks, not a cache fix, skip or hidden failure suppression.

Cached and uncached locator paths are tested for replacement, unready state, partial active-port membership and missing UID. Stale/missing/partial metadata fails the fixture join; a complete current B pair matches; cache expiry restores the fresh hint match. The helper is test-local, assumes the fixture's two-rank pool, and admits no traffic. A real P/D1/D2 pool has six endpoints and needs group-scoped expected-member validation; this helper is not a production eligibility implementation.

An in-place update can change metadata behind a cached endpoint reference. Existing Director conversion already clones metadata into scheduling endpoints. Neither the cache reference test nor this repair establishes a changed existing D1 binding.

## Executed results

| Execution | Result |
|---|---|
| Original pre-repair ordering reproducer | Expected FAIL: old-ready and NotFound subcases |
| Original ordering assertions with repair | PASS; final B preserved |
| Final core packages: interface/datalayer, datastore, controller |94 top-level functions PASS |
| Full requestcontrol package, offline after dependency recovery |54 top-level functions PASS |
| Actual runner FlowControl admission-control wiring test |1 function PASS, five configuration/flag subcases |
| Final full datastore/controller race-detector run |56 top-level functions PASS; no races detected in that selection |
| Generation comparison disabled by Go overlay |Expected FAIL, three stale-read subcases |

There are149 distinct ordinary passing functions across the final selections. The56 race executions overlap those functions; they are not another56 unique tests. Final ordinary/race selections have zero failed/skipped functions. No full repository presubmit or full repository race-free claim is made.

One initial race attempt exited1 without output and logged32771.24 seconds of wall time. Its cause is unresolved and it provides no positive or negative race-detection evidence. Raw files are retained. Subsequent bounded focused and full runs pass, including the final56-function run. Do not erase the earlier anomalous attempt or describe it as a diagnosed race failure.

Initial wider runs failed to compile because exact pinned test dependencies were absent locally. Ginkgo2.31.0, Gomega1.42.1 and x/tools0.50.0 were recovered from the official Go proxy/checksum service and matched against unchanged go.sum. A read-only go list -deps -test closure recovered the remaining pinned x/mod0.41.0. The closure has114 non-main module records; checksums available in that listing were checked against go.sum. Final test runs used GOPROXY=off. All initial failures, acquisition outputs, environments and command receipts are retained. No module version or lock was altered.

## Acceptance and limitations

| Requirement | Evidence/status |
|---|---|
| Older Pod read cannot invalidate a newer concurrent local discovery commit |PASS for the tested authoritative controller paths; generation conflicts re-fetch |
| Same-name replacement, unready/NotFound and selector/full resync handling |PASS in core tests; original keys/rank identities preserved |
| Partial membership and unknown provenance remain observable and rejectable |PASS in snapshot and fixture-join tests; no production eligibility decision implemented |
| Coherent concurrent metadata reads |PASS in snapshot stress test and relevant race-detector packages |
| Generic cache remains a hint |PASS; original staleness explicitly reproduced and retained |
| Candidate behavior under FlowControl on/off |PASS for both locator variants and actual runner gate wiring |
| Arbitrary sequential stale or dishonest Reader responses |NOT SOLVED; source consistency/liveness must be qualified |
| Native container/process/engine identity and inference readiness |NOT PROVIDED by this API |
| Atomic coupling of eligibility epoch and discovery generation |NOT IMPLEMENTED; explicit next-gate seam |
| Full Real/Hosted admission parity and old D1 transfer preservation |NOT TESTED by this gate |
| Kind watch/deployment behavior and GPU/EP/KV behavior |NOT TESTED |

The generation fence relies on discovery writes using the datastore entry points. Mutating returned endpoint objects or pool pointers externally bypasses that discipline and does not establish a new committed generation. Globally serialized discovery commits can change update contention; sustained churn may cause Pod read retries. Throughput, source-lag and blocking/collector overhead are unmeasured. A coherent local snapshot cannot certify a live source that has stopped delivering observations.

See D2_VALIDATION_CONTRACT.md and NEXT_GATE.md. They are proposals requiring separate approval. No router gate, HTTP control adapter, deterministic picker, benchmark, BLIS, vLLM, sidecar, Kind, GPU, cloud, commit, push or PR work was performed.

## Effort ledger

The preflight receipt was created at2026-11-05T11:05:07Z. VERIFICATION.json records the elapsed wall interval at source capture (about9.91 hours), conservatively including the anomalous9.10-hour race attempt. Active engineering time was not independently metered. The budget was not reset, and the conservative recorded wall interval remained below the12-engineer-hour ceiling at handoff.
