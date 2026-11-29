# Commands and outcomes

- Context loader from /Users/ayberk/dev: no registered exact workspace state pair (exit2).
- Checked /Users/ayberk/dev/llm-d-router and /Users/ayberk/llm-d-router: absent.
- Targeted path searches found F only in retained Go module caches; caches were inspected read-only.
- git clone --no-checkout https://github.com/inference-sim/llm-d-router.git /Users/ayberk/dev/llm-d-router: initial sandbox DNS failure (exit128); identical clone succeeded with explicit tool escalation approval.
- git switch -c codex/wide-ep-d2-eligibility 3ee50d490cd99a5c7c1046b2171f4602e4c133b2: exit0.
- git rev-parse HEAD; git branch --show-current; git status --porcelain: exact pin/branch and empty status.
- Bounded sed/rg source inspection; source snapshots and SHA receipts retained in this directory.
- SHA comparisons against git show HEAD:<path>: all retained sources and module locks equal pinned Git objects.
- git diff HEAD: empty; source.patch is empty.

No test, build, Kind, Kubernetes or GPU command was executed. An exploratory `go env GOMODCACHE GOPATH GOTOOLCHAIN` in the host inference-sim checkout attempted Go1.27.2 auto-resolution and failed because the default global module-cache directory is not writable. No test ran; no global cache workaround was made. Environment preparation is not established by this preflight.

Checkout setup changed only the new checkout's Git metadata and materialized its pinned source. Existing host/native/benchmark/llm-d source trees were not modified.
