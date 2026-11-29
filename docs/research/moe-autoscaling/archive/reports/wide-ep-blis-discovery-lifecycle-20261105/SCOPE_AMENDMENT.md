# Proposed next scope

Atomic D2 implementation is not ready to start from a cached-membership assumption. Retain the red lifecycle tests and first review the correction boundary.

## Proposed bounded consistency repair

Retain the current four-file repair boundary and add exactly the two cache files:

1. pkg/epp/datastore/datastore.go
2. pkg/epp/datastore/datastore_test.go
3. pkg/epp/controller/pod_reconciler.go
4. pkg/epp/controller/pod_reconciler_test.go
5. pkg/epp/requestcontrol/candidates.go (additional authorization required)
6. pkg/epp/requestcontrol/candidates_test.go (additional authorization required)

Proposed ceiling: twelve engineer-hours including implementation, tests and review. This is a proposal, not an accepted budget or implementation authorization.

Before editing, review the shared synchronization contract for Pod read/application versus PoolSet resync, and choose whether the optional cache will expose current membership or remain a hint requiring separate revalidation. Preserve the uncached path and non-Kubernetes semantics. Do not remove the TTL optimization globally just to satisfy a stronger assertion, or introduce an unaudited second discovery authority.

Acceptance must include:

- An executable pre-fix reproduction of both old-ready overwrite and old-NotFound deletion overtaking, followed by a correct shared read/application guard or explicit stale-operation rejection/retry.
- The desired final newer UID preserved under both interleavings; valid current unready/NotFound still removes its own current membership.
- Same-name recreation and missing-provenance behavior preserved; no UID/RV ordering heuristic.
- Explicit current-membership versus cache-hint semantics, including removed/recreated and in-place-updated endpoints, FlowControl on/off, and clock-domain handling.
- Existing accepted UID tests and relevant controller/datastore/requestcontrol regressions; retained failures and full stdout/stderr.

Stop if the correct boundary requires another controller, metadata/schema field, lifecycle API implementation, new discovery infrastructure or any other writable file. In particular, do not silently modify InferencePoolReconciler or change external Datastore implementers. Return a revised exact allowlist if required.

An alternative is to leave the cache's documented TTL behavior unchanged and require the future gate to join it to a coherent authoritative registry. That needs separate approval of the registry/witness API and does not repair the reproduced cross-controller datastore race by itself. Choosing FlowControl off is an explicit domain/configuration decision; it must not be silently selected as a fix. A narrower experimental domain may explicitly freeze pool selectors/target ports and fail closed on mutation. That excludes the demonstrated selector-resync interleaving from the envelope; it does not repair the implementation or establish safety for untested resync retry paths. Owner approval of such a restriction is required; it is not assumed here.

## Subsequent atomic D2 and parity gate

After consistency semantics are approved and the relevant repair/verification passes, resume the previously proposed group mechanism as a separate task. Reuse RequestHeaderProcessor for one immutable snapshot, request attributes across both profiles, Screener for group exclusion, Admitter for composed-set rejection, and a role-scoped fixed picker. Common factory registration and the embedded plugin audit remain separate acceptance obligations.

That task must qualify complete-group admission against committed discovery evidence, stale/partial member rejection, exact epoch/digest receipts, same-path no-change control, independent role cursors, both P/D profile orders, old D1 binding preservation, and Real/Hosted non-interference. The control adapter and exact writable plugin/runner/embedded scope still need approval. No Kind or GPU work is included in the proposed CPU consistency repair.
