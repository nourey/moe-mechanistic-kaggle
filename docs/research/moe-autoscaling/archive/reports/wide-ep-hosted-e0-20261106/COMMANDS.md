# Exact command receipts

## binary-build-info-final

Exit: 0

```json
{
  "command": [
    "/private/tmp/host-gate-recovery-20261104.xUzvU8/downloads/golang.org/toolchain@v0.0.1-go1.27.2.darwin-arm64/bin/go",
    "version",
    "-m",
    "/private/tmp/wide-ep-hosted-e0-20261106/blis-e0-final"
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
  }
}
```

## binary-build-info

Exit: 0

```json
{
  "command": [
    "/private/tmp/host-gate-recovery-20261104.xUzvU8/downloads/golang.org/toolchain@v0.0.1-go1.27.2.darwin-arm64/bin/go",
    "version",
    "-m",
    "/private/tmp/wide-ep-hosted-e0-20261106/blis-e0"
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
  }
}
```

## bootstrap-disabled-negative

Exit: 1

```json
{
  "command": [
    "/private/tmp/host-gate-recovery-20261104.xUzvU8/downloads/golang.org/toolchain@v0.0.1-go1.27.2.darwin-arm64/bin/go",
    "test",
    "-p",
    "2",
    "-count=1",
    "-timeout=90s",
    "-overlay=/Users/ayberk/.codex/visualizations/2026/10/29/01a1889a-6f18-73c1-b09b-01f7a2241cbf/wide-ep-hosted-e0-20261106/bootstrap-disabled.overlay.json",
    "-v",
    "./sim/llmd",
    "-run",
    "^TestHostedE0GatewayRoutingProgressAndReplay/prefill-first/0$"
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
  }
}
```

## broad-normal

Exit: 1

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
    "./sim/llmd",
    "./sim/cluster",
    "github.com/llm-d/llm-d-router/pkg/embed",
    "github.com/llm-d/llm-d-router/cmd/epp/runner",
    "github.com/llm-d/llm-d-router/pkg/epp/config/loader",
    "github.com/llm-d/llm-d-router/pkg/epp/framework/plugins/requestcontrol/screener/groupeligibility",
    "github.com/llm-d/llm-d-router/pkg/epp/requestcontrol",
    "github.com/llm-d/llm-d-router/pkg/epp/datastore",
    "github.com/llm-d/llm-d-router/pkg/epp/controller",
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
  }
}
```

## d1-loss-corrected

Exit: 1

```json
{
  "command": [
    "/private/tmp/host-gate-recovery-20261104.xUzvU8/downloads/golang.org/toolchain@v0.0.1-go1.27.2.darwin-arm64/bin/go",
    "test",
    "-p",
    "2",
    "-count=1",
    "-timeout=90s",
    "-v",
    "./sim/llmd",
    "-run",
    "^TestHostedE0D1Loss"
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
  }
}
```

## d1-loss-final

Exit: 0

```json
{
  "command": [
    "/private/tmp/host-gate-recovery-20261104.xUzvU8/downloads/golang.org/toolchain@v0.0.1-go1.27.2.darwin-arm64/bin/go",
    "test",
    "-p",
    "2",
    "-count=1",
    "-timeout=90s",
    "-v",
    "./sim/llmd",
    "-run",
    "^TestHostedE0D1Loss"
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
  }
}
```

## d1-loss

Exit: 1

```json
{
  "command": [
    "/private/tmp/host-gate-recovery-20261104.xUzvU8/downloads/golang.org/toolchain@v0.0.1-go1.27.2.darwin-arm64/bin/go",
    "test",
    "-p",
    "2",
    "-count=1",
    "-timeout=90s",
    "-v",
    "./sim/llmd",
    "-run",
    "^TestHostedE0D1Loss"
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
  }
}
```

## final-broad-core

Exit: 1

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
  }
}
```

## final-normal

Exit: 0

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
    "-run",
    "^Test(HostedE0|WideEP|Static|Synthetic|PDInFlightAccounting|DPLockstep|DPReplica|PD_Disagg|Gateway_|Determinism_|RouterImport|MultipleTargetPorts|DisaggregatedDecision|UnsupportedPluginIsRefusedBeforeItsConstructorRuns|RefusalPrecedence|FactoriesRestored|CheckRunsFirstAndUnwrapped|RunCmd_KernelBackend_DisaggregatedDataParallel|Research|Registration|RequestPath|Authority|Discovery|Pod|Pool)"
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
  }
}
```

## final-race

Exit: 0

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
    "-run",
    "^Test(HostedE0|WideEP|Static|Synthetic|PDInFlightAccounting|DPLockstep|DPReplica|PD_Disagg|Gateway_|Determinism_|RouterImport|MultipleTargetPorts|DisaggregatedDecision|UnsupportedPluginIsRefusedBeforeItsConstructorRuns|RefusalPrecedence|FactoriesRestored|CheckRunsFirstAndUnwrapped|RunCmd_KernelBackend_DisaggregatedDataParallel|Research|Registration|RequestPath|Authority|Discovery|Pod|Pool)"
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
  }
}
```

## final-router-tests

Exit: 0

```json
{
  "command": [
    "/private/tmp/host-gate-recovery-20261104.xUzvU8/downloads/golang.org/toolchain@v0.0.1-go1.27.2.darwin-arm64/bin/go",
    "test",
    "-p",
    "2",
    "-count=1",
    "-timeout=90s",
    "-v",
    "github.com/llm-d/llm-d-router/pkg/embed",
    "-run",
    "^TestHostedE0"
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
  }
}
```

## initial-compile

Exit: 0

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
  }
}
```

## initial-host-tests

Exit: 1

```json
{
  "command": [
    "/private/tmp/host-gate-recovery-20261104.xUzvU8/downloads/golang.org/toolchain@v0.0.1-go1.27.2.darwin-arm64/bin/go",
    "test",
    "-p",
    "2",
    "-count=1",
    "-timeout=90s",
    "-v",
    "./sim/llmd",
    "-run",
    "^TestHostedE0"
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
  }
}
```

## initial-qwen-e0

Exit: 0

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
    "./cmd",
    "-run",
    "^TestWideEPStaticQwenHostedE0"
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
  }
}
```

## initial-router-tests

Exit: 1

```json
{
  "command": [
    "/private/tmp/host-gate-recovery-20261104.xUzvU8/downloads/golang.org/toolchain@v0.0.1-go1.27.2.darwin-arm64/bin/go",
    "test",
    "-p",
    "2",
    "-count=1",
    "-timeout=90s",
    "-v",
    "github.com/llm-d/llm-d-router/pkg/embed",
    "-run",
    "^TestHostedE0"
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
  }
}
```

## linked-build-final

Exit: 0

```json
{
  "command": [
    "/private/tmp/host-gate-recovery-20261104.xUzvU8/downloads/golang.org/toolchain@v0.0.1-go1.27.2.darwin-arm64/bin/go",
    "build",
    "-p",
    "2",
    "-o",
    "/private/tmp/wide-ep-hosted-e0-20261106/blis-e0-final",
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
  }
}
```

## linked-build

Exit: 0

```json
{
  "command": [
    "/private/tmp/host-gate-recovery-20261104.xUzvU8/downloads/golang.org/toolchain@v0.0.1-go1.27.2.darwin-arm64/bin/go",
    "build",
    "-p",
    "2",
    "-o",
    "/private/tmp/wide-ep-hosted-e0-20261106/blis-e0",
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
  }
}
```

## linked-packages

Exit: 0

```json
{
  "command": [
    "/private/tmp/host-gate-recovery-20261104.xUzvU8/downloads/golang.org/toolchain@v0.0.1-go1.27.2.darwin-arm64/bin/go",
    "list",
    "-json",
    "github.com/llm-d/llm-d-router/pkg/embed",
    "github.com/inference-sim/blis-schemas/embed",
    "github.com/inference-sim/blis-vllm/compat/contract"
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
  }
}
```

## module-graph

Exit: 0

```json
{
  "command": [
    "/private/tmp/host-gate-recovery-20261104.xUzvU8/downloads/golang.org/toolchain@v0.0.1-go1.27.2.darwin-arm64/bin/go",
    "mod",
    "graph"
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
  }
}
```

## module-list

Exit: 0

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
  }
}
```

## normal-selection

Exit: 0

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
    "-run",
    "^Test(HostedE0|WideEP|Static|Synthetic|PDInFlightAccounting|DPLockstep|DPReplica|PD_Disagg|Gateway_|Determinism_|RouterImport|MultipleTargetPorts|DisaggregatedDecision|UnsupportedPluginIsRefusedBeforeItsConstructorRuns|RefusalPrecedence|FactoriesRestored|CheckRunsFirstAndUnwrapped|RunCmd_KernelBackend_DisaggregatedDataParallel|Research|Registration|RequestPath|Authority|Discovery|Pod|Pool)"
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
  }
}
```

## race-selection

Exit: 0

```json
{
  "command": [
    "/private/tmp/host-gate-recovery-20261104.xUzvU8/downloads/golang.org/toolchain@v0.0.1-go1.27.2.darwin-arm64/bin/go",
    "test",
    "-race",
    "-p",
    "2",
    "-count=1",
    "-timeout=300s",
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
    "-run",
    "^Test(HostedE0|WideEP|Static|Synthetic|PDInFlightAccounting|DPLockstep|DPReplica|PD_Disagg|Gateway_|Determinism_|RouterImport|MultipleTargetPorts|DisaggregatedDecision|UnsupportedPluginIsRefusedBeforeItsConstructorRuns|RefusalPrecedence|FactoriesRestored|CheckRunsFirstAndUnwrapped|RunCmd_KernelBackend_DisaggregatedDataParallel|Research|Registration|RequestPath|Authority|Discovery|Pod|Pool)"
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
  }
}
```

## refined-router-normal

Exit: 0

```json
{
  "command": [
    "/private/tmp/host-gate-recovery-20261104.xUzvU8/downloads/golang.org/toolchain@v0.0.1-go1.27.2.darwin-arm64/bin/go",
    "test",
    "-p",
    "2",
    "-count=1",
    "-timeout=90s",
    "-v",
    "github.com/llm-d/llm-d-router/pkg/embed",
    "-run",
    "^TestHostedE0"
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
  }
}
```

## refined-router-race

Exit: 0

```json
{
  "command": [
    "/private/tmp/host-gate-recovery-20261104.xUzvU8/downloads/golang.org/toolchain@v0.0.1-go1.27.2.darwin-arm64/bin/go",
    "test",
    "-race",
    "-p",
    "2",
    "-count=1",
    "-timeout=90s",
    "-v",
    "github.com/llm-d/llm-d-router/pkg/embed",
    "-run",
    "^TestHostedE0"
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
  }
}
```

## runner-drain-localhost-recheck

Exit: 0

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
    "^TestRunnerDrainKeepsEndpointMetrics$"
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
  }
}
```

## second-host-tests

Exit: 1

```json
{
  "command": [
    "/private/tmp/host-gate-recovery-20261104.xUzvU8/downloads/golang.org/toolchain@v0.0.1-go1.27.2.darwin-arm64/bin/go",
    "test",
    "-p",
    "2",
    "-count=1",
    "-timeout=90s",
    "-v",
    "./sim/llmd",
    "-run",
    "^TestHostedE0"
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
  }
}
```

## second-router-tests

Exit: 0

```json
{
  "command": [
    "/private/tmp/host-gate-recovery-20261104.xUzvU8/downloads/golang.org/toolchain@v0.0.1-go1.27.2.darwin-arm64/bin/go",
    "test",
    "-p",
    "2",
    "-count=1",
    "-timeout=90s",
    "-v",
    "github.com/llm-d/llm-d-router/pkg/embed",
    "-run",
    "^TestHostedE0"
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
  }
}
```

## third-host-tests

Exit: 0

```json
{
  "command": [
    "/private/tmp/host-gate-recovery-20261104.xUzvU8/downloads/golang.org/toolchain@v0.0.1-go1.27.2.darwin-arm64/bin/go",
    "test",
    "-p",
    "2",
    "-count=1",
    "-timeout=90s",
    "-v",
    "./sim/llmd",
    "-run",
    "^TestHostedE0"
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
  }
}
```

## verified-normal

Exit: 0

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
    "-run",
    "^Test(HostedE0|WideEP|Static|Synthetic|PDInFlightAccounting|DPLockstep|DPReplica|PD_Disagg|Gateway_|Determinism_|RouterImport|MultipleTargetPorts|DisaggregatedDecision|UnsupportedPluginIsRefusedBeforeItsConstructorRuns|RefusalPrecedence|FactoriesRestored|CheckRunsFirstAndUnwrapped|RunCmd_KernelBackend_DisaggregatedDataParallel|Research|Registration|RequestPath|Authority|Discovery|Pod|Pool)"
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
  }
}
```

## verified-race

Exit: 0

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
    "-run",
    "^Test(HostedE0|WideEP|Static|Synthetic|PDInFlightAccounting|DPLockstep|DPReplica|PD_Disagg|Gateway_|Determinism_|RouterImport|MultipleTargetPorts|DisaggregatedDecision|UnsupportedPluginIsRefusedBeforeItsConstructorRuns|RefusalPrecedence|FactoriesRestored|CheckRunsFirstAndUnwrapped|RunCmd_KernelBackend_DisaggregatedDataParallel|Research|Registration|RequestPath|Authority|Discovery|Pod|Pool)"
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
  }
}
```
