# Exact CPU commands and environments

All runs use offline pinned Go1.27.2, readonly module mode and external caches. Normal and race counts overlap. Full outputs are paired .stdout/.stderr files; all failed attempts retained.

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
    "^TestRequestRejectsFiltersAfterGuard$"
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
  "elapsed_seconds": 1.7662529945373535,
  "elapsed_monotonic_seconds": 1.7663349590729922
}
```

## constructor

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
    "^TestRequestRejectsFiltersAfterGuard$"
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
  "elapsed_seconds": 8.133865356445312,
  "elapsed_monotonic_seconds": 8.134259834187105
}
```

## final-mutation-order

```json
{
  "command": [
    "/private/tmp/host-gate-recovery-20261104.xUzvU8/downloads/golang.org/toolchain@v0.0.1-go1.27.2.darwin-arm64/bin/go",
    "test",
    "-overlay",
    "/private/tmp/wide-ep-restricted-role-20261106/final-mutation-order-overlay.json",
    "-p",
    "2",
    "-count=1",
    "-timeout=30s",
    "-v",
    "./pkg/epp/framework/plugins/requestcontrol/screener/groupeligibility",
    "-run",
    "^TestRequestRejectsFiltersAfterGuard$"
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
  "elapsed_seconds": 9.999528884887695,
  "elapsed_monotonic_seconds": 10.000044957967475
}
```

## final-mutation-selection-fence

```json
{
  "command": [
    "/private/tmp/host-gate-recovery-20261104.xUzvU8/downloads/golang.org/toolchain@v0.0.1-go1.27.2.darwin-arm64/bin/go",
    "test",
    "-overlay",
    "/private/tmp/wide-ep-restricted-role-20261106/final-mutation-selection-fence-overlay.json",
    "-p",
    "2",
    "-count=1",
    "-timeout=30s",
    "-v",
    "./pkg/epp/framework/plugins/requestcontrol/screener/groupeligibility",
    "-run",
    "^TestRequestDiscoveryFenceCoversPicker$"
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
  "elapsed_seconds": 8.185367107391357,
  "elapsed_monotonic_seconds": 8.185790874995291
}
```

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
    "-timeout=90s",
    "-v",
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
  "elapsed_seconds": 28.25650191307068,
  "elapsed_monotonic_seconds": 28.257953041931614
}
```

## final-regressions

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
  "elapsed_seconds": 10.864943981170654,
  "elapsed_monotonic_seconds": 10.86550183291547
}
```

## focused-final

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
    "./pkg/epp/requestcontrol",
    "-run",
    "^TestRequest|^TestEligibilityDirector"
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
  "elapsed_seconds": 4.57650089263916,
  "elapsed_monotonic_seconds": 4.576726333936676
}
```

## integrated-fixed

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
    "./pkg/epp/requestcontrol",
    "-run",
    "^TestRequest|^TestEligibilityDirector"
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
  "elapsed_seconds": 7.630976915359497,
  "elapsed_monotonic_seconds": 7.631347500020638
}
```

## integrated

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
    "./pkg/epp/requestcontrol",
    "-run",
    "^TestRequest|^TestEligibilityDirector"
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
  "elapsed_seconds": 6.961764812469482,
  "elapsed_monotonic_seconds": 6.962104457896203
}
```

## mutation-order

```json
{
  "command": [
    "/private/tmp/host-gate-recovery-20261104.xUzvU8/downloads/golang.org/toolchain@v0.0.1-go1.27.2.darwin-arm64/bin/go",
    "test",
    "-overlay",
    "/private/tmp/wide-ep-restricted-role-20261106/mutation-order.json",
    "-p",
    "2",
    "-count=1",
    "-timeout=30s",
    "-v",
    "./pkg/epp/framework/plugins/requestcontrol/screener/groupeligibility",
    "-run",
    "^TestRequestRejectsFiltersAfterGuard$"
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
  "elapsed_seconds": 4.073170900344849,
  "elapsed_monotonic_seconds": 4.073422415880486
}
```

## mutation-selection-fence

```json
{
  "command": [
    "/private/tmp/host-gate-recovery-20261104.xUzvU8/downloads/golang.org/toolchain@v0.0.1-go1.27.2.darwin-arm64/bin/go",
    "test",
    "-overlay",
    "/private/tmp/wide-ep-restricted-role-20261106/mutation-selection-fence.json",
    "-p",
    "2",
    "-count=1",
    "-timeout=30s",
    "-v",
    "./pkg/epp/framework/plugins/requestcontrol/screener/groupeligibility",
    "-run",
    "^TestRequestDiscoveryFenceCoversPicker$"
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
  "elapsed_seconds": 7.90231990814209,
  "elapsed_monotonic_seconds": 7.902733999770135
}
```

## race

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
  "elapsed_seconds": 27.87381911277771,
  "elapsed_monotonic_seconds": 27.8754052920267
}
```

## regressions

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
  "elapsed_seconds": 12.531486988067627,
  "elapsed_monotonic_seconds": 12.532532749930397
}
```

## request-unit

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
    "^TestRequest"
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
  "elapsed_seconds": 7.937349796295166,
  "elapsed_monotonic_seconds": 7.937734125182033
}
```

## toolchain

```json
{
  "command": [
    "/private/tmp/host-gate-recovery-20261104.xUzvU8/downloads/golang.org/toolchain@v0.0.1-go1.27.2.darwin-arm64/bin/go",
    "version"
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
  "elapsed_seconds": 0.022922039031982422,
  "elapsed_monotonic_seconds": 0.022923291195183992
}
```
