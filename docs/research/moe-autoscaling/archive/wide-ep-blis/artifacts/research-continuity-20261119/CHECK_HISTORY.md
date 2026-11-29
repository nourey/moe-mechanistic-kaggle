# Documentation-check history

- Initial terminal invocation inherited a removed historical cwd; using the existing `/Users/ayberk/dev/llm-d` checkout restored local execution. No source action was performed by the failed invocation.
- First preservation-audit attempt stopped with `KeyError: retained`: RETAINED_EVIDENCE mixes copied files and already-canonical references. The corrected audit distinguishes `retained` from `canonical_relative_path`; no evidence file was changed to satisfy it.
- Corrected audit: six unchanged repository identities/statuses, 85 preserved dirty-source hashes, 11 dependencies equal to pinned HEAD, ten untouched original Markdown files, five exact before copies, 35 unchanged task-status declarations and ten unchanged decision declarations.
- Documentation patch check and reconstruction: exit 0; all eight resulting canonical document hashes match. New local links/anchors validated; no engine or benchmark tests rerun.
- Existing successful Kaggle ZIP: CRC valid, registered archive SHA-256 matched, 42/42 internal manifest entries matched; 43 ZIP entries include the manifest. No new GPU run or payload-lane resolution.
- Normal `git diff --stat` / `git diff --check` returned empty output because this canonical research directory is untracked. REVIEW.patch explicitly includes that otherwise-hidden documentation content.

These checks establish preservation and documented scope only, not physical or behavioral validation.
