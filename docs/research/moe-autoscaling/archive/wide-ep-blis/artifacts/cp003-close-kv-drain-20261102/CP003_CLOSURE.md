# CP-003 closure — externally accepted native CPU observation API

2026-11-02 · **VALIDATED within bounded native CPU observation-API scope only**.

The current owner accepts independent external review of the complete source patch, six SHA256 hashes,41 previously reported passing functions, four deliberate mutation-test failures and raw evidence. This is the authority for closure; this documentation session does not impersonate a new external review. M1-002 remains IN_PROGRESS, full G0 NOT_ACCEPTED, architecture decisions unchanged.

## Source verification

The durable checkout now exists at `/Users/ayberk/blis-vllm`, remote `https://github.com/inference-sim/blis-vllm.git`, branch `codex/cp003-native-waiting`, unchanged HEAD/base `99d3fd73d0814bfcb54ff263d7f79accbaccba2e`. Its dirty tree is exactly the six accepted paths. Every current file matches the accepted RESULTS/source snapshot hash below. The earlier permitted temporary checkout `/private/tmp/cp003-native-waiting-20261102` also still exists and matches. Neither checkout was recreated, overwritten, edited or moved here. Current workspace permits read-only inspection of the durable source checkout; the llm-d documentation directory is writable.

| Accepted path | SHA256 |
|---|---|
| `compat/contract/contract.go` | `2a9bd33effcf353cb2155cd76806978efd904b2f79fca2e261f2b0044b65432f` |
| `compat/contract/dpgroup.go` | `6b916f13e7a4209c3884a813e6c761a1889e972e20f3e03670b17f3171850e37` |
| `compat/contract/handoff.go` | `670c85c0da94bac5e5823e4f1b0ecd1d3ecdbe74e820ac5e04a9720942bc7cf9` |
| `compat/engine/engine_metrics.go` | `e89a6168ec6800ed71906d8f3a6be6b606468028f5abaeeeb7d052f0c19fc14f` |
| `compat/contract/waiting_classification_test.go` | `c86a8a4602a3e6a7a9954722b87131eb84721ebf4f90224261760152793ecc7c` |
| `compat/engine/waiting_classification_test.go` | `6b307f5740cc8df20b66441d5dd9a0b24692be92f53e23989448faa530a16e63` |

Module/toolchain provenance remains Go1.27.2, blis-latency-kernel v0.4.0 / `726f64b8327fcdff932c51cd84053b13141ed997`, schemas v0.8.0 / `63bca77dd2a98ba51ad6e3f1bcf035a24dadd854`. V's package v0.32.0 contains the shared compatibility implementation and this opt-in bounded .31 interpretation; no .32 core support is inferred. go.mod/go.sum unchanged.

## Accepted execution and durable evidence

Original raw root: `/Users/ayberk/.codex/visualizations/2026/10/29/01a1889a-6f18-73c1-b09b-01f7a2241cbf/cp003-20261102/`.

Original review ZIP: sibling `/Users/ayberk/.codex/visualizations/2026/10/29/01a1889a-6f18-73c1-b09b-01f7a2241cbf/cp003-20261102-review.zip`,351013 bytes, SHA256 `23e6382a712b1c942a55e598c39344f68770498746a6c88fb467d824b50188a7`. This is a local retained archive, not an iPhone-download attachment or a newly uploaded public file.

The bundle contains complete six-file `source.patch` including untracked additions, baseline/final source, RESULTS/MANIFEST, exact COMMANDS and per-command environments/hashes, all stdout/stderr, initial failures, mutation procedure/snapshots, provenance and effort record. Final execution015: **41 top-level PASS functions =20 new +21 existing**, no failed/skipped function. This closure reads those accepted results, not a fresh rerun of all41. Mutation executions010–013 intentionally failed for admitted-deferral removal, premature landed-deferral removal, mutable query alias and DP capture after finish; restored source passed final checks. Earlier failure/disposition history is preserved in the original REVIEW_PACKET.

## Claim boundaries

Validated: opt-in native owner-based non-deferred/deferred membership; remote waiting/pull/landed phases; persistent running versus positive-token scheduled work; rank-local physical/logical KV observations; coherent DP decision and separately labelled standalone/finish/no-forward phases; explicit unsupported/unavailable/inconsistent outcomes; witness provenance; no-double-counting/read-only observations; explicit native DP2 rank-pair controls and same-context native deterministic/non-interference tests.

Not established: changed-library inference-sim linkage or Qwen/.29 CLI with this new V; actual MoE/EP hardware/kernel timing, real NIXL transfers/EPP admission, real-vLLM executed reason parity, publication/collector clocks, cross-binary trace portability, GPU or capacity-intervention fidelity. Synthetic witnesses remain SYNTHETIC_TEST_DOMAIN. Reused request IDs fail closed rather than acquiring a new trace schema. Native retained KV after drain was truthfully reported, not physically corrected by CP-003.

The new [standalone drain packet](../../NATIVE_KV_DRAIN_REPAIR_PACKET.md) records separate read-only investigation and CPU diagnosis, including the expected failing desired-release invariant. No repair or subsequent M1 implementation was performed. PRE_EDIT/RESULTS and the current output manifest preserve documentation/source integrity and the additional diagnostic evidence separately from accepted CP-003 history.
