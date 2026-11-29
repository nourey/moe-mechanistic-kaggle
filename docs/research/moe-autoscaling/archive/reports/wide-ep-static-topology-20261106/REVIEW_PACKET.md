# Static three-Pod / six-rank substrate — review packet

**Scoped result: PASS for topology/addressing CPU checks. Broad regression status: PARTIAL.** Submit for owner review; no automatic VALIDATED milestone status. M1-002 remains IN_PROGRESS and full G0 unapproved.

## Exact sources and allowlist

Host `/Users/ayberk/dev/inference-sim`, branch cp-001-m1-001, HEAD 5281fc964fb6053af40ffea24ddb3307374f1943. Router `/Users/ayberk/dev/llm-d-router`, branch codex/wide-ep-d2-eligibility, HEAD 3ee50d490cd99a5c7c1046b2171f4602e4c133b2. Native `/Users/ayberk/dev/blis-vllm` remains at accepted HEAD 99d3fd73d0814bfcb54ff263d7f79accbaccba2e with its eight accepted changes untouched.

No writable schema checkout existed. A separate complete source copy of the exact cached blis-schemas v0.8.0 was made at `/private/tmp/wide-ep-static-topology-20261106/schemas`. Only its two allowlisted files differ from the original. Its original module cache remains unchanged. `schema-module/` preserves the working schema module durably inside this bundle. This is an unreleased additive development patch over v0.8.0, not a newly published schema version or Git checkout.

Exactly twelve source/test files changed. All eleven accepted host files, seventeen accepted router files, eight accepted native files and every existing module lock match PRECHECK.json. No authority/RequestPath code, plugin allowlist, picker, benchmark, vLLM implementation or deployment file changed. No commits/pushes/PRs occurred. Canonical research documents were not edited.

| Repository-relative file (host/router/schema prefix) | SHA-256 |
| --- | --- |
| `host/sim/cluster/dp_replica.go` | `2daebf7911253f827fe0c03fc312eb85928d5eca59d056135c30679895957aa0` |
| `host/sim/cluster/static_pods_test.go` | `8383610dd2abc1d3b5fbbba341cf1834e8d674209e8cbf43ab8df598bcf361ca` |
| `host/sim/llmd/gateway.go` | `5d2a87c2816d62c26f8c46760988a1b08df260308f4eebb2265c474fb5cbcb1a` |
| `host/sim/llmd/support.go` | `618daf4c4e43d3a0699562c3c2fd22e6a66ca48ef67c576b5ebdc1e9e2a17da5` |
| `host/sim/llmd/server.go` | `1f0750322795a1cf6e23a3616b3b32569d80fca67fb7ec17ae5daef849e58b29` |
| `host/sim/llmd/rank_topology_test.go` | `4fc9c8e9ee95a7bf844b0be7b66f664982d96fb783069c98ddb2f193e2902645` |
| `host/cmd/wide_ep_blis_static_topology_test.go` | `7201a0f01627e28b29c0200d2056b26d1055ec5932b239c0f73173d36d2946e5` |
| `router/pkg/embed/router.go` | `96a45b284c50535a57196331d5d581d2e72b3c3114f58b4b0192d9b9ca60d2e9` |
| `router/pkg/embed/route.go` | `df248570094ff06f95e07b47800e98059df286acae839568299cf216040d83ca` |
| `router/pkg/embed/rank_topology_test.go` | `da9f683aaba4494576c5d688e3e44168b564f973462b9c161f76b0a2508c97ef` |
| `schema/embed/embed.go` | `a14660c1d29c05688c7a7f79df2735d0b144c40b27030177c5a216c8f1c90a5a` |
| `schema/embed/rank_topology_test.go` | `6fba1d316fb8f8988da3773da668e348de5c5d0532bfb6015dc483652bd01639` |

`host.patch`, `router.patch`, `schema.patch` are complete incremental diffs, including new untracked files. `base/` and `source/` permit patch reconstruction. VERIFICATION.json includes baselines, content hashes and preservation receipts. The schema Router interface is unchanged; structs gain optional versioned fields, and guarded removal is an optional separate capability.

## Reused execution semantics

Existing ClusterSimulator.buildDPReplicas, compatEngineFactory, contract.NewDPGroup/RankView and EngineDriver.JoinGroup continue to own grouping and stepping. No second engine, scheduler or MoE execution model was introduced. The new SetStaticPods API binds an explicit Pod/rank mapping to already constructed cluster DP replicas by their actual member IDs. It refuses caller-supplied execution-group/resource claims, cross-group ranks, duplicate addresses/incarnations, nonresident ranks, missing provenance, missing GPU allocation, unsupported TP/DP geometry and post-Run rebinding. Input-order shuffling cannot change membership. Descriptors return copied metadata/resources.

## Concrete static Qwen fixture

| Logical Pod | Actual engines | Addresses | Allocated simulated GPU suffixes | Per-rank KV blocks |
| --- | --- | --- | --- | --- |
| P / p | instance_0, instance_1 | ADDRESS_562ae54e8151:8000, :8001 | gpu-0, gpu-1 | 4096, 4096 |
| D1 / d1 | instance_2, instance_3 | ADDRESS_cbb122b02f23:8000, :8001 | gpu-2, gpu-3 | 2048, 2048 |
| D2 / d2 | instance_4, instance_5 | ADDRESS_4e50f98a756e:8000, :8001 | gpu-4, gpu-5 | 2048, 2048 |

The fixture uses one explicitly synthetic six-slot h100/80-GiB node, TP1/PP1/DP2/EP2 configuration, three distinct native compatibility .31 DPGroup objects and six RankViews with ranks 0/1 per group. This does not select physical GPU placement or establish GPU weight/workspace memory feasibility. The six distinct GPU IDs are allocated by the existing placement manager and read from each resident instance. D2 has two constructed ready engines with actual initialized scheduler/KV state before any requests. Total configured KV capacity is 16,384 blocks. In the pinned BF16 block unit, per-rank P/D capacities are synthetic 6/3 GiB; these are cache-capacity inputs, not memory-fit or latency calibration results.

The new fixture is confined to cmd/wide_ep_blis_static_topology_test.go. CP-001's original four-engine/inert-D2 fixture and frozen input bytes remain separate and unchanged. The new fixture reuses its verified model/kernel/pool inputs and explicitly constructs a third complete group; D2's capacity is an unmeasured synthetic D1-equivalent input. P/D transfer time in this fixture is explicitly synthetic 50,000 us.

Native probes demonstrate independent rank-local queue/KV state: D1 rank 0 allocates four blocks while rank 1 allocates zero; both observe the same one group step, with active mask [true,false], while D2 has zero group steps and unchanged state. Native dummy counts all-idle GROUP steps, not inactive ranks in an active step. A heavier peer in the same D1 group changes its modeled step duration (44,998 versus 20,740 us when the heavy request is in the separate D2 group). These are source-backed CPU model outputs, not measured EP communication performance.

## Address and identity contract

embed.SyntheticPodV1 and SyntheticRankV1 are additive opt-in contract types with scope `blis-synthetic-pod-v1`, explicit group/incarnation/provenance and two ordered rank ports. Nil Endpoint.SyntheticPod preserves legacy behavior. New versioned Pods must agree with both configured pool target ports. The embed adapter reuses real Pod reconciliation/rank expansion, with explicitly synthetic UID `synthetic:<incarnation>`; that marker is never qualified Kubernetes identity or live engine readiness.

SetEndpoint rejects invalid ports, duplicate/ambiguous address ownership, legacy collisions with versioned addresses and identity downgrades. A logical group is stable. IP changes require a new incarnation; replacements require the exact ReplacesIncarnation compare-and-swap precondition. RemoveEndpoint refuses unguarded deletion of a versioned Pod, while optional SyntheticPodRemovalV1 accepts only the expected current incarnation. Old replacement and deletion requests fail explicitly. This proves adapter replacement fencing; dynamic replacement/reconstruction of a running native engine world is outside this static increment.

Selected native metadata is returned as address-keyed SyntheticRanks receipts. BLIS checks the complete address and expected Pod/group/incarnation/provenance/rank before dispatch. Shared Pod IPs without ports and unknown ports resolve to no engine. Legacy valid single-port addresses and bare-IP behavior remain supported. Metrics scrapes on the two ports resolve to different engines and carry the actual group-local rank label. No Pod iteration order is used to guess group/rank ownership.

## Execution and results

Final frozen-source command receipts are `verified-selected-normal` and `verified-selected-race`: the same **68 top-level test functions PASS**, including all **16 new functions**, with **one expected delegated child-process helper SKIP**. No DATA RACE report occurred. The child is actually invoked by the passing TestDeterminism_AcrossProcesses harness. These are the same functions in two modes, not 136 independent tests.

The selected suite includes CP-001 fixture/input/run-replay checks, CP-002 ownership/linkage/terminal evidence tests, host in-flight accounting regressions, the .29 P/D/DP software control, existing lockstep/group tests, legacy gateway tests, import-boundary checks and Hosted refusal-policy regressions. All new static topology tests pass. Existing cross-process determinism tests pass. New static replay checks repeat placements and TTFT/E2E outcomes within the same process/binary; no new cross-binary trace portability guarantee is claimed.

Final broad normal run over all sim/llmd, sim/cluster, router pkg/embed and schema embed tests: **566 PASS, one FAIL, two SKIP**. The failure is TestINV1_NoInlineClusterConservationSums, reporting the unchanged accepted CP-002-R file sim/cluster/pd_inflight_accounting_test.go:245 (terminal-counter sum). Its SHA-256 still equals PRECHECK. An external overlay reverting the new cluster production file and excluding the new cluster test file reproduces exactly the same guard failure. The guard reads physical source files; the implicated file was neither overlaid nor changed. This establishes an existing accepted-source guard problem, not a new observed runtime bookkeeping failure. It was not suppressed, repaired or relabelled as passing. The two skips are the child helper and an existing dropped-parent projection test whose no-decode-drop precondition is unmet. No full-suite PASS or full-repository race-free claim is made.

The required port-discard negative control changes only an external Go overlay: every supplied port is replaced by 8000. The pre-traffic mapping test then fails because instance_1 is expected but instance_0 is returned. No production file is modified by that mutation. Raw failed output is retained.

Actual Qwen six-rank integration is also exercised through the existing Hosted EPP constructor and ordinary static P/D profiles: six parent requests complete, bindings identify valid P and D rank engines, with zero Pending requests and zero live gateway coroutines at the end. BOTH decode groups are ordinary candidates for the entire test. This is one static diagnostic, with no eligibility command, control/treatment comparison or treatment-effect claim. The separate injected P+D1 mechanical test leaves genuinely resident D2 idle by supplying no work to it; idleness is not evidence of routing exclusion.

## Dependency linkage

An external go.work has the host as its sole use module and explicit replacements for the local router, the isolated schema copy and accepted native blis-vllm. go.mod/go.sum are byte-for-byte preserved. Module-identities, package-directories and final-build-information outputs prove actual resolution and a successful offline main-binary build. Selected schema version is v0.8.0 with a local additive source replacement; router is its existing sentinel version with local replacement; native module v0.32.0 resolves to accepted local HEAD while the fixture executes compatibility engine version 0.31.0. These library/module labels do not identify a real GPU vLLM image.

The first cache location lacked required pflag v1.0.9 dependency metadata. The exact metadata already existed in the discovery-witness cache, which also contains the selected pflag v1.0.10. Reusing it resolved the graph offline. No different module version was fetched or selected, and no network recovery was performed. The earlier optional Embedded v0.7.0 cache block is not reported as recovered; this host workspace legitimately selects its pinned v0.8.0 dependency plus the explicitly authorized local schema patch.

## Attempt history

Every run's stdout, stderr, command, environment and exit code are preserved. Initial failures include: missing cache metadata; isolated schema-copy directory modes blocking gofmt's temporary file (fixed only on that newly created scratch copy); an undefined gateway abort helper corrected to the actual GatewayHost.Abort API; a test brace/constructor return-type compile error; an incorrect interpretation of the native dummy counter corrected from source; and reading an offered parent's AssignedInstance rather than its authoritative ParentRequest P/D bindings. None of those failed attempts is counted as passing evidence. The live routing test retained owner/binding assertions using ParentRequests and child pointers.

Three failing identity safety regressions exposed missing checks in the new adapter implementation: mixed legacy/versioned address collision, group change during replacement and IP change without incarnation replacement. Minimal checks inside the same approved router.go fixed them; original failing logs and pre-fix source are retained. No accepted authority/request-path implementation or existing assertion was changed.

## Acceptance and limits

| Requirement | Result | Evidence |
| --- | --- | --- |
| Three explicitly bound Pod groups; six resident native Qwen engines | PASS | fixture group identities, native RankView/DPGroup pointers, resource receipt |
| Two GPU allocations per group and rank-local cache capacity | PASS | actual allocated GPU IDs and engine Snapshot capacity |
| Independent scheduler/KV ownership and group-local coupling | PASS | native queue/allocation probe, shared group steps and causal same/cross-group probe |
| Exact same-IP/different-port dispatch | PASS | six-address pre-traffic assertions, live EPP/Qwen routing, port-loss mutation |
| Duplicate/unknown address and incarnation rejection | PASS | negative cases, versioned replacement/removal and stale receipt tests |
| Legacy single-port behavior and constructor-only router import boundary | PASS in executed tests | existing gateway, support and imports suites |
| Deterministic static replay | PASS within tested process/binary | static gateway and Qwen P/D repeated outcomes |
| Relevant selected normal/race verification | PASS with documented helper skip | same 68 functions; no detector reports |
| Broad normal suite | PARTIAL | 566 pass; unchanged accepted-source guard failure; two explained skips |
| Hot native engine/world replacement, host reroute/graceful drain | NOT TESTED / unsupported | static topology is bound before Run |
| Hosted eligibility/control/treatment | Explicitly refused | research plugin remains outside both hosted/signal allowlists |
| Real/Hosted parity, live readiness, GPU memory/EP/NIXL fidelity | NOT TESTED | requires separate gates and empirical qualification |

Remaining work requires separate approval: authoritative Hosted bootstrap/provider construction (current runner constructs before endpoints are registered), no-yield/fence audit, shared eligibility policy/registration enablement, fixed picker, command/status transport and independent C/S/I measurements. Synthetic UID/readiness cannot supply live readiness. A reviewed immutable distribution pin for the schema/host/router changes is also pending; this increment creates no release or commit.

The current substrate exposes library APIs and focused research tests; it does not add a new CLI/scenario serialization interface for the static topology or make existing TraceV2 portable across binaries. The schema source remains in the isolated scratch workspace and is also preserved in this archive.

Review packet status is a bounded implementation report, not owner acceptance. M1-002 stays IN_PROGRESS; G0 remains unapproved. Stop for review.

## Portable verification

Run `python3 verify.py` after extraction to check inventory, reconstruct all twelve files from three patches/base snapshots, validate final source hashes, inspect exact selected pass/skip sets, verify the expected mutation and retained broad failure, and join raw topology receipts to their stdout lines. This verifier runs no simulations and requires no network. COMMANDS.md records the original CPU commands and external cache/workspace paths. BINARY_SHA256.json retains the final binary hash/build-info link; the large binary itself remains in scratch.
