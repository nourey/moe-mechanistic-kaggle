# Commands and environment receipts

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
  "elapsed_seconds": 79.68710088729858
}
```

## cli-build-info

```json
{
  "command": [
    "/private/tmp/host-gate-recovery-20261104.xUzvU8/downloads/golang.org/toolchain@v0.0.1-go1.27.2.darwin-arm64/bin/go",
    "version",
    "-m",
    "/private/tmp/wide-ep-hosted-intervention-20261107/blis-hosted-ct"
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
  "elapsed_seconds": 0.12700772285461426
}
```

## cli-build

```json
{
  "command": [
    "/private/tmp/host-gate-recovery-20261104.xUzvU8/downloads/golang.org/toolchain@v0.0.1-go1.27.2.darwin-arm64/bin/go",
    "build",
    "-p",
    "2",
    "-o",
    "/private/tmp/wide-ep-hosted-intervention-20261107/blis-hosted-ct",
    "."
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
  "elapsed_seconds": 16.907959699630737
}
```

## compile

```json
{
  "command": [
    "/private/tmp/host-gate-recovery-20261104.xUzvU8/downloads/golang.org/toolchain@v0.0.1-go1.27.2.darwin-arm64/bin/go",
    "test",
    "-p",
    "2",
    "-run",
    "^$",
    "./sim/llmd",
    "./cmd",
    "github.com/llm-d/llm-d-router/pkg/embed"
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
  "elapsed_seconds": 19.254036903381348
}
```

## first-focused

```json
{
  "command": [
    "/private/tmp/host-gate-recovery-20261104.xUzvU8/downloads/golang.org/toolchain@v0.0.1-go1.27.2.darwin-arm64/bin/go",
    "test",
    "-p",
    "2",
    "-count=1",
    "-timeout=120s",
    "-v",
    "./cmd",
    "./sim/llmd",
    "github.com/llm-d/llm-d-router/pkg/embed",
    "-run",
    "^Test(WideEPHostedIntervention|HostedIntervention|HostedEligibility)"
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
  "elapsed_seconds": 16.31839418411255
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
  "elapsed_seconds": 0.10521602630615234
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
    "^Test(HostedE0|HostedIntervention|HostedEligibility|WideEP|Static|Synthetic|PDInFlightAccounting|DPLockstep|DPReplica|PD_Disagg|Gateway_|Determinism_|RouterImport|MultipleTargetPorts|DisaggregatedDecision|UnsupportedPluginIsRefusedBeforeItsConstructorRuns|RefusalPrecedence|FactoriesRestored|CheckRunsFirstAndUnwrapped|RunCmd_KernelBackend_DisaggregatedDataParallel|Research|Registration|Request|RankPicker|Authority|Discovery|Pod|Pool)"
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
  "elapsed_seconds": 59.571770906448364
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
    "^Test(HostedE0|HostedIntervention|HostedEligibility|WideEP|Static|Synthetic|PDInFlightAccounting|DPLockstep|DPReplica|PD_Disagg|Gateway_|Determinism_|RouterImport|MultipleTargetPorts|DisaggregatedDecision|UnsupportedPluginIsRefusedBeforeItsConstructorRuns|RefusalPrecedence|FactoriesRestored|CheckRunsFirstAndUnwrapped|RunCmd_KernelBackend_DisaggregatedDataParallel|Research|Registration|Request|RankPicker|Authority|Discovery|Pod|Pool)"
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
  "elapsed_seconds": 209.77245497703552
}
```

