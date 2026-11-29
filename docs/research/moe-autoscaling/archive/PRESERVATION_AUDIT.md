# Preservation audit and reproducibility

Checkpoint: 2026-11-29. This is documentary preservation and integrity checking,
not requalification of prior scientific results or execution permission.

## What was recovered

- The selected Codex chat `01a1889a-6f18-73c1-b09b-01f7a2241cbf` was paginated to
  `hasMore=false`: 17 pages, 160 turns. User messages and assistant commentary/final
  answers were projected into individual Markdown records, preserving returned text.
- All 23 referenced text-attachment directories existed. Their original texts are
  preserved; historical prompts are not current operating instructions.
- 83 existing canonical/history Markdown/template files and 510 small report/receipt
  text files were copied with provenance. Older revisions and failed attempts remain.
- Repository README/CAPACITY originals and the existing generic issue archive
  locator were preserved. The 371-file legacy archive was not bulk-loaded.
- 17 available Kaggle/OLMoE evidence ZIPs were copied unchanged to the ignored local
  vault and CRC/hash checked. All 17 ZIP CRC checks passed. Inner scientific manifest
  verifiers and GPU experiments were not rerun.
- 550 raw logs/patches/legacy review bundles were copied unchanged and copy hashes
  verified locally. These include nine older durable ZIP bundles. Their payloads
  are intentionally excluded from Git.

## What is not a complete original transcript

The API projection excludes tool outputs, internal reasoning, subagent internals and
non-text media. The API was requested with includeOutputs=false and its supported
per-item output limit; its returned messages are not a certified complete application
export. No unavailable text was reconstructed and labelled original. The current
preservation turn was in progress at export, so it has no final answer in the snapshot.
Unrelated chats were not read. Existing source reports/logs supply additional evidence
where available; absence of a source is not filled by a guessed conversation.

The model-memory receipt is separately labelled a reconstruction from reviewed
metadata inputs. It is not an original HTTP response, weight load or GPU allocation.
Selected source hashes verify which local files support statements, not what binary
was loaded in a previous Kaggle run.

## Privacy and transformation

Before public copying, selected text was scanned for credential/private-key patterns
and infrastructure addresses. No token/private-key pattern was detected by that
bounded scan; this is not a universal secret-detection guarantee. Twenty-six public
records received deterministic address aliases. Source and derived hashes differ
explicitly in SOURCE_MANIFEST; originals are unchanged in local-only/originals.
Public copies are not asserted raw executable evidence after redaction.

The vault's tracked .gitignore excludes all payloads except its own README and
.gitignore. Staging is restricted to root README/AGENTS and the new documentation
tree. No raw archive, code change, lockfile or model weight belongs in this commit.

## Local verification procedure

From the research repository root:

```sh
shasum -a 256 -c docs/research/moe-autoscaling/archive/SHA256SUMS
git show --stat --oneline HEAD
git diff --name-only HEAD^ HEAD
git status --short
git ls-remote origin refs/heads/main
```

The preservation validation additionally checks every public source hash against
SOURCE_MANIFEST, local original hashes, 17 ZIP receipts and the raw copy manifest;
new active Markdown links; absence of staged ignored payloads; and the 13 original
dirty-source hashes. Historical verbatim links can point outside the copied tree;
that does not mean those external artifacts were deleted.

The public checksum file covers checkpoint files except itself and ignored payloads.
It will naturally become stale if active documents are later edited: later work must
either update the checkpoint manifest deliberately or record a new dated checkpoint.
Do not rewrite archived original hashes to hide changes.

## Failed preservation attempts retained in the process record

The first read_thread request exceeded its output-limit setting; a subsequent
turnLimit=12 request was rejected. Export succeeded with supported limits and
turnLimit=10. Initial Git remote inspection hit restricted DNS; the authorized
network retry resolved the unchanged remote main SHA. These setup errors are not
research failures or experiment results.

Detailed current-task command/verification receipts live in the existing local
research-preservation-20261129 review directory. Commit/push outcome and remote SHA
are reported after execution; this document does not predeclare publication success.

An independent review-agent invocation could not complete because of its usage
limit. ROOT performed the consistency/integrity review; this checkpoint must not
be described as independently signed off merely because review was requested.
