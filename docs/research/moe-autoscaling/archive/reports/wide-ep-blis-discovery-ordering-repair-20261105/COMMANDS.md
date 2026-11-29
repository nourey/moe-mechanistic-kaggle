# Reproduction and results

Run from /Users/ayberk/dev/llm-d-router at base3ee50d490cd99a5c7c1046b2171f4602e4c133b2 with the retained uncommitted source described by incremental.patch/cumulative.patch.

Toolchain: Go1.27.2 darwin/arm64. All final tests ran offline and with module locks read-only. run_go.py records exact argv, cwd, environment, exit code and raw stdout/stderr for every attempt. TASK_CGO_ENABLED selects CGO for the race runs; it is a process-local variable, not an environment configuration edit.

```sh
export GOTOOLCHAIN=local GOWORK=off GOENV=off GOPROXY=off GOSUMDB=off GOFLAGS=-mod=readonly GOMAXPROCS=4
export GOMODCACHE=/private/tmp/wide-ep-discovery-witness-20261105/modcache
export GOCACHE=/private/tmp/wide-ep-discovery-ordering-repair-20261105/buildcache
GO_BIN=/private/tmp/host-gate-recovery-20261104.xUzvU8/downloads/golang.org/toolchain@v0.0.1-go1.27.2.darwin-arm64/bin/go

# Final ordinary runs:94 +54 +1 distinct functions pass.
CGO_ENABLED=0 "$GO_BIN" test -p 2 -count=1 -timeout=90s -v ./pkg/epp/framework/interface/datalayer ./pkg/epp/datastore ./pkg/epp/controller
CGO_ENABLED=0 "$GO_BIN" test -p 2 -count=1 -timeout=90s -v ./pkg/epp/requestcontrol
CGO_ENABLED=0 "$GO_BIN" test -p 2 -count=1 -timeout=90s -v ./cmd/epp/runner -run '^TestFlowControlFeatureGateAdmissionControlWiring$'

# Final race run:56 overlapping functions pass.
CGO_ENABLED=1 "$GO_BIN" test -race -p 2 -count=1 -timeout=90s -v ./pkg/epp/datastore ./pkg/epp/controller

# Negative mutation, expected exit1 and three failing subcases.
CGO_ENABLED=0 "$GO_BIN" test -overlay=/private/tmp/wide-ep-discovery-ordering-repair-20261105/fence-disabled.overlay.json -p 2 -count=1 -timeout=90s -v ./pkg/epp/controller -run '^TestPodDiscoveryLifecyclePoolResyncOvertakesPodRead$'
```

The stored overlay contains original-machine absolute paths. For a portable reproduction, create an external JSON overlay mapping the review checkout's absolute pkg/epp/datastore/datastore.go path to this bundle's mutation/datastore.go. The mutation changes only the generation-comparison condition to false; the real checkout is unchanged.

The pre-repair ordering run used the exact source preserved under before/ and the same original test regex, and failed as expected. Prior complete cache counterexamples are copied under prior-cache-counterexamples/ and are historical executions, not reruns in this gate. The current cache tests assert their staleness directly plus the separate snapshot-join rejection; no cache implementation change occurred.

## Dependency recovery

Early requestcontrol compile attempts lacked exact pinned test artifacts. Default sandbox network attempts failed and are retained. Identical official-proxy recovery succeeded after explicit tool approval:

- go mod download -json github.com/onsi/ginkgo/v2@v2.31.0 github.com/onsi/gomega@v1.42.1
- go mod download -json golang.org/x/tools@v0.50.0
- go list -deps -test -json ./pkg/epp/requestcontrol ./cmd/epp/runner (recovered pinned x/mod0.41.0)

Recovery used GOPROXY=https://proxy.golang.org, GOSUMDB=sum.golang.org, GOTOOLCHAIN=local and isolated scratch storage. Dependency artifacts and available closure checksums matched unchanged go.sum. TEST_DEPENDENCY_MODULES.json records114 selected non-main module versions; raw acquisition/list outputs are retained. No alternative version or mirror was selected. Final test runs returned to GOPROXY=off.

## Verification

```sh
git --no-optional-locks diff --check
python3 verify.py
```

Run verify.py from this extracted bundle; optional --checkout PATH also checks final source hashes and pinned HEAD without writing to the checkout. The source patch is incremental to before/, and cumulative.patch is relative to the pinned base. Do not apply cumulative.patch over already-patched source. Initial dependency failures, the output-less anomalous race attempt, all successful runs and the expected mutation failures remain in the inventory.
