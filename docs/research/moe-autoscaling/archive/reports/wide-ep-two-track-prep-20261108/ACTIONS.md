# First llm-d Actions diagnostic · local candidate

Keep the CKS P/D workflow and shared llm-d-infra runner/auth/cleanup logic.
The diagnostic changes only the serving geometry and model. Reuse the P/D
guide's always-disaggregate router profile and nixlv2 sidecar. Use an
independent, manually triggered research job and isolated namespace. Keep
the existing nightly schedules and shared namespaces untouched.

New local files:
- llm-d: guides/pd-disaggregation/modelserver/gpu/vllm/research-nixl-2gpu/
  {kustomization.yaml,patch-prefill.yaml,patch-decode.yaml}
- llm-d-benchmark: config/scenarios/research/nixl-pd-2gpu.yaml
- llm-d-benchmark: config/specification/research/nixl-pd-2gpu.yaml.j2

The component is composed with the CKS P/D guide overlay. It is not a
standalone Kustomize target. A future reviewed wrapper must point
`kustomize.repoPath` at the reviewed llm-d checkout and use the absolute
component path as `kustomize.overlayPath` when enabling standup. The current
scenario leaves deployment disabled. The rendered deployments have
unresolved images and scheduling gates. The scenario namespace is a
proposed isolated name, pending owner approval.

The existing public CKS P/D wrapper does not expose a custom overlay/ref
input. A future approved manual research variant must use fixed values and
ensure that Kustomize preflight, model detection, standup and teardown all
resolve the same path and pinned repo pair. Reuse the existing
`workflow_call` where it can consume that pair. A narrow research-only
ref/path override is required if the reusable workflow's guide-path
derivation or default-branch checkout would select stock inputs. Do not
pass arbitrary URLs or shell expressions. No workflow file is included
in this local change.

Before launch the maintainer must provide: accepted provider/node/NIC
placement and isolated namespace/cleanup scope, immutable vLLM 0.31,
router/sidecar and benchmark image provenance, gateway/chart/CRD pins,
model/cache access, authorized request/metric/log collection and a separate
execution approval. Verify the two one-GPU requests and the inherited
RDMA resources are actually schedulable. If approved provider differs from
CKS, review its resource and network patch before substituting it.

Run one isolated streaming or non-streaming inference through real
EPP/sidecar with P and D destinations recorded. Preserve GPU UUID, GPU
model/HBM, images/effective configuration, P transfer metadata, D READ
start and completed-byte/transfer deltas, failures, and terminal result.
Without a join and a fresh isolated metrics window, return PARTIAL.
An authorized two-GPU slot is useful when it is available earlier or when
P/D transport debugging would consume an expensive four-GPU slot. It need
not delay a four-GPU run whose infrastructure and transport evidence are
already ready. Keep all diagnostic and qualification data outside fitting
and evaluation partitions.
