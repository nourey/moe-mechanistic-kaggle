# Exact targeted CPU reproduction commands

Existing source/assertions were unchanged. The new diagnostic file was visible only through Go -overlay. Execution003 intentionally fails the desired release invariant on unrepaired code.

## Execution 001 — exit 0
```sh
cd /Users/ayberk/blis-vllm
env GOTOOLCHAIN=local GOMODCACHE=/private/tmp/cp001-m1-001-20261101/gomod GOCACHE=/private/tmp/cp001-m1-001-20261101/gocache GOPROXY=off GOSUMDB=off /private/tmp/blis-m0-001-20261030/gomod/golang.org/toolchain@v0.0.1-go1.27.2.darwin-arm64/bin/go test -mod=readonly ./compat/contract -run '^TestWaitingClassification_FinishAbortFailureAndDrainCleanup/drain-landed$' -count=1 -v
```

## Execution 002 — exit 0
```sh
cd /Users/ayberk/blis-vllm
env GOTOOLCHAIN=local GOMODCACHE=/private/tmp/cp001-m1-001-20261101/gomod GOCACHE=/private/tmp/cp001-m1-001-20261101/gocache GOPROXY=off GOSUMDB=off /private/tmp/blis-m0-001-20261030/gomod/golang.org/toolchain@v0.0.1-go1.27.2.darwin-arm64/bin/go test -mod=readonly -overlay=/private/tmp/cp003-kv-drain-investigation-20261102/overlay.json ./compat/contract -run '^TestKVDrainInvestigation_' -count=1 -v
```

## Execution 003 — exit 1
```sh
cd /Users/ayberk/blis-vllm
env GOTOOLCHAIN=local GOMODCACHE=/private/tmp/cp001-m1-001-20261101/gomod GOCACHE=/private/tmp/cp001-m1-001-20261101/gocache GOPROXY=off GOSUMDB=off /private/tmp/blis-m0-001-20261030/gomod/golang.org/toolchain@v0.0.1-go1.27.2.darwin-arm64/bin/go test -mod=readonly -overlay=/private/tmp/cp003-kv-drain-investigation-20261102/overlay.json ./compat/contract -run '^TestKVDrainDesired_ReleaseOnDrain$' -count=1 -v
```
