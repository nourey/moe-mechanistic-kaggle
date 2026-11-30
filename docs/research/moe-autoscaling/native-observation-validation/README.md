# E-H200-002 CPU/source validation — 2026-11-30

Base: `eb1952f2c6932cd8aebf5d290627e2a37b627e82`. This directory belongs to the
Git commit containing it; it is not a physical qualification receipt.

| Check | Actual result |
|---|---|
| Python 3.14.10 CPU suite | **235 PASS, 0 FAIL, 0 SKIP**; 59 additional cases relative to 176 at the previous checkpoint |
| Pinned native source fixture | Seven tests apply/compile the 11 exact pristine `db952` files and execute selected native methods with CPU fakes; no native GPU runtime imported |
| Graph/identity negative controls | Stale device-generation receipt, wrong placement, wrong request owner and capture-only evidence rejected; synthetic receipts only |
| Observation-copy controls | Exact tensor/slot-map byte reservation, compute→copy stream dependency, pinned CPU read after copy event; fake CUDA API, not physical stream qualification |
| Native NIXL/state controls | Partial DONE/PROC handles, mixed HOST/DEVICE remote identity, successful handle release, pre-reset Mamba copy-plan boundary; CPU native-method execution |
| Image procedure | Strict pre/post source hashes, patch/context mismatch and symlink refusal; **28-file sealed context actually assembled and hashes checked** |
| Kustomize | Stage 1 four requested GPUs / Stage 2 six requested (eight possibly reserved), both rendered |
| Actual benchmark renderer | Pinned RenderSpecification/RenderPlans for both E0 stacks passed, network/cluster access denied during rendering |
| Deployment with missing inputs | Both final validations refused as expected; example remains non-deployable |
| Staged whitespace check | Full check flags required single-space unified-patch context lines and a verbatim log EOF; code/docs check excludes only that patch and raw benchmark stderr. Raw warnings are retained |
| Preservation | All 13 pre-existing dirty experiment files and seven native Core producer files retain original hashes |
| Physical runtime | NOT_EXECUTED; no image build/pull, model download, H200, cluster or GPU work |

## Reproduce

Use an existing isolated Python >=3.14 environment with PyYAML/Jinja2/pydantic and
FastAPI/httpx. The exact local interpreter and commands are in `COMMANDS.json`;
the native source fixture path is in `CHECKPOINT.json`. No dependencies were
installed in this increment.

```bash
VLLM_SOURCE_DIR=/path/to/pinned-vllm python3.14 deploy/openshift/h200/validate_offline.py \
  --benchmark-dir /path/to/pinned-llm-d-benchmark --output /new/external/review-directory
```

The helper supplies the repository/tests import paths and process-local
`core.quotePath=false` for old Unicode-filename fixtures; global Git config and
dependencies remain untouched. Without VLLM_SOURCE_DIR the seven source cases are
explicitly skipped, so that result cannot reproduce this checkpoint's coverage.
This run used `db9527a46873454610df6dbedf79a36d6bf1a7f6`; benchmark base is
`dce3622d3af357ce528eebd5ae575c999cb8146b`.

`tests.stderr` is the full unittest log; stdout/stderr for every final command and
the final summary are retained. `SOURCE_HASHES.json` records implemented sources,
tests and current documentation; `ARTIFACT_SHA256SUMS` covers these public receipts
except itself. The native patch manifest independently pins all 11 original and
patched files. `BUILD_CONTEXT_MANIFEST.json` includes exact staged plugin hashes.
The derived image digest/SBOM/UCX build are absent, not inferred from this context.

## Failed attempts and review

`tests-attempt-1.*` preserves the initial **37 tests / four fixture errors**:
callback test emitter signature, obsolete map-copy fixture and dynamic build-tool
imports. Test harnesses were corrected to the actual API; assertions were not
deleted. Subsequent results are retained externally as well as this final suite.
Source-patch generation initially stopped on ambiguous textual match counts;
unique native contexts were selected before producing the candidate. The final
strict patch applier and `git apply --check` both passed. No native checkout was
patched. The first receipt assembly's link check ran before this README existed;
that assembly failure is recorded in `ASSEMBLY_ATTEMPT.txt`.
`staged-diff-full.*` retains the subsequent full staged whitespace warnings;
unified-diff context spaces and raw logs were not rewritten to satisfy formatting.
One extra source-test EOF blank line was removed without changing test behavior.

Independent read-only source review found export-time `.cpu()` synchronization,
omitted slot-map reservation and missing mixed-NIXL/release coverage. These were
corrected; the follow-up confirmed those corrections and found an unbounded EPLB
error list. That list is now capped, with a 100-rejection regression. This is
source review plus CPU checks, not independent H200 acceptance. Exact physical
memory/ordering, graph/DBO execution and perturbation remain unverified.

Original full local review directory:
`/Users/ayberk/.codex/visualizations/2026/10/29/01a1889a-6f18-73c1-b09b-01f7a2241cbf/h200-native-observation-20261129/`.
The older `h200-validation/` and its 176-test checkpoint remain unchanged historical
evidence. The current green Python suite does not erase the separate historical
Go broad regression (577/1/2 and in-flight warnings).

Next: [bounded native H200 acceptance and commands](../NATIVE_OBSERVATION_QUALIFICATION.md).
No BLIS fitting/controller, physical E0 result or D2 benefit is established.
M1-002 IN_PROGRESS; M1-007 physical Q unexecuted; G0 NOT_ACCEPTED.
