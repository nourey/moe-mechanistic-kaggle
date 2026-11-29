# Issue #1525 · two-GPU CKS smoke handoff · 2026-11-09

Local render, patch applicability, Actions lint and focused safety checks
passed. The manual caller is still deliberately disabled by an all-zero
infra ref. No dispatch, cluster access, allocation, or G0 approval occurred.

## Reviewed source and diff boundary

| Source | Base / pin | Candidate files |
|---|---|---|
| llm-d | `4722fa3984dd4ec5cdb264adc16afbd6194d549b` | `.github/workflows/research-1525-nixl-smoke.yaml`, `.github/scripts/e2e/research-1525-nixl-smoke.py`, existing three-file component in `guides/pd-disaggregation/modelserver/gpu/vllm/research-nixl-2gpu/` |
| llm-d-infra | `c4392a2e74bb255c54803147839fb1f2efea2909` | `.github/workflows/reusable-ci-nightly-benchmark.yaml` via the **current** `llm-d-infra-1525.patch`. Base workflow Git blob `0a1c56ffc52b4512ac1308f509ac8fd04ed059ce` matched public metadata. |
| llm-d-benchmark | `dce3622d3af357ce528eebd5ae575c999cb8146b` | Existing `config/scenarios/research/nixl-pd-2gpu.yaml` and `config/specification/research/nixl-pd-2gpu.yaml.j2`. |
| Diagnostic runtime | vLLM `0.31.0` source `db9527a46873454610df6dbedf79a36d6bf1a7f6`, Qwen3-0.6B revision `c1899de289a04d12100db370d81485cdf75e47ca` | Approved image and chart artifacts are still missing. Local router chart fixture at `3ee50d490cd99a5c7c1046b2171f4602e4c133b2` was not the production chart. |

The follow-up changes explicitly map the one research secret in the caller
and declare it in the reusable workflow. Existing nightly secret names
remain optional and existing jobs retain their steps. The research script
sets the benchmark plan/log directories before rendering. Cleanup now uses
named resource paths from the saved render with foreground DeleteOptions
and server UID/resourceVersion preconditions. It verifies disappearance of
the render's objects and owned Pods. A conflict refuses deletion rather than
falling back to a broad selector.

## Maintainer release gate

1. Review/apply the current infra patch against its exact base and publish
   the reviewed revision. Replace the zero ref with that immutable commit.
   Publish the llm-d caller/driver/overlay and benchmark scenario/spec on
   trusted reviewed refs. Record their exact tip SHAs.
2. Prepare the existing dedicated CKS namespace `wide-ep-1525-nixl-smoke`
   with label `research.llm-d.ai/issue=1525`, InferencePool CRD and the
   `llm-d-hf-token` model-access secret. Confirm two allocatable physical
   NVIDIA GPUs, one per TP1 serving Pod, and the two inherited `rdma/ib`
   requests and authorized NIXL path. Agree on the allocation and spending
   owner. This is the small-model P/D diagnostic.
3. Create the protected GitHub environment `research-1525-cks` with required
   reviewers and trusted-ref restrictions. Put
   `ISSUE_1525_CKS_KUBECONFIG_B64` only in that environment, with no duplicate
   at repo/organization scope. The credential needs namespace-scoped
   create/get/list/watch/delete, Pod exec/log/port-forward, and read access
   to the single Namespace object. It needs no namespace or CRD mutation.
4. Populate the protected environment variables:
   - `ISSUE_1525_LLMD_SHA`, `ISSUE_1525_BENCHMARK_SHA`
   - `ISSUE_1525_CKS_SERVER`, `ISSUE_1525_CKS_NAMESPACE_UID`
   - `ISSUE_1525_ROUTER_CHART_VERSION`, `ISSUE_1525_ROUTER_CHART_SHA256`
     (SHA-256 of the fixed official OCI chart's downloaded archive)
   - `ISSUE_1525_IMAGE_DIGESTS_JSON`: exact rendered image strings mapped
     to approved immutable registry digest references. Cover the vLLM
     modelserver, NIXL routing sidecar, EPP and Envoy images in the actual
     approved chart/overlay. Record source and build provenance.
   - `ISSUE_1525_ARTIFACTS_APPROVED=true` after approving visibility of GPU
     identifiers, bounded logs and synthetic request evidence.
5. After separate physical-run authorization, a maintainer with dispatch
   permission starts the manual workflow and a reviewer approves the
   environment job. Confirm teardown or reconcile remaining run-owned
   objects if a timeout, lost runner or resourceVersion conflict occurs.

## Evidence and reproducibility

The prior 7/7 result was retained, without rerunning its unchanged scope.
`STATIC_CHECKS.log` verifies the public base blob, clean patch application,
byte-for-byte candidate reproduction and Actions lint. The only filtered
lint warning is the baseline's existing `ubuntu-26.04` runner label.

`FULL_RENDER.log` and `RENDER_SUMMARY.json` contain the Python 3.14.0
RenderSpecification + RenderPlans result. The real workflow entry function
produced one plan with 38 rendered templates and 39 files. The effective
config uses Qwen3-0.6B and the dedicated namespace, with all benchmark
deployment methods disabled and an external gateway. The Kubernetes
overlay is rendered separately. The renderer ran with an audit hook
forbidding DNS, connections and subprocess execution. It wrote artifacts
only under this evidence directory. The first failure and the later
assertion-field correction are retained.

`INCREMENT_TESTS.log` has 5/5 focused checks. A real kubectl client sent the
named DELETE with UID/resourceVersion and Foreground to an ephemeral
localhost HTTP fixture. The fixture returned a conflict for a stale UID.
`LOOPBACK_DELETE_RECEIPT.json` preserves both requests. This tested the
client and error handling, not the deployed CKS API or garbage collection.
The three former fixture/tool transport failures and the initial sandbox
denial are preserved. Full inputs and hashes are in `SOURCE_SHA256SUMS`.

The frozen Kaggle ZIP hash matches. `KAGGLE_ACCESS.json` records the
authentication/access blocker. No probe, runtime or smoke ran. Kaggle is
independent of this CKS handoff.
