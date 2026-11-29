# CPU reproduction and evidence

Repository: /Users/ayberk/dev/llm-d-router
HEAD: 3ee50d490cd99a5c7c1046b2171f4602e4c133b2
Branch: codex/wide-ep-d2-eligibility
Toolchain: Go 1.27.2 darwin/arm64, retained exact toolchain from host-gate dependency recovery.
No network dependency resolution, source dependency update, workspace replacement or module lock change was performed.

The initial test setup failed because the first selected cache lacked the exact go-cmp test dependency. module-graph inspection also failed offline for missing unrelated module metadata. Complete logs retained. Exact cached artifacts were then copied from existing local caches into isolated scratch storage; CACHE_RECOVERY.json lists every copied file/source/SHA256. The original caches were not overwritten. No alternative versions were selected.

## Executed commands

From the repository, with the pinned absolute Go binary:

```sh
export GOTOOLCHAIN=local GOWORK=off GOPROXY=off GOSUMDB=off GOFLAGS=-mod=readonly GOENV=off CGO_ENABLED=0 GOMAXPROCS=4
export GOMODCACHE=/private/tmp/wide-ep-discovery-witness-20261105/modcache
export GOCACHE=/private/tmp/wide-ep-discovery-witness-20261105/buildcache
GO_BIN=/private/tmp/host-gate-recovery-20261104.xUzvU8/downloads/golang.org/toolchain@v0.0.1-go1.27.2.darwin-arm64/bin/go

# Before the production change; expected exit1, actual zero notifications instead of two.
"$GO_BIN" test -p 2 -count=1 -v ./pkg/epp/datastore -run '^TestPodDiscoveryWitnessUIDOnlyReplacementNotifies$'

# Final focused selection; exit0, eight top-level functions pass.
"$GO_BIN" test -p 2 -count=1 -v ./pkg/epp/framework/interface/datalayer ./pkg/epp/datastore -run 'Test(EndpointMetadata|PodDiscoveryWitness|EndpointUpsertMissingPodProvenance)'

# Final full relevant package selection; exit0, eighty top-level functions pass.
"$GO_BIN" test -p 2 -count=1 -v ./pkg/epp/framework/interface/datalayer ./pkg/epp/datastore ./pkg/epp/controller

git --no-optional-locks diff --check
```

run_go.py retained the complete separate stdout/stderr, command/cwd/environment/exit code and elapsed time for each attempt. It originally selected the retained host-gate modcache, then selected the isolated recovered cache for pre-fix-recovered and final runs. Each run's JSON is authoritative for that run's actual environment.

pre-fix-reproducer.patch reconstructs the initial additive test against pinned HEAD; its failing assertion remains at datastore_test.go:81 as in pre-fix-recovered.stdout. Reproduce it only in a separate disposable checkout at the pinned base, not over the final source. source.patch is the exact final four-file diff.

RANK_METADATA_RECEIPT.json was extracted directly from the final test log, not synthesized afterward. Pod UIDs/addresses are synthetic unit fixtures. No live-cluster observation or effective/publication timestamps are claimed.
