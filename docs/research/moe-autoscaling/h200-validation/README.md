# CPU/static validation — 2026-11-29

Result: **PASS for bounded CPU/static checks; PARTIAL implementation readiness,
not H200 physical qualification or full mechanistic E0 release.**

- Python 3.14.10 in an isolated /private/tmp toolchain; system Python unchanged.
- 32 new H200 fixture tests passed, plus 144 tracked legacy tests: **176/176**.
- Stage1/Stage2 Kustomize output passed; two/three independent EP2 group tests cover
  four/six GPUs, isolated worlds/ports, D2 static exclusion, SCC/arbitrary UID and
  final-render refusal on missing inputs.
- Actual pinned RenderSpecification/RenderPlans: **two stacks, 38 templates each,
  zero render/YAML errors**. Standup engines are disabled, Gateway external.
  Projection/default sanity profiles are not scientific E0 execution plans.
- Python compilation and git diff whitespace checks passed.
- `oc`, kubeconform and kubeval unavailable; no OpenShift server/CRD/SCC validation.
- No image build/pull, model download, native vLLM/GPU inference or cluster access.

## Failed attempts retained

`validation-1`: 170 tests, 2 failures + 2 import errors; root/tests Python path was
missing for old fixture imports. `validation-2`: 176 tests, 5 failures. Existing
`nccl_check.py` (two) and `moe_kernel.py` (three) interpreted Git-quoted Unicode
archive filenames as literal filenames before their fake coordinators could run.
The source/tests are byte-identical to 9c2e8fc (LEGACY_BASELINE.json).

Final run supplies root/tests PYTHONPATH and process-local `core.quotePath=false`;
no global/repository Git config, legacy source or assertions were changed. The
default-context limitation is preserved, not described as a production code fix.
Exact argv/environment and full test stderr are retained beside this report.

The first standalone benchmark projection carried stock vLLM0.32 defaults. The
adapter was corrected to explicit0.31 for all relevant vLLM fields; first/second
render attempts and logs remain at the external review root. Benchmark nightly
helper placeholders remain NON_DEPLOYABLE metadata, never approved image pins.

Initial dependency acquisition hit restricted-network DNS and succeeded with
approved isolated downloads. uv initially created one user python3.14 symlink;
its exact target was verified and that newly created link removed. The downloaded
Python and dependencies remain solely in temporary directories. No existing
environment/project lock changed. An endpoint test emits a Starlette/httpx
deprecation warning; no dependency substitution was made for it.

## Review limits

Static native boundary review found/fixed a destructive snapshot close and
unstructured unavailable-engine response. CPU negative controls now cover these
and unauthorized/arbitrary RPC denial. The final wider EPP source-review attempt
hit the reviewer agent usage limit; no independent final sign-off is claimed.

Full token/ubatch/logical-expert/physical-placement/GPU-dependency attribution under
natural V1+DBO+NIXL remains UNVERIFIED. No feature guard is bypassed. This report
does not qualify actual model residency, EP, NIXL, hybrid state continuation,
EngineCore attestation, live D2 readiness or a predictive signal.

Public source hashes and preserved old-work hashes accompany this report.
Complete original command/render archives stay on the original Mac at:
`/Users/ayberk/.codex/visualizations/2026/10/29/01a1889a-6f18-73c1-b09b-01f7a2241cbf/h200-openshift-20261129/`.
Historical 577 PASS/1 FAIL/2 SKIP BLIS result remains PARTIAL in prior records;
these 176 Python fixtures are a different suite.
