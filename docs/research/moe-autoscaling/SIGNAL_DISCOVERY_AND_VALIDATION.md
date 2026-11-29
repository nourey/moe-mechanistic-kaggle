# Signal discovery and independent validation

## 2026-11-29 H200/OpenShift implementation update

Discovery now uses four-GPU H200 P+D1; later untouched Stage-2 six-resident-GPU E0/E1 tests assess candidate usefulness. Do not select a signal in advance or use held-out D2 outcomes to choose SLOs/thresholds/workloads. Preserve rate/capacity and rank-aware baselines, temporal availability and independent episodes. Placement/runtime changes must be recorded, and no signal superiority is asserted by the implementation.

Current implementation/evidence: [H200 checkpoint](H200_IMPLEMENTATION.md). This dated entry supersedes only conflicting hardware, allocation and execution-status references in the earlier checkpoint below; scientific safeguards and earlier results remain in force. Exact earlier text is preserved in `archive/h200-20261129-before/`.

## Earlier documentation checkpoint — retained history (9c2e8fc)

Status: physical research design; no candidate or threshold selected. No BLIS
calibration is required. Preserve the old calibration/holdout argument as a
principle of data separation, not as a simulator dependency.

## Discovery information and claim

Discovery asks which measured dependencies precede service deficits and whether
they indicate pressure that new decode capacity can relieve. A pressure indicator
is not automatically a D2-benefit predictor: P/transfer/shared-resource limits,
poorly populated batches or old D1 state may remain after admission.

Candidate families are not winners in advance: work-rate/service-rate, queue and
rank pressure, attention/recurrent-state headroom, physical expert work/placement,
batch efficiency and exposed dependencies. Keep correlation, source-supported
physical explanation and prospective usefulness as separate evidence levels.
A simple method winning is a valid result.

## Data partitions

| Partition | Permitted use | Prohibition |
|---|---|---|
| Qualification | Establish actual execution, identity, transfer, instrumentation and safe bounds | Not hidden performance fitting or an untouched validation set |
| E0 discovery | Explore mechanisms and a small candidate set; estimate only permitted historical workload quantities | No claims of independent generalization from reused data |
| Freeze | Seal reference, workload families, candidates, threshold/normalization rule, SLO, margins, decision/horizon and analysis | No result-dependent choice of the most favorable condition |
| Independent intervention evaluation | Compare frozen decisions with physical matched E0/E1 outcomes and baselines | No fitting thresholds, selecting signals or changing margins from treatment outcomes |
| Later cross-architecture/layout | Test the frozen mechanism/signal under declared domain changes | Retuning turns a holdout into adaptation; do not relabel it untouched |

Numeric SLOs, benefit/harm margins, false-alarm/miss budgets and replication/sample
budgets remain owner decisions. A prespecified D1-reference SLO derivation, if
chosen, needs its own reference partition and freeze before evaluation; no arbitrary
threshold is approved in these docs.

## Prospective availability

Every candidate needs an availability ledger: physical event, observation completion,
publication, fetch and decision times plus clock uncertainty/coverage. Existing
post-drain routing arrays are retrospective. Recent routing or output history can
be inputs only after it actually exists and is available. Future routing, remaining
output length and treatment outcomes cannot be smuggled into offered-work estimates.

Generation caps are known policy inputs; realized output lengths are outcomes.
If a rate baseline estimates expected output work, train/freeze that estimate on
permitted prior data and report its uncertainty. An oracle baseline may be a labelled
diagnostic upper bound, never an equally available deployable competitor.

## Fair comparisons

Reuse the existing llm-d work-rate approach and credible queue/capacity/rank-aware
baselines under the same precision, EP/DP topology, local EPLB/DBO/cache policy,
inputs, delay, workload and SLO contract. Compare max/sum/mean aggregation with
correct units; for two fixed ranks sum is twice mean, so do not invent extra
information. Request quantiles are not interchangeable with max-rank quantiles.

Keep pre-intervention state and command semantics equivalent, use the same offered
cohort and retain all failed/missing/censored outcomes. Evaluate earlier useful
warning, missed need, unnecessary admissions, SLO-compliant completions and resource
use within the actual claim. Confidence requires independent runs, not many
correlated token/layer samples from one execution.

## Intervention and transferability

Resident D2 removes startup as a confound but not state carry-in, cache/placement
history, shared-fabric contention or measurement overhead. Report both physical
mediators and total benefit; do not condition away post-intervention changes to
prove a larger benefit. Lower arrival rate is not a substitute intervention.

Next-first discovery followed by Qwen30 validation is reasonable after freezing
rules and configuration-based normalization. Match precision/backend/layout where
possible, then explicitly test additional changes. Architectural relevance is not
experimentally demonstrated generalization.

Historical maintainer feedback and work-rate comparison context are preserved in
[RESEARCH_HANDOFF](archive/wide-ep-blis/RESEARCH_HANDOFF.md). It records the status
known at its date, not an assertion of current upstream state. No GitHub action or
new approval follows from preserving that discussion.
