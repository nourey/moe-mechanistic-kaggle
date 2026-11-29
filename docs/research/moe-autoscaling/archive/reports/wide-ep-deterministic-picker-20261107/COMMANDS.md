# Commands and environment receipts

## before-picker

```json
{
  "command": [
    "/private/tmp/host-gate-recovery-20261104.xUzvU8/downloads/golang.org/toolchain@v0.0.1-go1.27.2.darwin-arm64/bin/go",
    "test",
    "-p",
    "2",
    "-count=1",
    "-v",
    "github.com/llm-d/llm-d-router/cmd/epp/runner",
    "-run",
    "^TestResearchConfiguredDeterministicRankPicker$"
  ],
  "cwd": "/Users/ayberk/dev/inference-sim",
  "environment": {
    "GOTOOLCHAIN": "local",
    "GOWORK": "/private/tmp/wide-ep-static-topology-20261106/go.work",
    "GOPROXY": "off",
    "GOSUMDB": "off",
    "GOFLAGS": "-mod=readonly",
    "GOENV": "off",
    "CGO_ENABLED": "0",
    "GOMAXPROCS": "4",
    "GOMODCACHE": "/private/tmp/wide-ep-discovery-witness-20261105/modcache",
    "GOCACHE": "/private/tmp/wide-ep-eligibility-kernel-20261106/buildcache"
  },
  "exit_code": 1,
  "elapsed_seconds": 13.93477201461792
}
```

## broad-core

```json
{
  "command": [
    "/private/tmp/host-gate-recovery-20261104.xUzvU8/downloads/golang.org/toolchain@v0.0.1-go1.27.2.darwin-arm64/bin/go",
    "test",
    "-p",
    "2",
    "-count=1",
    "-timeout=180s",
    "-v",
    "./sim/llmd",
    "./sim/cluster",
    "github.com/llm-d/llm-d-router/pkg/embed",
    "github.com/inference-sim/blis-schemas/embed"
  ],
  "cwd": "/Users/ayberk/dev/inference-sim",
  "environment": {
    "GOTOOLCHAIN": "local",
    "GOWORK": "/private/tmp/wide-ep-static-topology-20261106/go.work",
    "GOPROXY": "off",
    "GOSUMDB": "off",
    "GOFLAGS": "-mod=readonly",
    "GOENV": "off",
    "CGO_ENABLED": "0",
    "GOMAXPROCS": "4",
    "GOMODCACHE": "/private/tmp/wide-ep-discovery-witness-20261105/modcache",
    "GOCACHE": "/private/tmp/wide-ep-eligibility-kernel-20261106/buildcache"
  },
  "exit_code": 1,
  "elapsed_seconds": 69.82397985458374
}
```

## hosted-picker

```json
{
  "command": [
    "/private/tmp/host-gate-recovery-20261104.xUzvU8/downloads/golang.org/toolchain@v0.0.1-go1.27.2.darwin-arm64/bin/go",
    "test",
    "-p",
    "2",
    "-count=1",
    "-v",
    "./sim/llmd",
    "./cmd",
    "-run",
    "^Test(HostedE0DeterministicRankPicker|WideEPStaticQwenHostedE0ResidentExclusion)$"
  ],
  "cwd": "/Users/ayberk/dev/inference-sim",
  "environment": {
    "GOTOOLCHAIN": "local",
    "GOWORK": "/private/tmp/wide-ep-static-topology-20261106/go.work",
    "GOPROXY": "off",
    "GOSUMDB": "off",
    "GOFLAGS": "-mod=readonly",
    "GOENV": "off",
    "CGO_ENABLED": "0",
    "GOMAXPROCS": "4",
    "GOMODCACHE": "/private/tmp/wide-ep-discovery-witness-20261105/modcache",
    "GOCACHE": "/private/tmp/wide-ep-eligibility-kernel-20261106/buildcache"
  },
  "exit_code": 0,
  "elapsed_seconds": 12.181349754333496
}
```

## module-identities

```json
{
  "command": [
    "/private/tmp/host-gate-recovery-20261104.xUzvU8/downloads/golang.org/toolchain@v0.0.1-go1.27.2.darwin-arm64/bin/go",
    "list",
    "-m",
    "-json",
    "all"
  ],
  "cwd": "/Users/ayberk/dev/inference-sim",
  "environment": {
    "GOTOOLCHAIN": "local",
    "GOWORK": "/private/tmp/wide-ep-static-topology-20261106/go.work",
    "GOPROXY": "off",
    "GOSUMDB": "off",
    "GOFLAGS": "-mod=readonly",
    "GOENV": "off",
    "CGO_ENABLED": "0",
    "GOMAXPROCS": "4",
    "GOMODCACHE": "/private/tmp/wide-ep-discovery-witness-20261105/modcache",
    "GOCACHE": "/private/tmp/wide-ep-eligibility-kernel-20261106/buildcache"
  },
  "exit_code": 0,
  "elapsed_seconds": 0.0986180305480957
}
```

## picker-unit-real

```json
{
  "command": [
    "/private/tmp/host-gate-recovery-20261104.xUzvU8/downloads/golang.org/toolchain@v0.0.1-go1.27.2.darwin-arm64/bin/go",
    "test",
    "-p",
    "2",
    "-count=1",
    "-v",
    "github.com/llm-d/llm-d-router/pkg/epp/framework/plugins/requestcontrol/screener/groupeligibility",
    "github.com/llm-d/llm-d-router/cmd/epp/runner",
    "-run",
    "^Test(RankPicker|ResearchConfigured(DeterministicRankPicker|RankPickerRefuses))"
  ],
  "cwd": "/Users/ayberk/dev/inference-sim",
  "environment": {
    "GOTOOLCHAIN": "local",
    "GOWORK": "/private/tmp/wide-ep-static-topology-20261106/go.work",
    "GOPROXY": "off",
    "GOSUMDB": "off",
    "GOFLAGS": "-mod=readonly",
    "GOENV": "off",
    "CGO_ENABLED": "0",
    "GOMAXPROCS": "4",
    "GOMODCACHE": "/private/tmp/wide-ep-discovery-witness-20261105/modcache",
    "GOCACHE": "/private/tmp/wide-ep-eligibility-kernel-20261106/buildcache"
  },
  "exit_code": 0,
  "elapsed_seconds": 9.375116109848022
}
```

## real-first

```json
{
  "command": [
    "/private/tmp/host-gate-recovery-20261104.xUzvU8/downloads/golang.org/toolchain@v0.0.1-go1.27.2.darwin-arm64/bin/go",
    "test",
    "-p",
    "2",
    "-count=1",
    "-v",
    "github.com/llm-d/llm-d-router/cmd/epp/runner",
    "-run",
    "^TestResearchConfiguredDeterministicRankPicker$"
  ],
  "cwd": "/Users/ayberk/dev/inference-sim",
  "environment": {
    "GOTOOLCHAIN": "local",
    "GOWORK": "/private/tmp/wide-ep-static-topology-20261106/go.work",
    "GOPROXY": "off",
    "GOSUMDB": "off",
    "GOFLAGS": "-mod=readonly",
    "GOENV": "off",
    "CGO_ENABLED": "0",
    "GOMAXPROCS": "4",
    "GOMODCACHE": "/private/tmp/wide-ep-discovery-witness-20261105/modcache",
    "GOCACHE": "/private/tmp/wide-ep-eligibility-kernel-20261106/buildcache"
  },
  "exit_code": 1,
  "elapsed_seconds": 2.0007970333099365
}
```

## real-second

```json
{
  "command": [
    "/private/tmp/host-gate-recovery-20261104.xUzvU8/downloads/golang.org/toolchain@v0.0.1-go1.27.2.darwin-arm64/bin/go",
    "test",
    "-p",
    "2",
    "-count=1",
    "-v",
    "github.com/llm-d/llm-d-router/cmd/epp/runner",
    "-run",
    "^TestResearchConfiguredDeterministicRankPicker$"
  ],
  "cwd": "/Users/ayberk/dev/inference-sim",
  "environment": {
    "GOTOOLCHAIN": "local",
    "GOWORK": "/private/tmp/wide-ep-static-topology-20261106/go.work",
    "GOPROXY": "off",
    "GOSUMDB": "off",
    "GOFLAGS": "-mod=readonly",
    "GOENV": "off",
    "CGO_ENABLED": "0",
    "GOMAXPROCS": "4",
    "GOMODCACHE": "/private/tmp/wide-ep-discovery-witness-20261105/modcache",
    "GOCACHE": "/private/tmp/wide-ep-eligibility-kernel-20261106/buildcache"
  },
  "exit_code": 0,
  "elapsed_seconds": 11.359501123428345
}
```

## regression-normal

```json
{
  "command": [
    "/private/tmp/host-gate-recovery-20261104.xUzvU8/downloads/golang.org/toolchain@v0.0.1-go1.27.2.darwin-arm64/bin/go",
    "test",
    "-p",
    "2",
    "-count=1",
    "-timeout=240s",
    "-v",
    "./cmd",
    "./sim/llmd",
    "./sim/cluster",
    "github.com/llm-d/llm-d-router/pkg/embed",
    "github.com/llm-d/llm-d-router/cmd/epp/runner",
    "github.com/llm-d/llm-d-router/pkg/epp/config/loader",
    "github.com/llm-d/llm-d-router/pkg/epp/framework/plugins/requestcontrol/screener/groupeligibility",
    "github.com/llm-d/llm-d-router/pkg/epp/requestcontrol",
    "github.com/llm-d/llm-d-router/pkg/epp/datastore",
    "github.com/llm-d/llm-d-router/pkg/epp/controller",
    "github.com/inference-sim/blis-schemas/embed",
    "github.com/llm-d/llm-d-router/pkg/epp/scheduling",
    "-run",
    "^Test(HostedE0|WideEP|Static|Synthetic|PDInFlightAccounting|DPLockstep|DPReplica|PD_Disagg|Gateway_|Determinism_|RouterImport|MultipleTargetPorts|DisaggregatedDecision|UnsupportedPluginIsRefusedBeforeItsConstructorRuns|RefusalPrecedence|FactoriesRestored|CheckRunsFirstAndUnwrapped|RunCmd_KernelBackend_DisaggregatedDataParallel|Research|Registration|Request|RankPicker|Authority|Discovery|Pod|Pool)"
  ],
  "cwd": "/Users/ayberk/dev/inference-sim",
  "environment": {
    "GOTOOLCHAIN": "local",
    "GOWORK": "/private/tmp/wide-ep-static-topology-20261106/go.work",
    "GOPROXY": "off",
    "GOSUMDB": "off",
    "GOFLAGS": "-mod=readonly",
    "GOENV": "off",
    "CGO_ENABLED": "0",
    "GOMAXPROCS": "4",
    "GOMODCACHE": "/private/tmp/wide-ep-discovery-witness-20261105/modcache",
    "GOCACHE": "/private/tmp/wide-ep-eligibility-kernel-20261106/buildcache"
  },
  "exit_code": 0,
  "elapsed_seconds": 38.49340200424194
}
```

## regression-race

```json
{
  "command": [
    "/private/tmp/host-gate-recovery-20261104.xUzvU8/downloads/golang.org/toolchain@v0.0.1-go1.27.2.darwin-arm64/bin/go",
    "test",
    "-race",
    "-p",
    "2",
    "-count=1",
    "-timeout=240s",
    "-v",
    "./cmd",
    "./sim/llmd",
    "./sim/cluster",
    "github.com/llm-d/llm-d-router/pkg/embed",
    "github.com/llm-d/llm-d-router/cmd/epp/runner",
    "github.com/llm-d/llm-d-router/pkg/epp/config/loader",
    "github.com/llm-d/llm-d-router/pkg/epp/framework/plugins/requestcontrol/screener/groupeligibility",
    "github.com/llm-d/llm-d-router/pkg/epp/requestcontrol",
    "github.com/llm-d/llm-d-router/pkg/epp/datastore",
    "github.com/llm-d/llm-d-router/pkg/epp/controller",
    "github.com/inference-sim/blis-schemas/embed",
    "github.com/llm-d/llm-d-router/pkg/epp/scheduling",
    "-run",
    "^Test(HostedE0|WideEP|Static|Synthetic|PDInFlightAccounting|DPLockstep|DPReplica|PD_Disagg|Gateway_|Determinism_|RouterImport|MultipleTargetPorts|DisaggregatedDecision|UnsupportedPluginIsRefusedBeforeItsConstructorRuns|RefusalPrecedence|FactoriesRestored|CheckRunsFirstAndUnwrapped|RunCmd_KernelBackend_DisaggregatedDataParallel|Research|Registration|Request|RankPicker|Authority|Discovery|Pod|Pool)"
  ],
  "cwd": "/Users/ayberk/dev/inference-sim",
  "environment": {
    "GOTOOLCHAIN": "local",
    "GOWORK": "/private/tmp/wide-ep-static-topology-20261106/go.work",
    "GOPROXY": "off",
    "GOSUMDB": "off",
    "GOFLAGS": "-mod=readonly",
    "GOENV": "off",
    "CGO_ENABLED": "1",
    "GOMAXPROCS": "4",
    "GOMODCACHE": "/private/tmp/wide-ep-discovery-witness-20261105/modcache",
    "GOCACHE": "/private/tmp/wide-ep-eligibility-kernel-20261106/buildcache"
  },
  "exit_code": 0,
  "elapsed_seconds": 165.2228879928589
}
```

## scheduler-normal

```json
{
  "command": [
    "/private/tmp/host-gate-recovery-20261104.xUzvU8/downloads/golang.org/toolchain@v0.0.1-go1.27.2.darwin-arm64/bin/go",
    "test",
    "-p",
    "2",
    "-count=1",
    "-timeout=180s",
    "-v",
    "github.com/llm-d/llm-d-router/pkg/epp/scheduling"
  ],
  "cwd": "/Users/ayberk/dev/inference-sim",
  "environment": {
    "GOTOOLCHAIN": "local",
    "GOWORK": "/private/tmp/wide-ep-static-topology-20261106/go.work",
    "GOPROXY": "off",
    "GOSUMDB": "off",
    "GOFLAGS": "-mod=readonly",
    "GOENV": "off",
    "CGO_ENABLED": "0",
    "GOMAXPROCS": "4",
    "GOMODCACHE": "/private/tmp/wide-ep-discovery-witness-20261105/modcache",
    "GOCACHE": "/private/tmp/wide-ep-eligibility-kernel-20261106/buildcache"
  },
  "exit_code": 0,
  "elapsed_seconds": 8.071238994598389
}
```

## scheduler-race

```json
{
  "command": [
    "/private/tmp/host-gate-recovery-20261104.xUzvU8/downloads/golang.org/toolchain@v0.0.1-go1.27.2.darwin-arm64/bin/go",
    "test",
    "-race",
    "-p",
    "2",
    "-count=1",
    "-timeout=180s",
    "-v",
    "github.com/llm-d/llm-d-router/pkg/epp/scheduling"
  ],
  "cwd": "/Users/ayberk/dev/inference-sim",
  "environment": {
    "GOTOOLCHAIN": "local",
    "GOWORK": "/private/tmp/wide-ep-static-topology-20261106/go.work",
    "GOPROXY": "off",
    "GOSUMDB": "off",
    "GOFLAGS": "-mod=readonly",
    "GOENV": "off",
    "CGO_ENABLED": "1",
    "GOMAXPROCS": "4",
    "GOMODCACHE": "/private/tmp/wide-ep-discovery-witness-20261105/modcache",
    "GOCACHE": "/private/tmp/wide-ep-eligibility-kernel-20261106/buildcache"
  },
  "exit_code": 0,
  "elapsed_seconds": 14.149401903152466
}
```
