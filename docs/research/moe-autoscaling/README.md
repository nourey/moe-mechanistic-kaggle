# MoE autoscaling research index

Checkpoint: **2026-11-29**. This is the active research documentation for this
experimental repository. It preserves, and does not rewrite, the earlier llm-d
Wide-EP/BLIS records. No Next/H100 experiment or E0 implementation was executed
by this documentation task.

## Current objective and authority

Discover physical observations that can predict approaching MoE serving pressure
and whether admitting an already-resident complete D2 group preserves a frozen
request-level SLO better than strong simpler signals. Discovery and validation
use physical GPUs; BLIS is outside the active method.

The owner selected Qwen3-Next-80B-A3B-Instruct-FP8 and six H100s, provisionally
80 GB each: P, D1 and D2 are independent TP1/PP1/DP2/EP2 groups. D2 starts
resident and ineligible; old bindings do not migrate. Exact allocation, image,
backend and hybrid-transfer qualification remain open. EPLB/DBO/MTP choices in
the latest assistant design are proposals, not newly accepted owner decisions.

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
