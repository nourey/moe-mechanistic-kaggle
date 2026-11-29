# Commands and environment receipts

## cli-missing-bootstrap

```json
{
  "command": [
    "/private/tmp/wide-ep-real-control-20261107/real-epp",
    "--endpoint-selector=model=qwen-fixture",
    "--config-file=/Users/ayberk/.codex/visualizations/2026/10/29/01a1889a-6f18-73c1-b09b-01f7a2241cbf/wide-ep-deterministic-picker-20261107/prefill-first.yaml",
    "--research-control-port=18080",
    "--research-control-token-file=/private/tmp/real-control-cli-l45ty3ln/token"
  ],
  "cwd": "/Users/ayberk/dev/inference-sim",
  "environment": {},
  "exit_code": 1,
  "elapsed_seconds": 2.565804958343506
}
```

## cli-refuses-leader-election

```json
{
  "command": [
    "/private/tmp/wide-ep-real-control-20261107/real-epp-final",
    "--endpoint-selector=model=qwen-fixture",
    "--endpoint-target-ports=8000,8001",
    "--config-file=/Users/ayberk/.codex/visualizations/2026/10/29/01a1889a-6f18-73c1-b09b-01f7a2241cbf/wide-ep-deterministic-picker-20261107/prefill-first.yaml",
    "--research-control-port=18080",
    "--research-control-token-file=/private/tmp/real-control-cli-lgjh8wcp/token",
    "--ha-enable-leader-election"
  ],
  "cwd": "/Users/ayberk/dev/inference-sim",
  "environment": {},
  "exit_code": 1,
  "elapsed_seconds": 0.05939316749572754
}
```

## cli-refuses-missing-bootstrap

```json
{
  "command": [
    "/private/tmp/wide-ep-real-control-20261107/real-epp-final",
    "--endpoint-selector=model=qwen-fixture",
    "--endpoint-target-ports=8000,8001",
    "--config-file=/Users/ayberk/.codex/visualizations/2026/10/29/01a1889a-6f18-73c1-b09b-01f7a2241cbf/wide-ep-deterministic-picker-20261107/prefill-first.yaml",
    "--research-control-port=18080",
    "--research-control-token-file=/private/tmp/real-control-cli-lgjh8wcp/token"
  ],
  "cwd": "/Users/ayberk/dev/inference-sim",
  "environment": {},
  "exit_code": 1,
  "elapsed_seconds": 2.46637225151062
}
```

## final-build-info

```json
{
  "command": [
    "/private/tmp/host-gate-recovery-20261104.xUzvU8/downloads/golang.org/toolchain@v0.0.1-go1.27.2.darwin-arm64/bin/go",
    "version",
    "-m",
    "/private/tmp/wide-ep-real-control-20261107/real-epp-final"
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
  "elapsed_seconds": 0.07237982749938965
}
```

## final-build

```json
{
  "command": [
    "/private/tmp/host-gate-recovery-20261104.xUzvU8/downloads/golang.org/toolchain@v0.0.1-go1.27.2.darwin-arm64/bin/go",
    "build",
    "-p",
    "2",
    "-o",
    "/private/tmp/wide-ep-real-control-20261107/real-epp-final",
    "github.com/llm-d/llm-d-router/cmd/epp"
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
  "elapsed_seconds": 11.63615083694458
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
    "github.com/llm-d/llm-d-router/cmd/epp/runner",
    "-run",
    "^TestRealResearchControl"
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
  "elapsed_seconds": 11.648837089538574
}
```

## focused-normal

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
    "github.com/llm-d/llm-d-router/cmd/epp/runner",
    "-run",
    "^TestRealResearchControl"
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
  "elapsed_seconds": 10.920910835266113
}
```

## interim-regression-normal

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
    "^Test(RealResearchControl|RunWithFileDiscovery_Smoke|ServeWithDrain|HostedE0|HostedIntervention|HostedEligibility|WideEP|Static|Synthetic|PDInFlightAccounting|DPLockstep|DPReplica|PD_Disagg|Gateway_|Determinism_|RouterImport|MultipleTargetPorts|DisaggregatedDecision|UnsupportedPluginIsRefusedBeforeItsConstructorRuns|RefusalPrecedence|FactoriesRestored|CheckRunsFirstAndUnwrapped|RunCmd_KernelBackend_DisaggregatedDataParallel|Research|Registration|Request|RankPicker|Authority|Discovery|Pod|Pool)"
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
  "elapsed_seconds": 34.05242705345154
}
```

## interim-regression-race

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
    "^Test(RealResearchControl|RunWithFileDiscovery_Smoke|ServeWithDrain|HostedE0|HostedIntervention|HostedEligibility|WideEP|Static|Synthetic|PDInFlightAccounting|DPLockstep|DPReplica|PD_Disagg|Gateway_|Determinism_|RouterImport|MultipleTargetPorts|DisaggregatedDecision|UnsupportedPluginIsRefusedBeforeItsConstructorRuns|RefusalPrecedence|FactoriesRestored|CheckRunsFirstAndUnwrapped|RunCmd_KernelBackend_DisaggregatedDataParallel|Research|Registration|Request|RankPicker|Authority|Discovery|Pod|Pool)"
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
  "elapsed_seconds": 191.64399695396423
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
  "elapsed_seconds": 0.10526418685913086
}
```

## real-build-info

```json
{
  "command": [
    "/private/tmp/host-gate-recovery-20261104.xUzvU8/downloads/golang.org/toolchain@v0.0.1-go1.27.2.darwin-arm64/bin/go",
    "version",
    "-m",
    "/private/tmp/wide-ep-real-control-20261107/real-epp"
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
  "elapsed_seconds": 0.12677407264709473
}
```

## real-build

```json
{
  "command": [
    "/private/tmp/host-gate-recovery-20261104.xUzvU8/downloads/golang.org/toolchain@v0.0.1-go1.27.2.darwin-arm64/bin/go",
    "build",
    "-p",
    "2",
    "-o",
    "/private/tmp/wide-ep-real-control-20261107/real-epp",
    "github.com/llm-d/llm-d-router/cmd/epp"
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
  "elapsed_seconds": 5.333459854125977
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
    "^Test(RealResearchControl|RunWithFileDiscovery_Smoke|ServeWithDrain|HostedE0|HostedIntervention|HostedEligibility|WideEP|Static|Synthetic|PDInFlightAccounting|DPLockstep|DPReplica|PD_Disagg|Gateway_|Determinism_|RouterImport|MultipleTargetPorts|DisaggregatedDecision|UnsupportedPluginIsRefusedBeforeItsConstructorRuns|RefusalPrecedence|FactoriesRestored|CheckRunsFirstAndUnwrapped|RunCmd_KernelBackend_DisaggregatedDataParallel|Research|Registration|Request|RankPicker|Authority|Discovery|Pod|Pool)"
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
  "elapsed_seconds": 33.09529209136963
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
    "^Test(RealResearchControl|RunWithFileDiscovery_Smoke|ServeWithDrain|HostedE0|HostedIntervention|HostedEligibility|WideEP|Static|Synthetic|PDInFlightAccounting|DPLockstep|DPReplica|PD_Disagg|Gateway_|Determinism_|RouterImport|MultipleTargetPorts|DisaggregatedDecision|UnsupportedPluginIsRefusedBeforeItsConstructorRuns|RefusalPrecedence|FactoriesRestored|CheckRunsFirstAndUnwrapped|RunCmd_KernelBackend_DisaggregatedDataParallel|Research|Registration|Request|RankPicker|Authority|Discovery|Pod|Pool)"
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
  "elapsed_seconds": 191.30724382400513
}
```

