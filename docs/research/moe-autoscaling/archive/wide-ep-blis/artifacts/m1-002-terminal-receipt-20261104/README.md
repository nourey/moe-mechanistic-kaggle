# M1-002 terminal receipt export

**PASS for the bounded two-request CPU terminal receipt gate.** Host base `5281fc964fb6053af40ffea24ddb3307374f1943` on `cp-001-m1-001`. Native base `99d3fd73d0814bfcb54ff263d7f79accbaccba2e` on `codex/cp003-native-waiting`, with the eight accepted source changes. The only source change in this increment is `cmd/wide_ep_blis_linkage_test.go`. Both dependency-lock pairs and all other accepted source hashes match.

| Parent | P → D | P departure | Transfer complete / D enqueue | D departure | Parent completion / OnDone.at | OnDone dispatch tick |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| cp002-00 | instance_0 → instance_2 | 85,714 | 5,085,714 | 5,409,264 | 5,410,041 | 5,398,826 |
| cp002-01 | instance_1 → instance_3 | 85,714 | 10,085,714 | 10,409,264 | 10,410,041 | 10,398,826 |

All timestamps are BLIS simulated microseconds. Transfer start is 85,714 for both parents. The terminal callback provides its timestamp, parent request ID and outcome directly. The wrapper also reads the current cluster tick during the callback. The host can process a native step at its start while assigning terminal values from its modeled end. Both parent completion values equal D departure plus 777 µs of configured host overhead. Both parents and all four children completed. Each receipt run has two callbacks, two completed parents, four distinct bound children, no duplicate or orphan terminal records, and zero final host in-flight requests.

The parent ledger and bound child pointers supply lifecycle fields. The simulator's `sim/engine_driver.go` function `complete` records child departure and state. `sim/cluster/cluster.go` functions `detectPrefillCompletions` and `detectDecodeCompletions` copy or derive the parent timestamps. `sim/cluster/gateway.go` function `parentDone` forwards the authoritative parent callback. Child callbacks and production publication timestamps are unavailable in this fixture. The phase join uses each parent binding, endpoint, child ID and native phase receipt. Local transfer handle 1 belongs to four separate endpoint namespaces per run.

The retained phases show rank 0 landed and still deferred at 5,085,714, followed by a positive-token DP decision at that tick and an effective post-finish snapshot at 5,096,150. Rank 1 was still pulling in those snapshots. Its own later landing and enqueue times come from the parent ledger. This increment does not capture a second pre-admission checkpoint for rank 1. Separate retry or process-incarnation identity, production collection, real-vLLM parity, GPU fidelity, reroute and D2 are outside this result.

## Verify this archive

1. From the unpacked directory run `shasum -a 256 -c SHA256SUMS`.
2. Run `python3 verify.py`. It checks the one-file patch against both snapshots using Git, compares the retained build provenance and module graph, reconstructs the phase joins, and verifies the raw terminal records and replay checks. This review requires Python 3 and Git and works offline without the checkouts or Go cache.
3. For a fresh CPU run on the original host, use the exact sources in the receipts and the previously verified offline recovery root `/private/tmp/host-gate-recovery-20261104.xUzvU8`. Verify its toolchain from that recovery root's `downloads/golang.org/toolchain@v0.0.1-go1.27.2.darwin-arm64` directory using this bundle's `toolchain-receipt.sha256`. Run `bash run-offline.sh rerun` from an external writable copy of this bundle. Use a fresh attempt name each time. `HOST_GATE_OFFLINE_ROOT` can point to an equivalent recovered toolchain and cache. The script uses the included external workspace with the host as its sole `use`, and the exact version-specific local native replacement. The workspace paths point at the original host and native checkouts. The compiled binary is excluded from this review bundle. Its build metadata and hash are retained.

## Execution result

One selected test passed on the first build and test attempt with Go 1.27.2 on darwin/arm64. Both exit codes were zero. The full build and test streams are in `attempt-01`. No test attempt failed. The diagnostic phase listing initially used a scalar JSON query on array-valued phase records and was corrected in the standalone verifier. No test assertion was changed after execution.

The selected test ran a timing reference and four identical-input comparison scenarios with native observation disabled, native observation enabled, terminal receipt enabled, and terminal receipt enabled again. It compared serving samples, full parent lifecycles, outcomes and host accounting byte-for-byte. All three native-enabled phase traces matched the accepted 10 phase records and both terminal row arrays matched byte-for-byte. The serving digest matches the previously accepted replacement run. No released-leg tests, wider CPU regression suite or GPU tests were executed in this increment.
