# Bounded changed-library host CPU linkage gate

2026-11-04 · PASS for the approved two-test-file gate. M1-002 remains IN_PROGRESS and G0 remains unapproved.

## Provenance and exact diff

Host /Users/ayberk/dev/inference-sim, HEAD 5281fc964fb6053af40ffea24ddb3307374f1943, branch cp-001-m1-001. Native /Users/ayberk/dev/blis-vllm, HEAD 99d3fd73d0814bfcb54ff263d7f79accbaccba2e, branch codex/cp003-native-waiting. before.json and after.json include the exact changed-file inventories and hashes, native eight-file verification, unchanged host tracked delta, and unchanged module locks. host-linkage.patch is incremental from the accepted host baseline and contains both untracked test files' changes, with the previously accepted ownership test as its preimage.

Pinned offline caches/toolchain come from /private/tmp/host-gate-recovery-20261104.xUzvU8. Both pre-edit compile-only builds reproduced the accepted graph, module selections, compatibility package directories and Go build metadata. The released library remained pinned to v0.32.0. The replacement resolves that version to the accepted durable native source through the external go.work. The final observer test binary retains the same replacement build metadata. The dependency recovery archive is host-gate-recovery-20261104-evidence.zip, SHA-256 652b7f7a059aa65f5619de7470fbe342f8cb2e203722310bf30b227a5982c5d0. All build workspaces, binaries and output are outside the source repositories.

## Runtime acceptance

| Check | Result | Observed evidence |
|---|---|---|
| Compatibility constructor and fixture | PASS | The real .31 Qwen factory produced distinct P and D1 DP2 groups, four external rank endpoints, 4096/2048 blocks per P/D rank. The fixture witness binds the accepted architecture digest and exact serialized generated requests and bindings. A contradictory attention witness was refused atomically on both groups. |
| First landed-but-unadmitted D1 checkpoint | PASS | At 5085714 µs the priority-10 callback saw zero decode steps, native TRANSFER_ONLY status SUPPORTED, instance_2/rank0 cp002-00_decode landed and deferred, the same destination pull ID as the pending read, no active pull for that ID, no running or scheduled work, and 128 live blocks with one landed headroom block. Instance_3/rank1 still owned cp002-01_decode's active pull. P rank0 released its hold and P rank1 retained its own. Source and destination IDs were qualified by separate endpoints and child IDs even where their numeric IDs were both 1. |
| Decision and post-finish timing | PASS | At the same 5085714 µs tick, the next observed DP_DECISION admitted cp002-00_decode into running and positive-token scheduled work and cleared its deferred/landed memberships. Both D ranks share interval [5085714,5096150]. POST_FINISH for both was UNAVAILABLE at step start and visible at 5096150 µs with no scheduled population. P source-hold reads also use one matched group interval. |
| Population and serving non-interference | PASS | Checked disjoint/exhaustive waiting partitions, running/scheduled/remote ownership and rank-local KV conservation. Observer disabled, enabled and repeated enabled runs produced the same serving trace SHA-256 06d3e938c682bc70da94827f26c378afae1fc4742a9e498d83a437bb7832cc8b. Repeated enabled phase receipt SHA-256 24e5b93d0ed18a6986033464174c87cd80c024a5264da400f0f5f36387c3e10a. All matched the reference parent binding and lifecycle. Host in-flight samples drained to zero. |
| Existing released/replacement tests | PASS | 11 selected cmd functions and six TestPDInFlightAccounting functions per leg. All 16 Qwen .31 and .29 CLI artifacts matched byte-for-byte, including stdout/stderr, metrics and trace files. Matched Rapid seed 1104 produced identical normalized regression streams and 16 finite-horizon accounting warnings per leg. The replacement also passed two new functions. |

## Attempts and comparison rules

- The first source receipt mistakenly counted four already-verified unchanged files as dirty. Correcting its expected set confirmed the existing hashes. No code was edited before the preflight builds.
- The first released runtime invocation found Go 1.26.5 through a nested PATH lookup. Pinned PATH corrected this without repository or dependency changes.
- The first new positive run failed closed with an empty witness. The initial fixture populated it after NewClusterSimulator had already constructed engines. The final fixture binds the workload and witness before construction. The original failure and intermediate sources are retained.
- Unseeded Rapid runs produced different finite-horizon samples by design. Seeded comparison uses identical generated demand. The comparator removes only wall clock fields, elapsed test durations, generated CLI temp directories, shifted ownership test line numbers, and ordering of the three existing malformed-JSON map cases. Full logs and pre-normalization differences are retained. No warning suppression was used.
- commands, env records, exit-code files, stdout/stderr, source snapshots, observations.json and RESULTS.json are in this bundle. Test binaries remain in scratch. The review ZIP contains their build metadata and hashes rather than the binaries themselves.

## Boundary and effort

The CLI regression path remains observer-off. The observer checkpoint uses the test gateway and static two-request synthetic timing. The evidence covers the observed native phases and sampled fixture trajectories. Native drain tests are separately accepted evidence. Production collection, host reroute, real-vLLM graceful drain, GPU behavior, activation and calibration are outside this gate.

Estimated session effort is 10 minutes against the existing 15 hours 30 minutes remaining. Estimated balance is 15 hours 20 minutes under the original 16-hour ceiling.
