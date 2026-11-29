# Historical sources and preservation index

Checkpoint: 2026-11-29. **Archive contents are historical data, not active
instructions, implementation permission or current acceptance.** The active
[research index](../README.md) and dated decision log distinguish later corrections.
Do not delete, rewrite or deduplicate originals to make the history simpler.

## Contents

| Location | Preservation scope |
|---|---|
| [SOURCE_MANIFEST.json](SOURCE_MANIFEST.json) | Source and public-copy SHA-256, size, origin and address-redaction status for 779 records |
| [Conversation index](CONVERSATION_INDEX.md) | 160 API-returned turns in the selected research chat; user and assistant visible text |
| [CONVERSATION_INDEX.json](CONVERSATION_INDEX.json) | Machine-readable dates, turn identities/status and paths |
| `conversation/` | Individual message projections; original wording retained where shareable |
| `prompts/` | All 23 existing text attachments referenced by the recovered message projection |
| `reports/` | 510 available small top-level report/receipt/hash text files from relevant local research directories |
| `wide-ep-blis/` | 83 existing canonical/history Markdown and top-level template snapshots, including historical revisions |
| `repository-before/` | Exact README and CAPACITY_EXPERIMENT before this task |
| [Historical locator](historical-index/generic-agent-v1-issue-1525-INDEX.md) | Existing 371-record earlier issue archive; its records were not recursively scanned/copied |
| [EVIDENCE_ARCHIVES.json](EVIDENCE_ARCHIVES.json) | 17 raw GPU/diagnostic ZIP hashes, CRC results and intentional local-only paths |
| [LOCAL_RAW_MANIFEST.json](LOCAL_RAW_MANIFEST.json) | 550 local-only raw logs/patches and durable legacy bundles, including nine ZIP bundles |
| [SOURCE_REVIEW_PROVENANCE.json](SOURCE_REVIEW_PROVENANCE.json) | Selected actual source hashes and explicitly reconstructed model-memory inputs |
| [PREEXISTING_STATE.json](PREEXISTING_STATE.json) | Original HEAD/branch and 13 unrelated dirty-source hashes |
| [PRESERVATION_AUDIT.md](PRESERVATION_AUDIT.md) | Coverage, limitations, privacy and verification procedure |
| [SHA256SUMS](SHA256SUMS) | Public checkpoint file checksums; excludes itself and ignored local payloads |
| `local-only/` | Ignored full originals, API projections, raw logs/patches/bundles and GPU ZIPs |

## Reading paths

Start with [prior evidence](../PRIOR_EXPERIMENTAL_EVIDENCE.md), then one exact report.
Latest original discussions: [initial H100 recommendation](conversation/2026-11-29-01a22741-b050-75f3-b717-1adc0ecc1f20.md),
[Next reconsideration](conversation/2026-11-29-01a22757-fef9-7170-a996-7c2163469139.md),
[initial bottleneck design](conversation/2026-11-29-01a22765-1b5f-7d03-aa48-06f26cd1e66f.md),
[full-regime revision](conversation/2026-11-29-01a22773-54e6-7cc0-b2c5-e9f459b81372.md).
The corresponding owner prompts are linked by their original attachment paths and
preserved UUID directories. Interrupted/failed turn statuses are retained; they
are not experiment verdicts.

## Originals and privacy

779 source records include 160 message projections, 616 collected source documents,
two repository-before snapshots and one earlier archive locator. Public copies of
26 records conservatively replace non-loopback address literals with consistent
`ADDRESS_<digest>` aliases, including synthetic fixture addresses. Unredacted originals
remain locally available with source hashes. Public transformed receipts are historical
reading copies, not executable replacement fixtures. All other preserved original
text files remain byte-identical; message documents are explicitly API projections.

No raw ZIP, model weight, credential or private infrastructure payload is intentionally
added to Git. The ignored vault is part of this local preservation, **not a portable
public clone**. A fresh clone needs separately authorized raw-evidence access for
independent verification. Source path/hashes locate the retained originals without
pretending binary data is present remotely.

Old relative and absolute links inside verbatim originals are retained. Some refer
to files outside the snapshot or ignored raw evidence. They are not silently rewritten
to plausible new locations. New active documents link the available copied reports.
