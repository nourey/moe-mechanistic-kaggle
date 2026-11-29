# Exact executed Go commands and environment

All commands used the offline pinned Go toolchain, readonly module mode and external cache. Full stdout/stderr are retained separately. Initial failures are retained.

### final-mutation

```json
{
  "command": [
    "/private/tmp/host-gate-recovery-20261104.xUzvU8/downloads/golang.org/toolchain@v0.0.1-go1.27.2.darwin-arm64/bin/go",
    "test",
    "-overlay",
    "/private/tmp/wide-ep-eligibility-kernel-20261106/mutation-overlay.json",
    "-p",
    "2",
    "-count=1",
    "-timeout=30s",
    "-v",
    "./pkg/epp/framework/plugins/requestcontrol/screener/groupeligibility",
    "-run",
    "^TestAuthorityDiscoveryWriterCannotCrossCommitFence$"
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
  "elapsed_seconds": 3.337791919708252,
  "elapsed_monotonic_seconds": 3.3378404160030186
}
```

### final-race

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
    "./pkg/epp/framework/plugins/requestcontrol/screener/groupeligibility"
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
  "elapsed_seconds": 21.776098012924194,
  "elapsed_monotonic_seconds": 21.776379291899502
}
```

### final-regressions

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
    "./pkg/epp/framework/plugins/requestcontrol/screener/groupeligibility"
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
  "elapsed_seconds": 12.334482908248901,
  "elapsed_monotonic_seconds": 12.33464283309877
}
```

### focused-fixed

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
    "./pkg/epp/framework/plugins/requestcontrol/screener/groupeligibility",
    "-run",
    "TestAuthority|TestWithDiscoverySnapshot"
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
  "elapsed_seconds": 3.9721908569335938,
  "elapsed_monotonic_seconds": 3.97224466688931
}
```

### focused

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
    "./pkg/epp/framework/plugins/requestcontrol/screener/groupeligibility",
    "-run",
    "TestAuthority|TestWithDiscoverySnapshot"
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
  "elapsed_seconds": 8.703243017196655,
  "elapsed_monotonic_seconds": 8.703355917008594
}
```

### mutation

```json
{
  "command": [
    "/private/tmp/host-gate-recovery-20261104.xUzvU8/downloads/golang.org/toolchain@v0.0.1-go1.27.2.darwin-arm64/bin/go",
    "test",
    "-overlay",
    "/private/tmp/wide-ep-eligibility-kernel-20261106/mutation-overlay.json",
    "-p",
    "2",
    "-count=1",
    "-timeout=30s",
    "-v",
    "./pkg/epp/framework/plugins/requestcontrol/screener/groupeligibility",
    "-run",
    "^TestAuthorityDiscoveryWriterCannotCrossCommitFence$"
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
  "elapsed_seconds": 3.1543381214141846,
  "elapsed_monotonic_seconds": 3.1543780830688775
}
```

### race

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
    "./pkg/epp/framework/plugins/requestcontrol/screener/groupeligibility"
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
  "elapsed_seconds": 129.8850269317627,
  "elapsed_monotonic_seconds": 129.88670933316462
}
```

### regressions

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
    "./pkg/epp/framework/plugins/requestcontrol/screener/groupeligibility"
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
  "elapsed_seconds": 16.967895030975342,
  "elapsed_monotonic_seconds": 16.96811379189603
}
```

### seam-before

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
    "-run",
    "^TestWithDiscoverySnapshot"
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
  "elapsed_seconds": 67.63490724563599,
  "elapsed_monotonic_seconds": 67.63578412495553
}
```

### toolchain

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
  "elapsed_seconds": 0.023275136947631836,
  "elapsed_monotonic_seconds": 0.023275665938854218
}
```
