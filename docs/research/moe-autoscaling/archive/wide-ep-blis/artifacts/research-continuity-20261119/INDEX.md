# Research continuity evidence capsule — 2026-11-19

This is a local preservation and source-inspection checkpoint for llm-d-autoscaling #1525. It adds no tests or physical observations and approves no implementation, G0, FD-001, hardware or spending. Begin with [the canonical handoff](../../RESEARCH_HANDOFF.md).

## Contents and provenance

| Record | Meaning and limit |
|---|---|
| [PREEXISTING_STATE.json](PREEXISTING_STATE.json) | Six repository HEADs/branches/status, pre-existing dirty source hashes and all 15 original canonical Markdown hashes. The research directory was already untracked. |
| `before/` | Exact before copies of ROADMAP, TASKS, EVIDENCE, remaining gaps and DECISIONS. Old results and decisions remain recoverable. |
| [REPORT_PROVENANCE.json](REPORT_PROVENANCE.json), `reports/` | Six original final assistant messages from Codex thread `01a1889a-6f18-73c1-b09b-01f7a2241cbf`, “Assess BLIS for Wide-EP autoscaling”: initial design review, Rounds 1–4 and Measurement Contract v0.1. Turn/message IDs and dates retained. UTF-8 preservation may add one terminal LF; body not rewritten. These historical analyses/drafts are not independent measured evidence. |
| [REQUEST_PROVENANCE.json](REQUEST_PROVENANCE.json), `requests/` | Six exact original user request attachments, including this continuity instruction. Source paths, bytes and hashes retained. They are historical task inputs, not future execution permissions. |
| [RETAINED_EVIDENCE.json](RETAINED_EVIDENCE.json), `retained-evidence/` | 31 selected existing receipts/logs/review/source records, copied byte-for-byte from the Nov5–7 packages. Complete original bundles remain at their source paths; this capsule is not a substitute for omitted files or source snapshots. |
| [SOURCE_MANIFEST.json](SOURCE_MANIFEST.json) | 56 exact current source hashes across six repositories, existing canonical archive hashes/CRC and selected source identities. Base HEAD plus local patch is distinguished from release images. Optional absent benchmark `uv.lock` is recorded, not fabricated. No build or linkage test rerun. |
| [HISTORICAL_PROVENANCE.json](HISTORICAL_PROVENANCE.json), `historical-mechanics/` | Three exact archived locator/current-state/PR-index copies; August CPU mechanics context, not current instructions or GPU evidence. |
| [UPSTREAM_STATE.json](UPSTREAM_STATE.json) | Read-only current API status for issue #1525, merged #1610 and closed/unmerged #1530; no external write. Supplied newer maintainer feedback remains attributed to the user conversation. |
| [COVERAGE_AUDIT.md](COVERAGE_AUDIT.md) | Ten-question documentary loss-prevention check for 22 topics; empirical unknowns stay unknown. |
| [REVIEW.patch](REVIEW.patch) | Complete incremental documentation patch: five existing files plus three new canonical documents, including untracked content. Does not include source code. |
| [AUDIT.json](AUDIT.json) | Scope, protected sources/locks, unchanged milestone lines and original documents, exact copy integrity and local link checks. Documentation validation only. |
| [INVENTORY.json](INVENTORY.json), [SHA256SUMS](SHA256SUMS) | Explicit payload inventory and hashes, excluding checksum self-reference. Existing historical source manifests are not regenerated or relabelled. |

The new English causal reference and contract are qualified consolidations, not byte-identical translations or independent approvals of the original Turkish reports. Original text remains under `reports/`.

## Existing experiment evidence preserved

Hosted control/treatment remains 8/8 completed per arm, D2 dispatch 0 versus 4, synthetic readiness and simulated timing. Broad regression remains **577 PASS / 1 FAIL / 2 SKIP**, including its accepted baseline failure and unresolved warning variation. Real E0/NO_CHANGE and production `LIVE_READINESS_UNAVAILABLE` remain distinct. Native Linux ARM64 20/20 and separate ZeroMQ probe prove CPU identity/IPC only. Full-suite missing-fixture failures from native drain remain in their unchanged canonical archive.

The successful Kaggle archive is `../../artifacts/kaggle-1525-t4-20261110/kaggle-1525-t4-cuda-import-evidence.zip`, SHA-256 `f39ca07989c395ae7bf276db26ce3cb8071691d5f225e1dfd8b0a98565d3ae7f`. Rechecking existing data gives **43 ZIP entries, including the checksum file, and 42/42 matching internal manifest hashes**. This is consistent with the historical 42-file verification, not an extra GPU run. UCX payload lane remains unresolved; no repeat requested.

## Historical mechanics

Archive lookup used `/Users/ayberk/.codex/generic-agent-v1/archive/INDEX.md`, then the exact `llm-d/issue-1525/INDEX.md` and referenced `records/llm-d/.codex/work/1525/CURRENT_STATE.md` and `pr-1530/INDEX.md` only. It retains August CPU Kind whole-group 1->2->1 mechanics, WVA/KEDA/HPA/LWS actuation and replay history. This is not target GPU capacity or current WVA endorsement. The archived OPEN PR statement is historical; the current API says #1530 CLOSED, NOT MERGED. Do not treat a populated merge-commit field as merged=true.

## Reproducible inspection

From this directory, run `shasum -a 256 -c SHA256SUMS` to check the preserved capsule. Read AUDIT and SOURCE_MANIFEST to compare the recorded source and dependency hashes against the same absolute checkouts. Read REVIEW.patch alongside `before/` and the three current documents; it is review material, not authorization to apply it elsewhere. No original evidence archive or implementation was changed to perform these checks.

The research directory is Git-untracked. This task neither commits it nor guarantees off-machine backup. The copy is durable within the local canonical directory; owner-approved Git tracking or another backup is still required for versioned/off-machine preservation. No cleanup of old artifacts is authorized.
