# MoE autoscaling research index

Checkpoint: **2026-11-29**. This is the active research documentation for this
experimental repository. It preserves, and does not rewrite, the earlier llm-d
Wide-EP/BLIS records. No Next/H100 experiment or E0 implementation was executed
by the original documentation task. The subsequent H200 implementation is CPU/static only.

## Current objective and authority

Discover physical observations that can predict approaching MoE serving pressure
and whether admitting an already-resident complete D2 group preserves a frozen
request-level SLO better than strong simpler signals. Discovery and validation
use physical GPUs; BLIS is outside the active method.

The current owner-confirmed infrastructure is H200/OpenShift, four full GPUs per
node. Stage 1 uses P(EP2)+D1(EP2), four GPUs on one node, for E0-A/B/discovery.
Stage 2 uses P/D1/D2 EP2, six requested GPUs across two nodes (possibly eight
reserved), for independent validation/resident-D2 intervention. Primary Next FP8
is retained; BF16/EP2 is a separate unqualified alternative. Local implementation
is authorized; physical execution still requires review/access/approval.

[H200 implementation checkpoint](H200_IMPLEMENTATION.md) ·
[OpenShift commands and blockers](../../../deploy/openshift/h200/README.md).
Missing native route/placement/ubatch joins and physical qualification keep full
E0 release blocked. Previous H100/six-group proposals remain historical.

## Read and maintain

| Document | Purpose |
|---|---|
| [RESEARCH_OBJECTIVE](RESEARCH_OBJECTIVE.md) | Question, causal scope and falsification |
| [DECISION_LOG](DECISION_LOG.md) | Owner choices, proposals and superseded reasoning |
| [PRIOR_EXPERIMENTAL_EVIDENCE](PRIOR_EXPERIMENTAL_EVIDENCE.md) | Bounded physical/CPU findings and exact provenance |
| [OPEN_QUESTIONS](OPEN_QUESTIONS.md) | Unresolved science, engineering and approval inputs |
| [RESEARCH_PROGRESS](RESEARCH_PROGRESS.md) | Actual status and next authorized boundary |
| [RESEARCH_HISTORY](RESEARCH_HISTORY.md) | Evolution from CPU/BLIS through OLMoE to Next |
| [MODEL_SELECTION](MODEL_SELECTION.md) | Architecture, precision, memory and topology trade-offs |
| [DEPLOYMENT_CONFIGURATION](DEPLOYMENT_CONFIGURATION.md) | Proposed natural runtime and compatibility constraints |
| [BOTTLENECK_GENERATION](BOTTLENECK_GENERATION.md) | Controlled pressure and realistic workload design |
| [PHYSICAL_OBSERVATION_MAP](PHYSICAL_OBSERVATION_MAP.md) | Source points, identities, clocks and coverage |
| [NATIVE_OBSERVATION_QUALIFICATION](NATIVE_OBSERVATION_QUALIFICATION.md) | Implemented Next-native producers, explicit gaps and bounded H200 qualification commands |
| [MECHANISM_INTERACTIONS](MECHANISM_INTERACTIONS.md) | Coupled mechanisms and alternative explanations |
| [EXPERIMENT_PROTOCOL](EXPERIMENT_PROTOCOL.md) | Proposed E0-A/E0-B and later resident-D2 intervention |
| [SIGNAL_DISCOVERY_AND_VALIDATION](SIGNAL_DISCOVERY_AND_VALIDATION.md) | Prospective information, freezes and fair baselines |
| [SCALING_LATENCY_AND_INTEGRATION](SCALING_LATENCY_AND_INTEGRATION.md) | Later startup, drain, cost and controller work |
| [archive](archive/README.md) | Original reports/prompts, message projection and manifests |

## Evidence vocabulary

- **PHYSICAL:** retained GPU experiment, only within the audited domain.
- **CPU:** executed native/host/controller fixture; no GPU-serving implication.
- **SOURCE:** static implementation support or restriction, with a source pin.
- **OWNER_DECISION:** explicit user direction; scope and unresolved inputs retained.
- **PROPOSED:** design/configuration not approved or not yet qualified.
- **HYPOTHESIS / UNKNOWN / BLOCKED:** distinct non-success outcomes.
- **SUPERSEDED:** a historical choice replaced for the active direction, not erased.

Detailed sources are retained, not replaced by these synthesis documents. The
[archive coverage audit](archive/PRESERVATION_AUDIT.md) explains API and local-vault
limits. A Git clone alone does not contain ignored raw ZIPs or every external log.
Preservation CRC checks are not reruns of prior scientific verifiers.

Legacy milestone decisions remain scoped: M1-002 IN_PROGRESS, M1-007 physical Q
unexecuted, G0 NOT_ACCEPTED. The old BLIS preregistration and six-GPU pre-calibration
dependency remain historical records; removing BLIS from the active plan does not
silently accept, waive or complete them.
