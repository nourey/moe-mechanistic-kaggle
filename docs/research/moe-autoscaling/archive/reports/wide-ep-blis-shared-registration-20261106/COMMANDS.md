# Executed CPU commands

Pinned Go1.27.2, offline module resolution, readonly module mode, external build/module caches. `CGO_ENABLED=1` for race runs. No GPU, cluster or external serving execution. Loopback-only httptest regressions needed sandbox escalation.

## before-api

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
    "./pkg/epp/framework/plugins/requestcontrol/screener/groupeligibility",
    "-run",
    "^TestRegistration"
  ],
  "cwd": "/Users/ayberk/dev/llm-d-router",
  "environment": {
    "GOTOOLCHAIN": "local",
    "GOWORK": "off",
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
  "elapsed_seconds": 1.7276620864868164,
  "data_race_notices": 0,
  "scope_derivation_notices": 0
}
```

Full output: `before-api.stdout`, `before-api.stderr`.

## composed-safe-subset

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
    "./cmd/epp/runner",
    "./pkg/epp/config/loader",
    "./pkg/epp/framework/plugins/requestcontrol/screener/groupeligibility",
    "-run",
    "^Test(Research|Registration)"
  ],
  "cwd": "/Users/ayberk/dev/llm-d-router",
  "environment": {
    "GOTOOLCHAIN": "local",
    "GOWORK": "off",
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
  "elapsed_seconds": 10.494767904281616,
  "data_race_notices": 0,
  "scope_derivation_notices": 0
}
```

Full output: `composed-safe-subset.stdout`, `composed-safe-subset.stderr`.

## configured-first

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
    "./cmd/epp/runner",
    "./pkg/epp/config/loader",
    "-run",
    "^TestResearch"
  ],
  "cwd": "/Users/ayberk/dev/llm-d-router",
  "environment": {
    "GOTOOLCHAIN": "local",
    "GOWORK": "off",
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
  "elapsed_seconds": 19.896419048309326,
  "data_race_notices": 0,
  "scope_derivation_notices": 0
}
```

Full output: `configured-first.stdout`, `configured-first.stderr`.

## configured-second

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
    "./cmd/epp/runner",
    "-run",
    "^TestResearch"
  ],
  "cwd": "/Users/ayberk/dev/llm-d-router",
  "environment": {
    "GOTOOLCHAIN": "local",
    "GOWORK": "off",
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
  "elapsed_seconds": 8.29592227935791,
  "data_race_notices": 0,
  "scope_derivation_notices": 0
}
```

Full output: `configured-second.stdout`, `configured-second.stderr`.

## embed-refusals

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
    "./pkg/embed",
    "-run",
    "^Test(UnsupportedPluginIsRefusedBeforeItsConstructorRuns|RefusalPrecedence|FactoriesRestored|CheckRunsFirstAndUnwrapped)$"
  ],
  "cwd": "/Users/ayberk/dev/llm-d-router",
  "environment": {
    "GOTOOLCHAIN": "local",
    "GOWORK": "off",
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
  "elapsed_seconds": 0.16567277908325195,
  "data_race_notices": 0,
  "scope_derivation_notices": 0
}
```

Full output: `embed-refusals.stdout`, `embed-refusals.stderr`.

## exact-epoch-interleaving-corrected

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
    "./cmd/epp/runner",
    "-run",
    "^TestResearchConfiguredCommitAfterCapture$"
  ],
  "cwd": "/Users/ayberk/dev/llm-d-router",
  "environment": {
    "GOTOOLCHAIN": "local",
    "GOWORK": "off",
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
  "elapsed_seconds": 7.219578981399536,
  "data_race_notices": 0,
  "scope_derivation_notices": 0
}
```

Full output: `exact-epoch-interleaving-corrected.stdout`, `exact-epoch-interleaving-corrected.stderr`.

## exact-epoch-interleaving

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
    "./cmd/epp/runner",
    "-run",
    "^TestResearchConfiguredCommitAfterCapture$"
  ],
  "cwd": "/Users/ayberk/dev/llm-d-router",
  "environment": {
    "GOTOOLCHAIN": "local",
    "GOWORK": "off",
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
  "elapsed_seconds": 7.877612113952637,
  "data_race_notices": 0,
  "scope_derivation_notices": 0
}
```

Full output: `exact-epoch-interleaving.stdout`, `exact-epoch-interleaving.stderr`.

## final-normal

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
    "./cmd/epp/runner",
    "./pkg/epp/config/loader",
    "./pkg/epp/datastore",
    "./pkg/epp/controller",
    "./pkg/epp/framework/interface/datalayer",
    "./pkg/epp/requestcontrol",
    "./pkg/epp/framework/plugins/requestcontrol/screener/groupeligibility",
    "./pkg/epp/scheduling",
    "./pkg/epp/framework/plugins/scheduling/profilehandler/disagg"
  ],
  "cwd": "/Users/ayberk/dev/llm-d-router",
  "environment": {
    "GOTOOLCHAIN": "local",
    "GOWORK": "off",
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
  "elapsed_seconds": 23.75167417526245,
  "data_race_notices": 0,
  "scope_derivation_notices": 18
}
```

Full output: `final-normal.stdout`, `final-normal.stderr`.

## final-race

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
    "./cmd/epp/runner",
    "./pkg/epp/config/loader",
    "./pkg/epp/datastore",
    "./pkg/epp/controller",
    "./pkg/epp/framework/interface/datalayer",
    "./pkg/epp/requestcontrol",
    "./pkg/epp/framework/plugins/requestcontrol/screener/groupeligibility",
    "./pkg/epp/scheduling",
    "./pkg/epp/framework/plugins/scheduling/profilehandler/disagg"
  ],
  "cwd": "/Users/ayberk/dev/llm-d-router",
  "environment": {
    "GOTOOLCHAIN": "local",
    "GOWORK": "off",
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
  "elapsed_seconds": 56.21801018714905,
  "data_race_notices": 0,
  "scope_derivation_notices": 18
}
```

Full output: `final-race.stdout`, `final-race.stderr`.

## mutation-loader-bypass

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
    "-overlay=/Users/ayberk/.codex/visualizations/2026/10/29/01a1889a-6f18-73c1-b09b-01f7a2241cbf/wide-ep-blis-shared-registration-20261106/mutation/overlay.json",
    "./cmd/epp/runner",
    "-run",
    "^TestResearchConfiguredBothStageOrders$"
  ],
  "cwd": "/Users/ayberk/dev/llm-d-router",
  "environment": {
    "GOTOOLCHAIN": "local",
    "GOWORK": "off",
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
  "elapsed_seconds": 10.734543085098267,
  "data_race_notices": 0,
  "scope_derivation_notices": 0
}
```

Full output: `mutation-loader-bypass.stdout`, `mutation-loader-bypass.stderr`.

## normal-loopback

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
    "./cmd/epp/runner",
    "./pkg/epp/config/loader",
    "./pkg/epp/datastore",
    "./pkg/epp/controller",
    "./pkg/epp/framework/interface/datalayer",
    "./pkg/epp/requestcontrol",
    "./pkg/epp/framework/plugins/requestcontrol/screener/groupeligibility",
    "./pkg/epp/scheduling",
    "./pkg/epp/framework/plugins/scheduling/profilehandler/disagg"
  ],
  "cwd": "/Users/ayberk/dev/llm-d-router",
  "environment": {
    "GOTOOLCHAIN": "local",
    "GOWORK": "off",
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
  "elapsed_seconds": 23.797128915786743,
  "data_race_notices": 0,
  "scope_derivation_notices": 18
}
```

Full output: `normal-loopback.stdout`, `normal-loopback.stderr`.

## normal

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
    "./cmd/epp/runner",
    "./pkg/epp/config/loader",
    "./pkg/epp/datastore",
    "./pkg/epp/controller",
    "./pkg/epp/framework/interface/datalayer",
    "./pkg/epp/requestcontrol",
    "./pkg/epp/framework/plugins/requestcontrol/screener/groupeligibility",
    "./pkg/epp/scheduling",
    "./pkg/epp/framework/plugins/scheduling/profilehandler/disagg"
  ],
  "cwd": "/Users/ayberk/dev/llm-d-router",
  "environment": {
    "GOTOOLCHAIN": "local",
    "GOWORK": "off",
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
  "elapsed_seconds": 16.18284797668457,
  "data_race_notices": 0,
  "scope_derivation_notices": 18
}
```

Full output: `normal.stdout`, `normal.stderr`.

## registration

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
    "./pkg/epp/framework/plugins/requestcontrol/screener/groupeligibility",
    "-run",
    "^TestRegistration"
  ],
  "cwd": "/Users/ayberk/dev/llm-d-router",
  "environment": {
    "GOTOOLCHAIN": "local",
    "GOWORK": "off",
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
  "elapsed_seconds": 8.885049104690552,
  "data_race_notices": 0,
  "scope_derivation_notices": 0
}
```

Full output: `registration.stdout`, `registration.stderr`.

## strengthened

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
    "./cmd/epp/runner",
    "./pkg/epp/config/loader",
    "./pkg/epp/framework/plugins/requestcontrol/screener/groupeligibility",
    "-run",
    "^Test(Research|Registration)"
  ],
  "cwd": "/Users/ayberk/dev/llm-d-router",
  "environment": {
    "GOTOOLCHAIN": "local",
    "GOWORK": "off",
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
  "elapsed_seconds": 8.933927059173584,
  "data_race_notices": 0,
  "scope_derivation_notices": 0
}
```

Full output: `strengthened.stdout`, `strengthened.stderr`.

## verified-mutation-loader-bypass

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
    "-overlay=/Users/ayberk/.codex/visualizations/2026/10/29/01a1889a-6f18-73c1-b09b-01f7a2241cbf/wide-ep-blis-shared-registration-20261106/mutation/overlay.json",
    "./cmd/epp/runner",
    "-run",
    "^TestResearchConfiguredBothStageOrders$"
  ],
  "cwd": "/Users/ayberk/dev/llm-d-router",
  "environment": {
    "GOTOOLCHAIN": "local",
    "GOWORK": "off",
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
  "elapsed_seconds": 11.16086721420288,
  "data_race_notices": 0,
  "scope_derivation_notices": 0
}
```

Full output: `verified-mutation-loader-bypass.stdout`, `verified-mutation-loader-bypass.stderr`.

## verified-normal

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
    "./cmd/epp/runner",
    "./pkg/epp/config/loader",
    "./pkg/epp/datastore",
    "./pkg/epp/controller",
    "./pkg/epp/framework/interface/datalayer",
    "./pkg/epp/requestcontrol",
    "./pkg/epp/framework/plugins/requestcontrol/screener/groupeligibility",
    "./pkg/epp/scheduling",
    "./pkg/epp/framework/plugins/scheduling/profilehandler/disagg"
  ],
  "cwd": "/Users/ayberk/dev/llm-d-router",
  "environment": {
    "GOTOOLCHAIN": "local",
    "GOWORK": "off",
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
  "elapsed_seconds": 22.773637056350708,
  "data_race_notices": 0,
  "scope_derivation_notices": 18
}
```

Full output: `verified-normal.stdout`, `verified-normal.stderr`.

## verified-race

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
    "./cmd/epp/runner",
    "./pkg/epp/config/loader",
    "./pkg/epp/datastore",
    "./pkg/epp/controller",
    "./pkg/epp/framework/interface/datalayer",
    "./pkg/epp/requestcontrol",
    "./pkg/epp/framework/plugins/requestcontrol/screener/groupeligibility",
    "./pkg/epp/scheduling",
    "./pkg/epp/framework/plugins/scheduling/profilehandler/disagg"
  ],
  "cwd": "/Users/ayberk/dev/llm-d-router",
  "environment": {
    "GOTOOLCHAIN": "local",
    "GOWORK": "off",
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
  "elapsed_seconds": 39.16406583786011,
  "data_race_notices": 0,
  "scope_derivation_notices": 18
}
```

Full output: `verified-race.stdout`, `verified-race.stderr`.
