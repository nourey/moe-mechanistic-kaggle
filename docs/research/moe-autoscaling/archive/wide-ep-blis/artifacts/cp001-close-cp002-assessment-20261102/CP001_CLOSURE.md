# CP-001 closure — bounded CPU logical fixture

Recorded 2026-11-02. This is a retrospective record of the previously reported execution and the owner's external-review disposition; **no test was rerun for this closure**. Current user message, “Close CP-001 and Prepare M1-002 Source-Gap Assessment”, explicitly accepts M1-001 as **VALIDATED within its bounded CPU-only logical fixture scope**. It expressly excludes GPU fidelity, physical KV-transfer correctness, cross-binary trace portability and full M1 acceptance. This accepts the task result, not the outstanding architecture decisions or G0.

## Source identity

Checkout `/Users/ayberk/inference-sim`, local branch `cp-001-m1-001`, base/HEAD `5281fc964fb6053af40ffea24ddb3307374f1943`; changes uncommitted. Read-only inspection on closure reconfirmed these five files and hashes. The sixth permitted file, `cmd/engine_driver_build.go`, was not changed.

| File | SHA256 |
|---|---|
| `cmd/engine_build.go` | `708bfb458aefb6886c199311c2058589e541d8aecfd6939eea45421fbf0e3254` |
| `cmd/testdata/wide-ep-blis/fd001-cpu-inputs.json` | `ef164a8ab0d4b19474f4498611c02b8e0ff2f9bf7dfbbc257b44b7932170589c` |
| `cmd/wide_ep_blis_fixture.go` | `a0994158bbb21ee97c81b4fc3a87cf7391af7da7c7d6d8ba10f98b5eb98b46e9` |
| `cmd/wide_ep_blis_fixture_test.go` | `3bab0cc1503814104412cffdea2e0454824f000403f394aecf430ac245c413f5` |
| `testdata/scenarios/qwen3-30b-a3b-h100-1p1d-dp2-v031.yaml` | `9733943facc0d694fbf49ea0ee7601b038a9784c2a442c4503402b211b3a6b70` |

Dependencies: blis-vllm v0.32.0 at `99d3fd73d0814bfcb54ff263d7f79accbaccba2e` **using compatibility .31, not core .32**; latency-kernel v0.4.0 at `726f64b8327fcdff932c51cd84053b13141ed997`; schemas v0.8.0 at `63bca77dd2a98ba51ad6e3f1bcf035a24dadd854`. `go.mod` requires Go1.27.2. Current module-lock hashes and Git state are in [SOURCE_STATE.json](SOURCE_STATE.json). No dependency update was made for closure. The previous execution reported Darwin/arm64, actual cached Go1.27.2 (not the launcher Go1.26.5), `GOTOOLCHAIN=local`, `-mod=readonly`, task-local GOMODCACHE/GOCACHE, offline file GOPROXY.

## Previously reported execution, not a new execution

The reported final `./cmd` selection exited0; all **11 top-level test functions** passed (package elapsed4.624s). Subtests/Rapid trials are not additional top-level functions.

| Function | Production path / bounded assertion |
|---|---|
| `TestResolveDPPlacement_IsAPerRankExpansion` | `cmd/dp_placement.go` placement expansion; Rapid100 cases |
| `TestOnlyTheBuildSiteBuildsTheEngineConfiguration` | Existing architectural source guard over configuration construction; not inference execution |
| `TestNoEngineConfigValuesOutsideTheBuildSite` | Existing architectural source guard; not inference execution |
| `TestCmdChecksNoEngineSettingTheBuildSiteAdopts` | Existing architectural source guard; not inference execution |
| `TestRunCmd_KernelBackend_DisaggregatedDataParallel` | Existing .29 MiniMax TP4×DP2/EP P/D CLI run and same-context replay, 20 requests |
| `TestKernelPools_TransferTime_IsThePlacedPairsPrice` | Existing placed-pair pricing path; Rapid100 cases, not measured transfer latency |
| `TestWideEPFixtureInputAndResourceLedger` | New JSON validation/resource ledger, six symbolic devices/four active endpoints/inert D2 |
| `TestWideEPFixtureRejectsInvalidInputs` | New input rejection, 34 negative subcases |
| `TestWideEPFixtureRealConstructorsAndRankMapping` | `build.OpenPools`/model/settings, `rolesOf`/pool overrides/`compatEngineFactory`→`contract.NewDPGroup`/rank drivers; exact .31 selector, Qwen geometry and per-rank KV adoption |
| `TestWideEPFixtureRefusesContextDrift` | Fixture guard against selected source/config drift, four subcases |
| `TestWideEPFixtureCLIRunAndLogicalReplay` | Actual CLI `run`→kernel pools/config/compat DP groups→cluster P/D, then `replay`; 20 requests, four endpoints, stdout equality and two KV provenance receipts |

Recorded test selection (not executed here):

```text
go test -mod=readonly ./cmd -run '^(TestWideEPFixture.*|TestRunCmd_KernelBackend_DisaggregatedDataParallel|TestKernelPools_TransferTime_IsThePlacedPairsPrice|TestOnlyTheBuildSiteBuildsTheEngineConfiguration|TestNoEngineConfigValuesOutsideTheBuildSite|TestCmdChecksNoEngineSettingTheBuildSiteAdopts|TestResolveDPPlacement_IsAPerRankExpansion)$' -count=1 -v
```

Recorded environment: direct binary `/private/tmp/blis-m0-001-20261030/gomod/golang.org/toolchain@v0.0.1-go1.27.2.darwin-arm64/bin/go`; `GOMODCACHE=/private/tmp/cp001-m1-001-20261101/gomod`; `GOCACHE=/private/tmp/cp001-m1-001-20261101/gocache`; `GOPROXY=file:///private/tmp/blis-m0-001-20261030/gomod/cache/download`; `GOTOOLCHAIN=local`; PATH began with that toolchain's bin, followed by system directories. This records the reported command's substantive arguments/environment. The original complete shell wrapper and raw terminal stream were not retained as canonical filesystem artifacts available to this closure; this document is **not a reconstructed raw log**. Evidence strength is prior reported execution + reviewed source + explicit owner acceptance, not independent re-execution. No new exit/success claim is inferred from reading assertions.

## Acceptance and limitations

| Criterion | Disposition / evidence |
|---|---|
| Selected .31 compatibility / no .32 fallback | PASS within fixture: real-constructor test |
| Qwen TP1/PP1/DP2/EP2 and rank mapping | PASS: constructor/settings tests; source/config inspection |
| Four active P/D1 endpoints, six resource IDs, inert D2 | PASS: ledger + constructor + CLI count; no loaded/ready D2 engine |
| Explicit per-rank KV, provenance and invalid-input refusal | PASS for recognized frozen fixture: ledger/rejection/context/constructor/receipt tests; P4096 blocks/rank, D1 2048, equal within each DP2 group |
| Logical conservation / same-context replay | PASS: 20 injected/completed aggregate accounting, identical stdout and both capacity receipts |
| Existing selected .29 regression | PASS: existing CLI/replay and placed-pair tests, unchanged controls |
| GPU performance / physical KV / actual residency | NOT TESTED |
| Unique request-by-request lifecycle or block ownership proof | NOT TESTED by aggregate20 test; proposed M1-002 qualification |
| Cross-binary trace portability and complete input closure | NOT TESTED / unsupported guarantee; TraceV2 lacks embedded input-ledger hash |
| Full M1 / G0 | NOT ACCEPTED |

The synthetic two-node placement is not the real hardware choice. P totals8192 blocks, D1 totals4096; D2 has no engine, loaded weights, usable KV or readiness. Only positive equal within-group rank capacities are supported. No measured runtime headroom, communication overlap, actual GPU allocation or fidelity follows.

The adapter recognizes the exact scenario basename. A renamed/copied fixture can bypass this adapter and use normal kernel-derived capacity; that possibility was identified by source inspection, not an executed renamed-fixture test. Source guards cover selected scenario/model metadata, not every network/hardware/registry/CLI input. Capacity override receipts are emitted only when input differs from derived capacity. Same-context replay checks stdout/receipts, not every raw event trajectory, seed, binary or fresh A/A execution. Normal hold/reservation mechanisms are not qualified for real semantics by these11 functions.

Historical failed attempts remain failures: initial new-test uint/string conversion; incorrect interpretation of nil KV-layer full-attention sentinel; wrong metrics override field; stale resolved-catalog-root assumption; two architecture guards rejecting duplicated engine-knob adoption. Final changes corrected those mistakes, used the existing configuration authority and current `resolveCatalogRoot()`, and the reported final selection passed without changing the existing guards/.29 controls/dependencies. Raw intermediate logs are not recreated here. The40-hour authorization was a ceiling; no detailed timesheet survives to establish audited actual engineer-hours.

External disposition: owner reports independent external source review accepts the bounded result in the current instruction. No standalone signed reviewer report/identity was supplied. This is recorded as an owner-reported independent review, not an additional newly performed review or architecture approval. Closure edits only llm-d research documentation; the five validated source hashes remain unchanged.
