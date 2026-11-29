# Issue #1525 two-GPU Actions candidate

Local checks passed. Actions runtime remains blocked on maintainer-controlled
inputs and publication. This diagnostic is outside the four-/six-GPU
research protocol and requires separate execution authorization.

## Publish and configure

1. Review and apply `llm-d-infra-1525.patch` against infra commit
   `c4392a2e74bb255c54803147839fb1f2efea2909`. The existing nightly benchmark
   steps are unchanged. The default keeps all existing jobs on their old
   path. The explicit opt-in runs the separate research job.
2. In the llm-d manual caller, replace the deliberately inactive all-zero
   reusable ref with the reviewed immutable infra commit. The reviewed llm-d
   commit must contain the two new Actions files and the three already
   prepared P/D overlay files. The separate benchmark commit must contain the
   two diagnostic scenario/spec files. The candidate checks both exact
   checkout identities and their reviewed base ancestry.
3. Configure protected GitHub environment `research-1525-cks` in llm-d.
   Require maintainers to approve jobs and restrict environment access to the
   trusted ref. Set environment variables:
   - `ISSUE_1525_LLMD_SHA` and `ISSUE_1525_BENCHMARK_SHA`
   - `ISSUE_1525_CKS_SERVER` and `ISSUE_1525_CKS_NAMESPACE_UID`
   - `ISSUE_1525_ROUTER_CHART_VERSION` and `ISSUE_1525_ROUTER_CHART_SHA256`
     (the SHA-256 of the chart archive pulled from the fixed official OCI chart)
   - `ISSUE_1525_IMAGE_DIGESTS_JSON`, a mapping from every exact rendered
     image string to the approved immutable registry image reference
   - `ISSUE_1525_ARTIFACTS_APPROVED=true` after reviewing the visibility
     of synthetic request receipts, GPU identifiers, and bounded runtime logs
   - Secret `ISSUE_1525_CKS_KUBECONFIG_B64`, a research-scoped CKS credential
4. The approved namespace is `wide-ep-1525-nixl-smoke`. It must already
   exist with label `research.llm-d.ai/issue=1525`, the configured UID, the
   existing InferencePool CRD and the HF secret referenced by the guide.
   Provide namespace-scoped create/read/watch/delete plus Pod exec/log/
   port-forward, and read access to that one Namespace object. Confirm two
   schedulable GPU and RDMA allocations, model access, registry access and
   the allowed physical path. The workflow creates no namespace or CRD.
5. After separate authorization, a maintainer dispatches the published
   manual workflow. No arbitrary runtime dispatch inputs exist.

## Runtime contract

The candidate uses the existing benchmark RenderSpecification/RenderPlans,
the existing guide Helm and Kustomize resources, and the existing CKS
runner/credential pattern. This protected lane uses a single saved render
for server dry-run and creation. Its hash and ownership bound teardown.
The generic benchmark standup is avoided here because the pinned guide
executor applies cluster-scoped CRD prerequisites and the nightly workflow
does an unconditional pre-cleanup. The research lane sends one request.
It does not run a load generator or an additional automatic inference smoke
that would contaminate the fresh decoder metrics window.

A successful job requires both GPUs to be identified, the same serving
incarnations before and after the request, a normal terminal completion
through the router/sidecar, a source-backed P/D request join, positive
completed NIXL transfer count/bytes and unchanged failure counters.
NIXL records those counters after DONE. This does not identify the actual
UCX sub-transport unless retained logs support it. Teardown verifies that
run-owned Pods and rendered resource identities no longer exist.

## Local receipts

- `STATIC_CHECKS.log` records lint, exact source revisions and patch check.
- `OFFLINE_TESTS.log` records seven passing checks, including mocked
  lifecycle and negative controls. The earlier fixture error is retained.
- `MODELSERVER_RENDERED.yaml` is byte-identical to the reviewed two-GPU
  Kustomize render.
- `ROUTER_FIXTURE_RENDERED.yaml` uses the local source chart at
  `3ee50d490cd99a5c7c1046b2171f4602e4c133b2`.
  `COMBINED_FIXTURE_NOT_DEPLOYABLE.yaml` uses synthetic image digests.
- Full benchmark RenderPlans is blocked locally by Python 3.13.5 vs the
  benchmark minimum 3.14. The previous scratch 3.14 installation is absent.
  The workflow is configured for 3.14.0. No dependency was installed locally.
- The independently reviewed cleanup fix uses foreground propagation and
  verifies no run-owned Pod remains. No cluster or GitHub Actions execution
  was performed.
