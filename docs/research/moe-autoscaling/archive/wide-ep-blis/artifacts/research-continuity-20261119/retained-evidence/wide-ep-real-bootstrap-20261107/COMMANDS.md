# Commands and environment receipts

## cli-file-discovery

```json
{
  "command": [
    "/private/tmp/wide-ep-real-bootstrap-20261107/real-epp",
    "--pool-name=wide-ep",
    "--pool-namespace=research",
    "--endpoint-target-ports=8000,8001",
    "--config-file=/private/tmp/real-bootstrap-cli-p2os8ock/file-mode.yaml",
    "--research-control-port=18080",
    "--research-control-token-file=/private/tmp/real-bootstrap-cli-p2os8ock/token",
    "--research-bootstrap-file=/Users/ayberk/.codex/visualizations/2026/10/29/01a1889a-6f18-73c1-b09b-01f7a2241cbf/wide-ep-real-bootstrap-20261107/BOOTSTRAP_EXAMPLE.json"
  ],
  "cwd": "/Users/ayberk/dev/inference-sim",
  "environment": {},
  "exit_code": 1,
  "elapsed_seconds": 0.03121018409729004
}
```

## cli-no-record

```json
{
  "command": [
    "/private/tmp/wide-ep-real-bootstrap-20261107/real-epp",
    "--pool-name=wide-ep",
    "--pool-namespace=research",
    "--endpoint-target-ports=8000,8001",
    "--config-file=/Users/ayberk/.codex/visualizations/2026/10/29/01a1889a-6f18-73c1-b09b-01f7a2241cbf/wide-ep-real-bootstrap-20261107/configured-prefill-first.yaml",
    "--research-control-port=18080",
    "--research-control-token-file=/private/tmp/real-bootstrap-cli-p2os8ock/token"
  ],
  "cwd": "/Users/ayberk/dev/inference-sim",
  "environment": {},
  "exit_code": 1,
  "elapsed_seconds": 2.8161849975585938
}
```

## cli-synthetic-record

```json
{
  "command": [
    "/private/tmp/wide-ep-real-bootstrap-20261107/real-epp",
    "--pool-name=wide-ep",
    "--pool-namespace=research",
    "--endpoint-target-ports=8000,8001",
    "--config-file=/Users/ayberk/.codex/visualizations/2026/10/29/01a1889a-6f18-73c1-b09b-01f7a2241cbf/wide-ep-real-bootstrap-20261107/configured-prefill-first.yaml",
    "--research-control-port=18080",
    "--research-control-token-file=/private/tmp/real-bootstrap-cli-p2os8ock/token",
    "--research-bootstrap-file=/private/tmp/real-bootstrap-cli-p2os8ock/invalid.json"
  ],
  "cwd": "/Users/ayberk/dev/inference-sim",
  "environment": {},
  "exit_code": 1,
  "elapsed_seconds": 0.03001093864440918
}
```

## first-compile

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
    "^TestRealBootstrapMalformedAndSyntheticRecords$"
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
  "elapsed_seconds": 3.0141100883483887
}
```

## focused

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
    "^TestRealBootstrap"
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
  "elapsed_seconds": 7.975091934204102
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
  "elapsed_seconds": 0.0891568660736084
}
```

## parser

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
    "^TestRealBootstrapMalformedAndSyntheticRecords$"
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
  "elapsed_seconds": 11.80896806716919
}
```

## real-build-info

```json
{
  "command": [
    "/private/tmp/host-gate-recovery-20261104.xUzvU8/downloads/golang.org/toolchain@v0.0.1-go1.27.2.darwin-arm64/bin/go",
    "version",
    "-m",
    "/private/tmp/wide-ep-real-bootstrap-20261107/real-epp"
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
  "elapsed_seconds": 0.04221677780151367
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
    "/private/tmp/wide-ep-real-bootstrap-20261107/real-epp",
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
  "elapsed_seconds": 5.010836124420166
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
    "^Test(RealBootstrap|RealResearchControl|RunWithFileDiscovery_Smoke|ServeWithDrain|HostedE0|HostedIntervention|HostedEligibility|WideEP|Static|Synthetic|PDInFlightAccounting|DPLockstep|DPReplica|PD_Disagg|Gateway_|Determinism_|RouterImport|MultipleTargetPorts|DisaggregatedDecision|UnsupportedPluginIsRefusedBeforeItsConstructorRuns|RefusalPrecedence|FactoriesRestored|CheckRunsFirstAndUnwrapped|RunCmd_KernelBackend_DisaggregatedDataParallel|Research|Registration|Request|RankPicker|Authority|Discovery|Pod|Pool)"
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
  "elapsed_seconds": 36.30735421180725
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
    "^Test(RealBootstrap|RealResearchControl|RunWithFileDiscovery_Smoke|ServeWithDrain|HostedE0|HostedIntervention|HostedEligibility|WideEP|Static|Synthetic|PDInFlightAccounting|DPLockstep|DPReplica|PD_Disagg|Gateway_|Determinism_|RouterImport|MultipleTargetPorts|DisaggregatedDecision|UnsupportedPluginIsRefusedBeforeItsConstructorRuns|RefusalPrecedence|FactoriesRestored|CheckRunsFirstAndUnwrapped|RunCmd_KernelBackend_DisaggregatedDataParallel|Research|Registration|Request|RankPicker|Authority|Discovery|Pod|Pool)"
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
  "elapsed_seconds": 193.08627700805664
}
```

