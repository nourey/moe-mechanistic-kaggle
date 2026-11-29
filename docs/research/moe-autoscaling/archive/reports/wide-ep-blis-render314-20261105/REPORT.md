# Render gap closure

PASS: pinned benchmark full RenderPlans under isolated CPython 3.14.0; no errors or warnings. Repeat render with network/DNS/subprocess audit guards also PASS; all plan files byte-identical. Reused nine overlay assertion groups PASS. Source unchanged. No Kubernetes/Kind/GPU or benchmark workload executed.

Tools: uv 0.13.7, CPython 3.14.0 (standalone 20251120 build), Kustomize 5.8.1. Renderer runtime dependencies: PyYAML 6.0.3, Jinja2 3.1.6, Pydantic 2.14.3; complete transitive versions in PYTHON.json.

The actual research Jinja specification resolves the research scenario. Merged config selects Qwen3-30B-A3B, namespace wide-ep-blis, inference-perf, .31 vLLM image overrides; standalone/modelservice/kustomize/FMA/nok8s deployment paths disabled, gateway externally managed. Explicit --endpoint-url is required for run-only; the pure helper retains its modelservice method-label fallback. No lifecycle execution occurred.

RenderPlans is not the P/D1/D2 deployment renderer. The independently Kustomize-rendered overlay remains authoritative for three one-pod groups, two GPUs each, local DP2/EP2 TP1/PP1, six rank endpoints, isolated loopback rendezvous, P direct 8000/8001, D sidecar 8000/8001 to engines 8200/8201, NIXL sidechannels5600/5601, DeepEP HT and NixlConnector. Source-derived rank checks do not prove real collective or transport behavior.

New findings retained without source edits:

- Prism defaults enabled, produces a Deployment/Service, and its run step is not skipped just because an endpoint is supplied. Decide explicitly whether to disable it before performance measurements.
- Unused modelservice/router Helm outputs still contain installed:true. Do not invoke standup or apply the whole generated directory.
- Unused stock router values have one target port and FailOpen; the explicit overlay has two rank ports and FailClose. No router functionality is claimed.
- Inactive nok8s.vllm retains stock v0.32.0; nok8s is disabled. This is not an active .32 serving override.
- Inherited sanity_random.yaml remains an unapproved workload placeholder.
- RenderPlans produces a stock PodMonitor and download/harness/PVC templates. These are not authoritative request-level research telemetry or a qualification of monitoring overhead.

No suitable offline Kubernetes schema validator is installed. YAML parsing/benchmark schema validation PASS does not establish API-server or pinned CRD validation.

Next CPU/Kind gate still needs separately approved complete-group EPP eligibility/epoch logic, stale/partial membership rejection, immutable per-request binding receipts and unchanged in-flight D1 transfers. Gateway/EPP/sidecar images, CRDs, config/RBAC and experiment invocation must be pinned/reviewed. Candidate scheduling gates and unresolved.invalid images remain deliberate deployment blockers. Hardware, transport compatibility, residency and physical MoE/KV behavior remain GPU qualification work. G0 remains unapproved; M1-002 IN_PROGRESS.
