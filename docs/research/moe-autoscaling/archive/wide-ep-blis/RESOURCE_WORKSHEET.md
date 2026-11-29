# GPU allocation and precision-planning worksheet

**Version:** 0.3.0 · **Date:** 2026-11-01 · **Status:** DRAFT_PENDING_APPROVAL · Protocol: [v0.3.0](PREREGISTRATION.md). No expenditure or execution authorized. All counts, overheads and ceilings below are **proposals/scenarios**, not measured costs or accepted sample sizes.

## Current proposal: core-first staged decisions, no automatic budget release

Recommend core I-D/P as the initial **conditional** scope; I-B/K and I-X remain reserved, unexecuted expansion. Keep three static S families for mechanism coverage unless the owner prospectively changes the domain/claim registry. Core-first is a spending recommendation, not a claim that its positive case is reachable. It does not silently reduce the protocol's37-claim alpha allocation; any narrower core-only claim registry/power plan needs prospective approval and synchronized form migration before outcomes. All current monetary/GPU-hour/server-hour approvals remain **unset**.

| Gate | Allowed evidence if separately approved | Required decision before spending / stop rule |
|---|---|---|
| RQ — Q-FUNCTIONAL only | Real M1-007 residency/EP/remote-KV, gate/exclusion/admission/old binding and collection checks | Exact GPU stack/Q manifest, explicit GPU permission, itemized quote/allocation unit and B_Q plus retry/wall-time limits. Coverage determines pass, not16 runs. No C or performance fitting from Q |
| RC1 — C pilot/search only | One-eligible-D search and sender/component planning under frozen stability/risk rules | RQ pass, separately authorize B_C1 and a bounded event/time/query/repeat schedule. Search failure/unresolved bracket stops this phase; no automatic RC2 |
| RC2 — C reference/main/mechanisms | Fresh reference, six physical cells, identified probes and C-only contrast/variance/precision planning | RC1 produces usable anchors; approve fixed design/parameter-identification and reference precision with B_C2. Record each cell's purpose, required information and cap. No treated capacity outcomes |
| RS — Static holdout | Frozen independent static outcomes for both models | C-only positive-contrast reachability, reference/variance/sample plan and **complete S+core-I affordability** pass; freeze corpus/rate/H/F/n/models/claim registry. Authorize B_S separately; failed/uncertain static gate cannot train/refit on S and continue to old I as fresh |
| RI — Core intervention holdout | I-D/P matched all-resident pairs only | Approved G1/G2a prerequisites, immutable predictions/activation release, explicit RI spending permission and B_I; reserve full follow-up and fixed independent blocks. No outcome-driven extension or substitute cell |

B_C=B_C1+B_C2; B_H=B_S+B_I; separate total bound B_total≥B_Q+B_C+B_H plus explicitly assigned common startup/idle/repeat reservation. Owner supplies **both** billable allocation and monetary/wall-time limits where relevant, not just used-GPU time. Shared costs have one owning stage. Unspent Q budget does not automatically fund extra C, and unspent C does not license more holdout pairs. New quotes, placement, longer F/H or a rejected reachability screen return to the owner **before** the next commitment. No holdout if required n exceeds either statistical or spending caps; do not run12 pairs as a cheap test of significance.

### Why each C count exists — not an adequacy assertion

- **C-search:** D/P/K anchors identify different compute/transfer/cache regimes. The former10-step ladder+4 refinements was a bounded search-depth/cost example, not14 statistically informative points. Use only needed conclusive points from the frozen schedule. Required independent blocks, duration and arrivals follow the approved operational-drift/age/loss decision precision and search-wide false-stable/false-overload budget. Three replicates is an initial pilot costing assumption only; unresolved points need the preapproved escalation or stop, never a favorable bracket label. A C pilot can inform a new fixed confirmation plan before fresh C evidence, with its own declared error spending; Q cannot estimate performance variance.
- **C-reference:** fresh one-D data separate reference estimation from selected search points. The owner-approved g_ref floor/precision and block variance determine the count;12×3anchors is historical scenario arithmetic, not accepted precision. The usefulness fraction/reference mapping are fixed before these data; do not optimize them for a future positive label.
- **Six C-main cells:** D-low identifies unsaturated service costs, D-near batching/DP effects, D-over queue/SLO loss, P-low and P-near prefill/transfer constraints, and KV-pressure reservation/headroom. These are mechanism coverage reasons, not six independent causal tests. Twelve repeats per cell was only a costing placeholder. Allocate fresh repeats from identifiable parameters, per-cell uncertainty and block/reset design, within RC2; reject a redundant cell only via prospective amendment, not because it fitted poorly.
- **Contrast feasibility proxies:** separately enumerate one-D C-D candidate cells at the intended I-D shapes/loads. D-over at1.30mu does not automatically provide a matched control proxy for I-D at1.10mu. Extra cells consume RC2 budget and a preregistered query/selection cap. Apply the protocol's lambda−GP_C headroom and shared-resource sensitivity screen before holdouts. Candidate count is unset pending the finite catalogue; no default extra treated runs.
- **C-MECH:** specify a mechanism/identifiability table, not a blanket20 probes. Candidate contrasts include batch/context changes, serial versus overlapping remote transfer, source-hold pressure/release and D reservation near available-block boundaries; use1/8/16/24/32 concurrency only if it answers a named selected-domain question. Choose repetitions and observation windows for component parameter uncertainty and overhead, not a fixed five-point grid asserted sufficient. No broad factorial sweep without funding/approval.
- **C-CTRL:** zero-inference idle commit/ack identification only if that component is needed; cannot substitute for loaded adoption or expand permission to D2 capacity fitting. Its count/short duration must be justified separately.

No new numeric cap is filled just to close this review. The historical1200/1500 options below can inform a quote, but are superseded as the current allocation proposal by separate RQ/RC/RS/RI decisions. More efficient C designs may cost less; genuine statistical/functional requirements may cost more. This worksheet does not establish a smallest sufficient GPU study.

## Accounting rule and actual duration dependency

Both arms use six GPUs, including excluded resident D2. **Six used GPUs need not equal six billable GPUs.** Freeze the actual rental/allocation unit: full servers, attached GPUs, minimum booking periods, reserved standby capacity and network/storage. An exclusive8-GPU node used by a6-GPU experiment may bill8; three nodes with2 used GPUs each may bill every reserved device on all three nodes. These are billing examples, not verified available hardware or prices. Arms are sequential on the six-device allocation; a pair costs twice a single run, not twelve simultaneously available GPUs. Charge startup, loading, warmup, reset, cooldown, debugging/failures, follow-up, waiting while allocated and repeated qualification. Maintain separate used-device time, reserved/billable-device time and actual server/allocation cost. For GPU-hour accounting sum `billable_reserved_device_count × interval_seconds/3600` over unique intervals; server-only billing uses full quoted server-hours/rate and any minimum period instead of pretending a per-GPU rate. Include provisioning/model download/loading, warmup, reset/cooldown, allocation queue/idle time that is actually billed, failed attempts and clean shutdown. Do not double-charge shared startup as both an interval and per-run overhead. Record unbilled wait as calendar delay, not fabricated GPU cost. Record actual elapsed wall time and billed server-hours separately; do not divide billable GPU-hours by6 when the billable unit is larger. Six-GPU-hour conversions in the historical tables apply only to their exactly-six-device scenario; host/network/storage/client costs are additional.

For each run/cell j:

```text
H_j = approved C-only duration rule; currently P max(300,ceil(200/min_eval_lambda))
F_j >= max request ascertainment horizon + telemetry/clock grace
T_j = W_j + H_j + F_j + charged per-run preparation/reset_seconds
G_single,j = billable_reserved_device_count_j*T_j/3600  (6 only in historical examples)
G_evaluation = sum_S n_j*G_single,j + sum_I 2*n_j*G_single,j
G_total = G_evaluation + G_C_search/ref/main/mech/ctrl + G_Q + G_shared + G_fail/repeat/reserve
```

The factor two is for C/T arms. n_j counts **independent blocks**, not requests, ranks or MC draws. If a block has multiple dependent pairs, price every pair but do not count them all toward n. Real endpoint throughput, final rates, required n, follow-up and initialization are unknown. H300/F120 cannot be asserted for the final study.

## Historical v0.2.0 evaluation costing scenario — not the staged plan

At W120/H300/F120, timed duration540s=9min, cost.9GPU-hours/run. A **scenario** adds10min charged preparation per run, making19min and1.9GPU-hours/run. Reinitialize/drain time may exceed10min; no loading measurement supports it yet.

| Tier/phase | Runs at n12 / n40 | Timed GPU-hours | With10min preparation GPU-hours |
|---|---:|---:|---:|
| Static S-D/P/K | 36 / 120 | 32.4 / 108 | 68.4 / 228 |
| Core I-D/P | 48 / 160 | 43.2 / 144 | 91.2 / 304 |
| Four I-D/P/B/K | 96 / 320 | 86.4 / 288 | 182.4 / 608 |
| Core S+I | 84 / 280 | 75.6 / 252 | **159.6 / 532** |
| Expanded S+I | 132 / 440 | 118.8 / 396 | **250.8 / 836** |

These are lower scenario counts at n12, **not** evidence of adequate precision, an unconditional study minimum, or a guarantee that n40 suffices. Different cells generally have different n_j and durations. I-X, future policy work and new confirmatory reliability claims are excluded; adding them requires a revised registry, budget and freeze before outcomes.

## Historical v0.2.0 pre-holdout placeholder ledger — retained provenance

| Phase | Scenario count | Reason / uncertainty |
|---|---:|---|
| C-SEARCH | 54–126 runs | Three anchors D/P/K; three repetitions per point; successful bracket needs at least2 ladder points plus4 bisections=6, at most10+4=14. Thus3×3×[6,14]. Early no-bracket stop is a failed planning stage, not a cheaper complete study. Search rate/count bounds and stability rule remain unapproved |
| C-REF | 36 runs | Existing proposal12 fresh reference replicates×3 anchors. Reference precision may require a prospective larger plan;12 has no adequacy guarantee |
| C-main | 72 runs | Costing scenario only: six main cells×12 independent repeats for planning/fit. Final useful mechanism/variance identification can need a different design |
| C-MECH | 20 run-equivalents | Explicit placeholder envelope, **not** a coverage-complete probe catalogue; enumerate probes and their durations before authorization |
| C-CTRL | 12 run-equivalents | Zero-inference idle commit/ack costed as full runs conservatively for this scenario, not capacity calibration |
| Q-FUNCTIONAL | 16 run-equivalents | Placeholder cost envelope; all8 P→D paths and failure/epoch checks may be bundled or require more runs. Coverage, not this count, determines qualification. Q excluded from performance planning/fitting |
| Pre-holdout total | 210–282 run-equivalents | At.9/run:189–253.8GPU-hours; at1.9/run:399–535.8GPU-hours. Unknowns can exceed this envelope |

These phases have different actual time requirements: substitute their measured/approved per-phase durations rather than asserting every probe takes19min. GPU-memory sizing and sender functional qualification are future evidence, not supplied by this worksheet. C-REF and inference/main planning use only one eligible D; Q is not used to estimate treatment variance.

## Historical v0.2.0 complete-study ceiling options — not phase approval

Under exactly the preceding counts, minimum durations, overhead and n12/n40 scenarios:

| Scope | Low scenario GPU-hours / six-GPU hours | High scenario GPU-hours / six-GPU hours |
|---|---:|---:|
| Pre-holdout + core S/I | **558.6 / 93.1** | **1067.8 / 177.97** |
| Pre-holdout + expanded S/I | **649.8 / 108.3** | **1371.8 / 228.63** |

This makes clear that12–40 pairs per cell means a substantial multi-day allocation. There is **no known complete-study minimum** until the probe catalogue, startup/idle allocation, SLO horizon and variance planning are closed; these are transparent conditional floors/scenarios. Minimum expenditure before authorization is0. Do not label an unknown total as an affordable experiment.

**Historical unaccepted option, replaced as a spending direction by the stage gates above:** hard pre-holdout ceiling600GPU-hours; core total1200GPU-hours (200 six-GPU hours), with at most600 reserved for static/intervention evaluation; alternatively expanded total1500GPU-hours (250 six-GPU hours), at most900 evaluation. These options round the high scenarios upward to leave64.2 pre-holdout hours and68/64 evaluation hours for explicit startup/repeat/idle allowances. They are engineering resource options, not scientific thresholds or automatically accepted funding. Actual authorization fields remain null. Enforce both phase and total ceilings, n cap, approved repeat count and wall-time limit. Reserve complete follow-up/cleanup before starting another run. Never truncate a possible SLO success just to fit a budget.

With common run cost G, evaluation phase limit B_E and other committed costs B_fixed, equal n must satisfy `n <= floor((B_E-B_fixed)/(G*(3+2*c_I)))`, then round down for balanced order and respect the block cap; c_I=2 core or4 expanded. Prefer the exact unequal-cell sum over this convenience formula. At G1.9, B_E600 core gives floor(600/13.3)=45 before balanced/cap limits, so n40 costs532. Expanded B_E900 gives floor(900/20.9)=43, so n40 costs836. At H600/F120, cost rises to2.4/run and core n40 costs672: the600 evaluation ceiling cannot cover it. Resource limits constrain what is attempted; they do not establish achieved precision.

## Precision and spending decision

Before C freeze the variance mapping, floors/inflation, CI validity assumptions, targets and spending/failed-run rules. After C, list each claim's planned SD, uncertainty assumption, t critical value/alpha family, n_required and all-in cost. Use the largest required n per cell; balance CT/TC. Unknown treatment variance must be represented by a defensible assumption and sensitivity, not called measured. No arbitrary12-pair starting efficacy look is allowed.

As an optimistic sensitivity calculation only, normal critical z=3.269 at .04/37 two-sided allocation with target5u/32 gives n≥28, 110, 438 for assumed SD/u=.25,.50,1.00 respectively (balance even counts upward). Small-sample t requirements are generally larger; composites and other constraints can dominate. These SD ratios are invented planning scenarios, not estimated variability. Even the first scenario does not support12 pairs. The [arithmetic artifact](artifacts/m0-005-final-review-20261031/ARITHMETIC.json) records the calculation; no fitting or GPU execution occurred.

Launch holdouts only when n_required≥the approved inferential minimum, n_required fits every resource/block ceiling and all prediction freezes are ready. Otherwise request a prospective design amendment/new resources before opening outcomes, or stop as precision-unfunded. An observed CI wider than target at the fixed n yields inconclusive results, never post-hoc extension. An invalid-delivery/failed attempt consumes budget and remains in the ledger; replacement rules cannot create success-based stopping. No unapproved reserved family is spent to rescue a failed claim.

The owner must approve or amend the core-first proposal, independently release RQ/RC1/RC2/RS/RI, close actual server/GPU billing units and phase/total/wall-time/replacement limits, and approve the statistical validity and C-only reachability rules. No final n or real GPU quote is available; calibration-only planning closes it under the frozen rule. The proposed ceiling itself cannot be spent without separate GPU execution authorization.

## Revision provenance

2026-11-01 revision0.3.0 preserves all old numerical scenario tables with historical labels, adds staged decisions/count rationale and corrects used-versus-billable allocation semantics. [Pre-edit snapshot](artifacts/m0-005-revision-20261101/SNAPSHOT.json). No scenario was executed or recomputed as evidence in this revision; no tests/experiments/fitting/GPU work. All new limits and CP-001 remain proposals.
