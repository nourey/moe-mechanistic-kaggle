# Portable review verification

Unzip into an empty directory, then run:

```
python3 wide-ep-hosted-e0-20261106/verify.py
```

This verifies retained records and reconstructs the patches without Git, Go, network, GPU or simulation execution. It does not independently rerun CPU tests. Read REVIEW_PACKET.md, COROUTINE_AUDIT.md and COMMANDS.md before assessing the bounded claim. The ZIP SHA-256 receipt is next to the ZIP.

source.patch is incremental against the accepted pre-increment source captured under base/. before/ retains the previous Go-source baseline; source/ contains all 11 changed files. schema-module/ and schema-cumulative-v080.patch independently preserve the unpublished additive schema module. go.work paths are the actual local build paths and require equivalent pinned checkouts/cache to rerun Go tests. Compiled binaries are retained in scratch; the portable archive includes build information and SHA-256 rather than the large executable.

The known INV1 failure is retained. A sandbox localhost-bind failure in the earlier wider package run is also retained; its explicitly permitted local recheck passes. Raw warning lines are retained, including warnings from existing horizon-limited tests. No full-repository green-suite claim is made.
