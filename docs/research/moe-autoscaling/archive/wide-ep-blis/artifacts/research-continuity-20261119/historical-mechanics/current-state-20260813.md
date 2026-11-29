# WVA #1525 — Current State

Updated: 2026-08-13

## COMPLETED

- Broad discovery, both decision challenges, maintainer alignment, and explicit user approval of D1–D15.
- The bounded WVA-owned implementation, limited to one specification, one scenario, and one values file.
- CPU-only Kind runtime validation, reproducibility correction, brand-new clean replay, and narrow read-only re-review.
- Final implementation status: `IMPLEMENTATION_COMPLETE`.
- Final review status: `APPROVE_IMPLEMENTATION`.
- PR #1530 opened.
- Maintainer-facing findings posted to issue #1525.

## PROVEN

- Manual LWS whole-group mechanics:

  ```text
  1 group / 2 Ready pods
  → 2 groups / 4 Ready pods
  → 1 group / 2 Ready pods
  ```

- Preferred full path without scalar fallback:

  ```text
  WVA
  → exact Prometheus wva_desired_replicas = 2
  → KEDA
  → generated HPA targeting leaderworkerset.x-k8s.io/v1
  → raw LWS /scale spec/status = 2/2
  → 2 complete Ready groups / 4 Ready pods
  ```

- Approved mechanics contract: `AverageValue`, threshold `1`, min/max `1–2`.
- Final clean replay: `REPRODUCIBILITY_REPLAY_PASSED` with no undocumented intervention.
- The contributor considers the #1525 **Scale mechanics** item complete based on this evidence.

## NOT PROVEN / DEFERRED

- Production Wide-EP signal selection and real signal semantics.
- Real accelerator and group cold-start behavior.
- Signal relief under real load and latency calibration.
- Production thresholds, cooldowns, or hysteresis.
- Prefill, decode, or joint P/D scaling policy.
- DP-rank to group normalization and nil-`leaderTemplate` GPU accounting follow-ups.
- RDMA/topology qualification, DisaggregatedSet, nightly CI, and guide promotion.
- Whether the production topology should use continuous autoscaling, right-sizing, or scale-to-zero.

No production autoscaling policy has been selected.

## CURRENT GITHUB STATE

Issue #1525:

```text
state:                  OPEN
Scale mechanics:        contributor considers COMPLETE
issue-body checkbox:    UNCHECKED
findings comment:       POSTED
```

Findings comment:

```text
https://github.com/llm-d/llm-d-workload-variant-autoscaler/issues/1525#issuecomment-5278921154
```

The contributor cannot edit the issue body; the maintainer retains the final Scale mechanics checklist update. `Signal`, `Cold start`, `Calibrate`, and `Decide` remain open.

PR #1530:

```text
state:    OPEN, non-draft
title:    benchmark: add Wide-EP LWS scale-mechanics scenario
head:     nourey:test/wide-ep-lws-scale-mechanics
base:     llm-d:main
commit:   00ab8ff740aedef546031d86051ccbf68192afbf
```

Exact PR implementation surface:

```text
benchmark/config/specification/wide-ep-lws-scale-mechanics.yaml.j2
benchmark/config/scenarios/wide-ep-lws-scale-mechanics.yaml
benchmark/config/templates/values/wide-ep-lws-scale-mechanics-values.yaml
```

## NEXT DECISION GATE

1. Maintainer review of PR #1530.
2. Maintainer decision on updating the issue-body **Scale mechanics** checkbox.
3. Explicitly scope the next exploration phase for the remaining `Signal`, `Cold start`, `Calibrate`, and `Decide` questions before selecting or implementing any production policy.

## AUTHORITATIVE RECORDS

- `RECORDS_INDEX.md` — canonical namespace, precedence, and historical old-to-new mapping.
- `PR1530_DECISIONS.md` — approved D1–D15 and immutable PR #1530 decision boundary.
- `PR1530_IMPLEMENTATION_BRIEF.md` — historical PR #1530 implementation authorization and completion record.
- `PR1530_IMPLEMENTATION_RESULT.md` — final PR #1530 implementation and runtime result.
- `PR1530_REVIEW_RESULT.md` — PR #1530 review history and final `APPROVE_IMPLEMENTATION` verdict.
- `WORKING_NOTEBOOK.md` — chronological project history; later dated sections supersede stale historical checkpoints.
- `PR1530_runtime-evidence-20260812/` — original PR #1530 mechanics proof.
- `PR1530_reproducibility-evidence-20260813/` — final PR #1530 clean replay and integrity evidence.
