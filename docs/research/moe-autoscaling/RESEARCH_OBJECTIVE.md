# Research objective

## 2026-11-29 H200/OpenShift implementation update

The active method remains physical mechanism discovery and independent physical validation, without BLIS. H200 changes the validity domain, not the question. Four-GPU P+D1 discovery cannot establish D2 benefit; later matched six-resident-GPU intervention is required.

Current implementation/evidence: [H200 checkpoint](H200_IMPLEMENTATION.md). This dated entry supersedes only conflicting hardware, allocation and execution-status references in the earlier checkpoint below; scientific safeguards and earlier results remain in force. Exact earlier text is preserved in `archive/h200-20261129-before/`.

## Earlier documentation checkpoint — retained history (9c2e8fc)

Status: owner-directed physical research; 2026-11-29. See
[decisions](DECISION_LOG.md) and [verified evidence](PRIOR_EXPERIMENTAL_EVIDENCE.md).

## Main question

Which physical observations, available before a decision, identify approaching
MoE serving-capacity limitations and predict whether admitting another complete
decode group will preserve request-level SLO outcomes?

The immediate domain is Next-80B-A3B-Instruct-FP8 on three independent two-rank
EP groups. P and D1 initially serve, D2 is resident but excluded from new decode
bindings. The intervention changes eligibility for new requests, not EP width,
GPU count, existing state ownership or model residency.

The objective is not to maximize instrumentation coverage, fit a performance
curve, prove BLIS useful, or make a control endpoint return HTTP 200. A simple
work-rate/rank-aware baseline may be sufficient; that is a valid research result.

## Physical representation and categories

Retain the compact reasoning `X(t) = (R(t), K(t), F(t))`:

- R: request/attempt identity, actual owner, lifecycle, queues and progress.
- K: request-associated attention/recurrent/conv state, reservations, refs and release.
- F: pending physical work and dependencies from batch/token through routing,
  expert/shared/hybrid execution, communication and result application.

Model geometry, expert placement policy, precision and hardware are configuration.
Actual arrivals and generation policy are inputs. Grants, allocations, mapping
changes and completions are transitions. Queue counts, entropy, occupancy and
latency are observations/derived quantities, not automatically sufficient state.
An outstanding operation or its relevant history may be necessary. No stochastic
transition model is presumed mandatory.

The MoE transformation is request-owned token work -> layer routing/placement ->
distributed expert work plus shared/hybrid work -> synchronization -> owner progress.
Request imbalance and expert work imbalance are different. Count imbalance does
not establish exposed delay. Unknown or unsupported measurements never become zero.

## Claim ladder

1. Correlated observations show what occurred.
2. Identity and execution dependencies support a bounded physical explanation.
3. Independent pre-decision observations test predictive usefulness.
4. Matched resident E0/E1 tests marginal intervention benefit.
5. Later lifecycle experiments test deployable autoscaling, drain and cost.

No rung implies the next. Successful source support or OLMoE qualification does
not qualify Next, DeepEP, hybrid NIXL or H100 behavior.

## Falsification and limits

A signal is unhelpful if it adds no held-out value over simpler methods, arrives
too late, predicts pressure that D2 cannot relieve, or incurs unacceptable
measurement/decision cost. Wrong owner/allocation/event correspondence is a
mechanistic failure even if aggregate throughput agrees. A signal that requires
future output length or future routing is not a prospective autoscaling signal.

No fixed SLO, benefit margin, lead-time budget, operating knee or statistical
budget is approved here. Resident D2 isolates startup latency, not all shared
resource effects. Since allocated GPUs are unchanged, this experiment alone
cannot establish GPU-cost savings or successful real scale-up/scale-down.
