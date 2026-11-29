# Reproduction

Checkout: /Users/ayberk/dev/llm-d-router
Base HEAD: 3ee50d490cd99a5c7c1046b2171f4602e4c133b2
Branch: codex/wide-ep-d2-eligibility

Before editing, each of the four accepted UID-source hashes was checked against the preceding accepted VERIFICATION.json. All matched. before/ preserves that exact state. No dependency lock or production file was changed by this gate.

The context loader reported no exact registered workspace state pair. Repository AGENTS.md and targeted current source were inspected. No archive or upstream revision substitution occurred.

The only executed unit-test command, from the checkout:

```sh
export GOTOOLCHAIN=local GOWORK=off GOPROXY=off GOSUMDB=off GOFLAGS=-mod=readonly GOENV=off CGO_ENABLED=0 GOMAXPROCS=4
export GOMODCACHE=/private/tmp/wide-ep-discovery-witness-20261105/modcache
export GOCACHE=/private/tmp/wide-ep-discovery-lifecycle-20261105/buildcache
/private/tmp/host-gate-recovery-20261104.xUzvU8/downloads/golang.org/toolchain@v0.0.1-go1.27.2.darwin-arm64/bin/go test -p 2 -count=1 -v ./pkg/epp/controller -run '^TestPodDiscoveryLifecycle'
```

Exit1; five passing functions, two failing functions, four failing subcases. Full stdout/stderr and run environment/elapsed time are in lifecycle-pre-repair.*. No failures were retried, suppressed or converted to skips. No production repair was attempted after the source-scope stop. The wrapper run_go.py records exact invocation and output paths; it uses only retained local dependencies and the pinned Go1.27.2 toolchain.

The test fixtures use a local fake client, two target ports and synthetic UID values. The concurrency fixture calls actual PodReconciler and InferencePoolReconciler methods, with a Reader that pauses after obtaining its valid old object/NotFound. It does not inject direct stale datastore writes. The cache fixtures instantiate the production cache wrapper with a test-controlled Now clock and no background cleanup goroutine. They do not boot a full EPP runner or Kubernetes Manager.

The incremental patch is relative to before/, i.e. the accepted four-file uncommitted source state. cumulative.patch is relative to pinned HEAD and includes both increments. To reproduce independently, use a disposable checkout of the pin, apply the accepted UID patch and incremental.patch (or cumulative.patch once), then run the command above with the exact dependencies. Do not apply cumulative.patch over already patched source.

Formatting used only the pinned toolchain's gofmt on pkg/epp/controller/pod_reconciler_test.go. git diff --check passed. No other test suite, race detector, Kind, API server, GPU operation, commit, push or PR was performed.
