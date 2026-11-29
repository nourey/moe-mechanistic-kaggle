# Hosted E0 review packet — bounded CPU implementation

Disposition: PASS for the implemented static Hosted E0 scope, pending independent owner review. Broad regression remains PARTIAL. M1-002 remains IN_PROGRESS; G0 remains UNAPPROVED. No E1 experiment, control ingress, fixed picker, live Real bootstrap, Kind/GPU/cloud activity, commits, pushes or PRs.

## Source identity and incremental scope

Host `/Users/ayberk/dev/inference-sim`, branch `cp-001-m1-001`, base `5281fc964fb6053af40ffea24ddb3307374f1943`.
Router `/Users/ayberk/dev/llm-d-router`, branch `codex/wide-ep-d2-eligibility`, base `3ee50d490cd99a5c7c1046b2171f4602e4c133b2`.
Native `/Users/ayberk/dev/blis-vllm`, branch `codex/cp003-native-waiting`, base `99d3fd73d0814bfcb54ff263d7f79accbaccba2e`; unchanged.
Schema development module `/private/tmp/wide-ep-static-topology-20261106/schemas` remains the isolated additive patch over v0.8.0. The accepted static patch is retained as the incremental base, and the new cumulative module/patch are independently packaged. No release is claimed.

11 actual source/test changes (8 production + 3 test files), within the maximum 12. The enumerated schema test file was not needed and remains unchanged. No accepted Authority or RequestPath source changed. The CP-001 fixture and all non-allowlist accepted source and repository module locks remain unchanged. PRECHECK.json, VERIFICATION.json and FINAL_GIT_STATE.json record before/after identities. source.patch and per-repository patches include untracked new tests.

| Incremental file | Final SHA-256 |
|---|---|
| host/cmd/wide_ep_blis_static_topology_test.go | `97b3ac0e1f6192ed7ae10ee45ef71cd904cc33b56ff65ff03074707b2246855e` |
| host/sim/llmd/gateway.go | `d66e248dcc4d455719350f75a84217056bd50d86fafd954668dc25a022b78099` |
| host/sim/llmd/hosted_eligibility_test.go | `3a1befbe501f9cfe3ff376081eb6d8655856d9e5d1047ebf8aeb8649b98e5293` |
| host/sim/llmd/support.go | `b001428363445d799e2804ba15af108440efcb8a464b230be0d1759b81531e54` |
| router/cmd/epp/runner/embed.go | `ac7efe6e0405b57cc9ada20d98c8482e7fa9d02317d3212475db86ebf48cd34d` |
| router/pkg/embed/hosted_eligibility_test.go | `5ae683b031009497dbef38bfe0ae7793a6304f57b86f5bef7147efbe3c2036c7` |
| router/pkg/embed/route.go | `a6a69f5e231f41ab4bc40c7bc9c1572f1b57902f0b134cdad68d45719f1d3388` |
| router/pkg/embed/router.go | `856c55841582c4fc64ed7e54c457f1125f7ffb44a1f794fd6582396b7ea3b021` |
| router/pkg/embed/support.go | `094b5447f2e166092d29d3ed59f09027c3d2449a64f89c66b7a9ee22512f2e87` |
| router/pkg/epp/framework/plugins/requestcontrol/screener/groupeligibility/registration.go | `7c30e0c226c948064c7206cb3d757780d55fa7977585e7711282162c1eaba60a` |
| schema/embed/embed.go | `1b87938ab70abb0acba63a3900d5daf72dcf4324aacab0c6aa7d3c6c37fc8222` |

## Construction and interface contract

`embed.Config.HostedE0` is an additive versioned bootstrap value. BLIS stages it from initialized authoritative StaticPods during Config.Check. It carries six exact addresses, three synthetic Pod incarnations, engine/group/GPU/KV witnesses and explicit authority/provider/run provenance. Caller-supplied rank lists in BLIS Options are refused. Adapter validates duplicates, identity/address/port/incarnation/domain consistency, resources, scope, provenance and required P/D1 simulated readiness.

runner.Embed.PrepareResearch executes after its own datastore exists and before plugin factories. Synthetic Pods are reconciled through the existing PodReconciler, and each explicit expected rank is matched to its authoritative discovery record. The callback returns this exact datastore. The accepted shared handle/factory/loader creates the one authority and accepted RequestPath. Factory does not wait for discovery or fabricate an identity. No host callback is retained. Both real-config stage orders use the exact sealed profiles.

HostedE0Inspector exposes copied bootstrap/initial-authority evidence, without command transport. Initial receipt has no RequestID and no observed role generations: those zero fields are not scheduler/request observations. Decision.HostedEligibility is copied from actual RequestPath request and final role receipts; it includes the authoritative RequestID, captured G/E, local observed generations and final candidates. Existing embed.Router methods/signatures and the BLIS constructor-only import boundary remain intact.

## Actual routing and resident state

| Logical Pod | Exact rank endpoints | Initial authority membership | Simulated resources |
|---|---|---|---|
| P | ADDRESS_562ae54e8151:8000, :8001 | Both eligible | 2 real simulated engines / GPUs; Qwen KV4096 each |
| D1 | ADDRESS_cbb122b02f23:8000, :8001 | Both eligible | 2 real simulated engines / GPUs; Qwen KV2048 each |
| D2 | ADDRESS_4e50f98a756e:8000, :8001 | Both excluded at E0 | 2 real simulated engines / GPUs; Qwen KV2048 each |

Actual gateway receipt example: RequestID=request_0, authority=simulated-authority-run-1, provider=simulated-discovery-run-1, captured G=4/E=0, observed P-G=4/D-G=4. P candidates are .10:8000/.10:8001, D candidates .11:8000/.11:8001. Selected P=.10:8001, D=.11:8001. All six rank addresses and resident engine/resource witnesses existed in the recorded constructor receipt before request arrivals. G=4 is local to this provider lifetime; it is not equated with a Real discovery generation.

The BLIS decorator records actual pkg/embed.New and Router.Route outputs. It implements no picker or eligibility rule. Across the two stage orders and two identical runs/order, 48 actual gateway decisions completed, each with only D1 decode candidates, preserved G/E and no D2 dispatch. Both repeats compare full decisions and TTFT/E2E values. RAW_RECEIPTS.json retains line-indexed JSON, including earlier run records; use verified-normal records for RequestID-bearing outputs.

The actual Qwen .31 compatibility constructor independently runs the same configured E0 path with cp002-00/cp002-01. Retained parent bindings are P=instance_0/D=instance_3 and P=instance_1/D=instance_2, completion dispatch timestamp 460041 us in this synthetic fixture. This is the cluster parent completion field, not a new client-visible effective completion receipt. The native D2 RankViews remain present, routable as resident resources, KV2048 each, used=0, waiting/running=0 and lockstep steps=0. The three native DP groups and six GPU allocations persist. Synthetic capacities/latencies are not physical fits. CP-001 inert-D2 remains a separate unchanged control.

## Safety and tests

COROUTINE_AUDIT.md documents the complete configured closure, read-fence contents and operations outside the role fence. Hosted factories require the audited E0 bootstrap and reject retained readiness callbacks. Loader only permits the audited dependency subset, with no scorers or alternate picker, sealed final guards and flow control disabled. External logger callbacks are refused. Both policy layers are enabled; neither is bypassed.

| Verification | Actual result / scope |
|---|---|
| verified-normal / verified-race | Same 142 top-level functions PASS in each; 1 intentional direct ChildProcess helper SKIP. Includes 8 new functions and existing CP-001/002/linkage/accounting/.29 controls. No race reports. These are 142 functions, not 284 independent tests. |
| refined-router-normal / refined-router-race | 4 functions PASS in each after test-only strengthening: valid flowControl=true must fail for the explicit E0 refusal, and a real active-ports discovery update leaves 5 endpoints/one D2 rank while D1 routing remains valid. |
| final-broad-core | 573 PASS / 1 FAIL / 2 SKIP across full sim/llmd, sim/cluster, router pkg/embed and schema embed packages. |
| Known baseline FAIL | TestINV1_NoInlineClusterConservationSums in unchanged accepted pd_inflight_accounting_test.go:245. Historical baseline reproduction preserved under prior-static-evidence; no assertion/source suppression. |
| Earlier wider broad-normal | 747 PASS / 2 FAIL / 2 SKIP; runner package stopped at localhost bind denied. This was an earlier test revision; the full runner remainder did not execute. |
| runner-drain-localhost-recheck | Explicitly permitted isolated localhost test PASS, both Kubernetes-drain/legacy-drain fake CPU cases. Initial sandbox failure retained. No cluster used. |
| Bootstrap-disabled overlay | Expected runtime failure in actual BLIS positive routing test when runner's PrepareResearch call is disabled. No source file edited and no E1 command. |
| Coroutine progress / shutdown | Actual DES baton runtime processes both stage orders, endpoint reconciliation, background metrics, arrivals/completions and repeated replay; pending=0/live=0 after complete runs. Startup-error paths drain coroutines. |
| D1 disappears during a run | Explicit unsupported capture abort; no fallback to D2. This is run-level fail-closed behavior, not normal per-request rejection/recovery. |
| Legacy and static non-research | Single-port, constructor import guard, normal static six-rank diagnostics and existing P/D regressions PASS. |

Eight new function names are in NEW_TESTS.json; exact command environments/exit codes and full stdout/stderr are in COMMANDS.md/RESULTS.json. Test scope is selected CPU and named broad packages, not all repositories' full suites.

Warning records are preserved in WARNINGS.json with source line/context hints: verified-normal 87 total warning lines (9 host inFlight), verified-race 97 (12 host inFlight), final-broad-core 1191 (38 host inFlight). None are in the new Hosted E0 test contexts. These historic/other-suite warnings are not all re-investigated here; no claim of global accounting-warning resolution is made. Ordinary/race warning logs are not deterministic performance artifacts.

Initial failures retained: (1) audited loader defaults were initially omitted from the Hosted closure, correctly preventing startup; defaults were source-audited and explicitly included; (2) new test used a nonexistent metrics field, corrected to authoritative EngineMetrics.KVUsage; (3) new test called LiveCoroutines before a runtime existed on an early rejected input, corrected to assert no router in that case; (4) a constant's name was corrected after compilation failure; (5) the D1-loss test initially expected continued success, but actual existing semantics abort, now explicitly asserted/reported; (6) old flow-control test input used an invalid gate string, replaced with valid flowControl=true and exact refusal assertion; (7) a byte-level module-list comparison was too strict: 14 additional GoModSum metadata fields were found, with all versions/paths/replacements otherwise identical. MODULE_METADATA_DIFF.json records them. No source/dependency workaround was made to hide a failure.

## Linkage and reproducibility

Go1.27.2 darwin/arm64; existing external go.work unchanged in location and module replacements. GOTOOLCHAIN=local, GOPROXY=off, GOSUMDB=off, GOFLAGS=-mod=readonly; exact cache locations are command receipts. No dependency acquisition occurred. All selected module versions/paths/replacements match the accepted static gate; raw metadata differs only by 14 newly reported GoModSum fields. Host/router/native/schema module locks are unchanged.

Full module graph/list, package-directory resolution, final compiled binary build information and its hash are retained. The binary links local router, accepted local native v0.32.0 library running compatibility .31, and local schema v0.8.0 additive development patch. Native source revision is not a real-vLLM image pin. The schema module copy and cumulative v0.8.0 patch are separately preserved. Reproduction uses the external go.work and pinned offline cache/toolchain; portable verify.py checks retained records without Go, network or experiments.

## Acceptance boundary and next review

| Claim | Disposition |
|---|---|
| Configured shared authority + exact sealed P/D profiles, one captured request G/E | PASS, Hosted CPU E0 |
| Fully resident simulated D2 excluded by accepted Authority/RequestPath | PASS, actual gateway and native Qwen fixture |
| Invalid/missing witnesses/identity, partial/stale D2, D1 fallback while D1 valid | PASS for tested E0 cases; absent provenance rejects startup; E1 readiness not exercised |
| Coroutine progress, shutdown, replay, race | PASS within audited static configuration |
| Broad regression | PARTIAL, known INV1 failure retained; earlier localhost restriction separately explained/retested |
| All host accounting warnings resolved | NOT CLAIMED |
| E1 activation, independent role picker, command/status transport | NOT IMPLEMENTED / not authorized |
| Real live bootstrap, full Real/Hosted parity, real engine readiness, GPU fidelity | NOT TESTED / not established |
| Dynamic engine replacement, host reroute, real graceful drain | NOT ESTABLISHED |
| Published schema release | NOT RELEASED |

The smallest next owner decision is external acceptance of this E0 evidence, followed by a separately scoped plan for the required E1 readiness/control seam and fixed independent role-selection semantics. No later increment has started. Keep the native authority and accepted RequestPath as the sole eligibility implementation; no BLIS state-machine substitute is needed.

Effort receipt: measured single-agent elapsed proxy plus 0.5h initial-preflight allowance, rounded up to 2.75h against 10h (7.25h remaining). This is not separately measured human engineering labor. EFFORT.json records the timing basis.
