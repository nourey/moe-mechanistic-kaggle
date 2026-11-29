# EPP atomic eligibility preflight

Disposition: AMEND / BLOCKED before implementation. This is source inspection, not executed routing evidence. M1-002 remains IN_PROGRESS; G0 remains unapproved.

## Checkout and preserved state

The expected existing router checkout was absent at /Users/ayberk/dev/llm-d-router and /Users/ayberk/llm-d-router. Retained F module caches were inspected read-only. After explicit clone-tool approval, an isolated official inference-sim/llm-d-router checkout was created at /Users/ayberk/dev/llm-d-router.

- HEAD: 3ee50d490cd99a5c7c1046b2171f4602e4c133b2.
- Branch: codex/wide-ep-d2-eligibility.
- Working tree: clean.
- Production/test changes: none. source.patch is empty.
- No existing repository source or module locks were edited. PREFLIGHT.json records hashes matched against pinned Git objects.

## Verified extension points

| Requirement | Existing source | Consequence |
|---|---|---|
| Capture once before selection | Director.RequestHeader processors, director.go:247; interface/requestcontrol/plugins.go:127; scheduling/types.go:43 attributes | A request attribute can carry one immutable eligibility witness to both profiles. No new binding-entry hook is necessary. Capture point must be defined relative to admission waiting. |
| Screen all roles | director.go:289 and :768 | Screeners operate on independent original candidate slices and their results are intersected. Registering a group screen last does not enforce composed completeness. |
| Validate after screener intersection | director.go:305 and :801; Admitter interface | Reuse Admitter on the same group plugin to reject an unsafe composed set. This avoids inventing a new Director validation extension. It rejects rather than repairs the set. |
| Preserve completeness inside profiles | scheduling/scheduler.go and configured filter/picker chain | After the Admitter, per-profile filters can still remove individual ranks. The restricted research recipe must reject unreviewed screeners/filters/scorers or add an expressly approved final check. Merely documenting a preferred configuration is insufficient. |
| Role-order independence | scheduler.go:101 sorts profiles only for Hosted; picker/common.go:80 and maxscore/picker.go:109 use shared counter | The existing max-score tie-break source does not provide independent role cursors. A role-scoped fixed picker is needed and must canonicalize endpoint identities in both runtimes. |
| Request target persistence | director.go:492 prepareRequest; disagg/disagg_profile_handler.go:592 | Decode target and prefill host/port are selected once. Eligibility must apply to new selections only; do not re-read live eligibility after binding. This establishes an integration seam, not reservation or transfer preservation evidence. |
| Rank-port mapping | datastore/datastore.go:330-352 and :524; sidecar/proxy/data_parallel.go:56-113 | Datastore expands pool target ports into rank endpoints. Sidecar maps rank listeners to corresponding decode ports. Selection of one eligible rank is distinct from admission of its complete EP2 group. |
| Common real/embedded factory | runner/runner.go:643; runner/embed.go:70; pkg/embed/router.go:166 | Both use the runner registry, but pkg/embed/support.go:44 additionally audits/denies plugin types. Registration alone does not establish embedded support or parity. |

## Boundaries requiring review

### 1. Authoritative incarnation and readiness witness

EndpointMetadata contains ID/name/address/port/labels/RankIndex, but no Pod UID, container incarnation or discovery observation revision. The datastore key is namespace + pod-name + rank-index, not Pod UID. EndpointMetadata.Clone preserves only those available fields.

The Pod reconciler removes unready pods from the datastore (controller/pod_reconciler.go:97), but CachedEndpointCandidates.Locate can return retained endpoint objects until its expiry (candidates.go:230). Membership names and two port numbers alone do not prove that a cached pair belongs to the expected current incarnation.

The existing disaggregatedset-rollout plugin demonstrates a reusable framework-owned Pod notification dependency (plugin.go:139) and PodReady extraction (plugin.go:172). That is a source of readiness information, not an already implemented endpoint-incarnation join or complete-group commit protocol.

Required amendment: explicitly authorize propagation/join of the Pod/container discovery witness to rank endpoints and candidate snapshots. Use source-owned identity and explicit observation ordering. Do not invent a label, interpret pod-name as UID, or treat candidate-cache TTL as an accepted freshness guarantee. Missing identity/freshness evidence must fail closed. Do not infer a native NIXL engine incarnation from Kubernetes identity.

Smallest independently reviewable first increment (proposed only):

1. pkg/epp/framework/interface/datalayer/endpoint_metadata.go
2. pkg/epp/framework/interface/datalayer/endpoint_metadata_test.go
3. pkg/epp/datastore/datastore.go
4. pkg/epp/datastore/datastore_test.go

Acceptance: metadata cloning/equality preserve the authoritative witness; multi-port expansion binds both ranks to the same observed Pod incarnation; Pod replacement, container restart and rank removal are distinguishable without labels fabricated by tests; retained old endpoint snapshots carry distinguishable old witnesses after replacement/restart. Acceptance/rejection against the expected current witness belongs to the later registry and is not implemented by this foundation increment. If additional discovery/cache files are required, stop for another amendment. Suggested ceiling: eight engineer-hours including tests/review. No dependency changes.

### 2. Manual commit/status ingress

The current Responder extension is GET-only; RequestLine exposes method/path but not a command body, command ID or authenticated control identity (interface/requestcontrol/plugins.go:135-176; handlers/responder.go:44-57). The inspected metrics mux is not an eligibility administration interface. No existing D2 command API was identified in these inspected extension points.

Required amendment: choose and approve a command adapter boundary. Recommended first candidate: opt-in runner-owned loopback-only HTTP adapter, GET status and one POST commit route shared by treatment and no-change control. It must call the same in-process authority used by the plugin. Do not mutate eligibility through GET, an inference header supplied by ordinary clients, file-polling side channels, or independent authorities. No deployment/network exposure is part of this CPU change.

Specify expected-epoch/digest preconditions and duplicate-command behavior. A no-change acknowledgment must distinguish command processing from a membership transition. The effective timestamp is the authority linearization clock; it is not a first-dispatch, KV-transfer or client-observed activation timestamp.

## Proposed complete implementation boundary after amendment

The following is a proposed allowlist, not an edit performed or a claim that all implementation details are settled:

- The four identity-foundation files above.
- pkg/epp/framework/plugins/requestcontrol/screener/groupeligibility/registry.go (new).
- pkg/epp/framework/plugins/requestcontrol/screener/groupeligibility/registry_test.go (new).
- pkg/epp/framework/plugins/requestcontrol/screener/groupeligibility/plugin.go (new).
- pkg/epp/framework/plugins/requestcontrol/screener/groupeligibility/plugin_test.go (new).
- pkg/epp/framework/plugins/scheduling/picker/rolefixed/picker.go (new).
- pkg/epp/framework/plugins/scheduling/picker/rolefixed/picker_test.go (new).
- cmd/epp/runner/runner.go.
- cmd/epp/runner/group_eligibility.go (new: opt-in adapter and restricted-recipe validation).
- cmd/epp/runner/group_eligibility_test.go (new: composition and real/Hosted assembly).
- pkg/embed/support.go.
- pkg/embed/support_test.go.

Reuse RequestHeaderProcessor + request attributes for the immutable snapshot, Screener for initial pruning, Admitter for composed-set rejection, existing Pod notifications for readiness, and PreRequest for binding receipts. No Director sequencing change, sidecar change, generic datastore transaction redesign, schema dependency change, BLIS integration or autoscaling policy is proposed. Additional file requirements trigger review.

Before this complete implementation, explicitly approve the identity evidence contract, restricted research plugin composition and manual control adapter. Suggested complete-increment ceiling after the foundation: sixteen engineer-hours; stop if authoritative joining or startup validation requires another component. These are effort proposals, not inherited approval limits.

## Required future CPU evidence

- Initial exclusion and complete two-rank admission; missing, duplicated, wrong-incarnation and stale discovery members fail closed.
- Same immutable epoch/digest in both role profiles, including commits between them and both profile orders.
- Final Admitter rejects any extra screener's partial D2 output. Restricted-recipe startup validation rejects unreviewed per-rank profile filtering; no screen-order claim substitutes for this.
- Independent deterministic role cursors under Real and Hosted; canonical ordering; repeated replay with identical command/request ordering.
- Same-path control/treatment receipts; expected-epoch conflicts; duplicate-command replay; authority incarnation and clock-domain labels.
- Bound D1 endpoint/receipt immutable across commit. Fake downstream correlation can establish CPU dispatch preservation only; real KV reservations and NIXL transfer identities require later functional qualification.
- Explicit in-process authority sharing and real/embedded registration/policy tests, plus race-detector coverage of commit versus snapshot capture.

## Acceptance at this stop

| Item | Status |
|---|---|
| Exact pinned source/branch and clean checkout | PASS |
| Canonical source inspection and reusable hooks | PASS within listed source scope |
| Production/test source diff | Empty |
| Eligibility/command/binding implementation | NOT TESTED / not implemented |
| Runtime receipts, concurrency and replay | NOT TESTED; no examples fabricated |
| Real/embedded registration equivalence | Source relationship inspected; new feature unimplemented |
| Physical KV/MoE or GPU behavior | NOT TESTED |

## Smallest later CPU/Kind integration gate

After an approved CPU implementation passes, assemble one EPP authority with six fake rank endpoints and the reviewed sidecar path. Exercise both profile orders, initial D2 exclusion, complete admission, partial/stale/restarted-member rejection, no-change command, concurrent bindings, and an in-flight D1 handoff across commit. Retain command, snapshot and binding receipts. Do not infer physical KV transfer, reservation validity, GPU residency or EP synchronization from endpoint selection. No Kind execution was authorized or performed here.
