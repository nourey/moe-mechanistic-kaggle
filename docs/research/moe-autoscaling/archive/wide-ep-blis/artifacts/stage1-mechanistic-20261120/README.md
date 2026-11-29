# Stage 1 offline analysis and validation evidence

2026-11-20 · **Offline deliverables complete for owner review; physical adequacy untested.**

Start with [the state and transition contract](../../STAGE1_STATE_TRANSITION_CONTRACT.md) and [the two-GPU measurement plan](../../STAGE1_EP2_MEASUREMENT_PLAN.md). Existing canonical documents, preregistration, source code and dependency locks were preserved. No GPU, deployment, collector or serving/runtime behavior was introduced.

## Five concrete outputs

| Approved task | Artifact | Meaning |
|---|---|---|
| Domain / state-input-parameter-output boundary | Canonical state contract, [STATE_MAP.json](STATE_MAP.json) | Deterministic rules first; hidden information and unmeasured variability separate. No mandatory stochastic model. |
| Real state/transitions to BLIS | STATE_MAP and [SOURCE_RECEIPT.json](SOURCE_RECEIPT.json) | 13 prioritized candidates with roles, redundancy, source availability, BLIS coverage and omission risks. Selected source inspection only. |
| Observation / identity / alignment | [episode.schema.json](episode.schema.json), [synthetic examples](SYNTHETIC_EXAMPLES.json) | Explicit namespaces, actor incarnation, input/domain hashes, local sequence, source phase, clock and causal links. Does not authenticate producers. |
| Multidimensional comparison | [validate_stage1.py](validate_stage1.py), [run_offline_checks.py](run_offline_checks.py) | Bounded semantic checks plus separate timing/coverage. Full time-integrated/interval/statistical trajectory analysis is a protocol, not implemented here. |
| Minimal physical specification | Measurement plan, [run template](two-gpu-run-manifest.template.json), [argument template](launch-arguments.template.json) | One actual EP2 group; exact pinned multi-port supervisor reuse. Templates remain blocked/unreleased, no execution. |

## Actual offline verification

Final suite: **44 synthetic assertion cases PASS, 0 FAIL**. Earlier retained suites were 39/39 and 43/43 before additional correspondence/release checks. These are artifact checks, not vLLM/BLIS production test functions, native EngineCore tests or GPU evidence.

The controls detect wrong immutable request ownership, wrong per-request KV allocation at the same total, different allocation decisions, wrong positive grants, impossible allocation, changed incarnation, duplicate blocks, cleanup leaks, causal cycles/order mistakes and premature future-effective snapshots. Positive controls permit block-ID renaming, independent local sequence namespaces, finite-horizon pending work and incomparable cross-clock numeric times. Unknown joins/frontiers/operands remain partial; different input/domain hashes are incomparable rather than diagnosed as a model defect.

**Concrete ownership counterexample:** at the same r0 anchor, reference has `a:2 blocks, b:1 block`; candidate has `a:1, b:2`. Both report 3 allocated and 1 free, identical request counts and timestamps. Both receipts are individually consistent. Comparison returns `MODELING_FAILURE_IN_OBSERVED_SEMANTICS`, with `WRONG_KV_OWNER_ALLOCATION_DESPITE_TOTAL`. See [the raw CLI result](cli-wrong-owners.stdout). Aggregate equality cannot average this away.

The bounded schema reader uses only standard-library code and the schema keywords present in this file. It is not a general Draft 2020-12 validation library. The schema is JSON-parseable and is checked against the synthetic cases; no third-party validator/dependency was installed. The receipt demonstrator assumes no shared prefixes/P-D/preemption/cancellation/rejection, and covers declared semantic anchors, not the complete physical GPU or client lifecycle. Repeated-release/refcount and general lifecycle parity are not established by it. Original physical receipts and a qualified mapping are needed before real use.

Raw interval/clock units must be retained. Populate normalized effective microseconds only when justified; otherwise null/partial. A claim that a join, input hash or anchor is verified needs its independent producing evidence. Supplying the label alone cannot establish it. Release input checking never emits an authorization or READY state.

## Exact commands and retained results

[COMMAND_RECEIPTS.json](COMMAND_RECEIPTS.json) records executable, Python/platform, arguments, environment overrides, exit codes and separate full stdout/stderr. No dependency installation or GPU command occurred.

From this directory:

```text
python3 -B run_offline_checks.py
python3 -B validate_stage1.py check example-synthetic-reference.json
python3 -B validate_stage1.py compare example-synthetic-reference.json example-same-total-wrong-owners.json
python3 -B validate_stage1.py release two-gpu-run-manifest.template.json
```

Expected CLI exits are respectively 0, 0, 1 (deliberate wrong-owner counterexample) and 2 (missing physical inputs). Exit 0 never means physical or numeric accuracy accepted. The fixture runner writes its synthetic results in this artifact directory; use a copy for future reruns to preserve this checkpoint. [VALIDATION_RESULTS.json](VALIDATION_RESULTS.json) retains the final full result vector. `checks-01/02/03.stdout` and `.stderr` retain all executed suite outputs; initial result JSON snapshots are also kept.

The first schema-authoring command had a Python dictionary syntax error before writing the schema. [FAILED_ATTEMPTS.json](FAILED_ATTEMPTS.json) records it and its correction. It was an artifact-authoring failure, not a runtime/GPU experiment. No source assertion or serving behavior was weakened to obtain a pass.

## Physical blockers and deferred work

The run template reports BLOCKED. Owner/operator must supply approved hardware/access/budget, immutable runnable image/build/runtime pins, complete model storage/checksums, bounded workload/settings/cleanup inputs and named execution/G0 disposition. Actual device IDs, port-to-core identity and usable KV are qualification outputs produced after authorized allocation/startup, not circular pre-approval requirements.

Missing full scheduler/allocator receipts block only the respective Level B decision/ownership claim. They do not prevent a separately authorized Level A native inference/EP observation. P/D/NIXL, Real E1 readiness, complete-group admission and six-GPU resources are not requirements for this one-group component diagnostic.

The existing six-GPU M1-007-before-C prerequisite is unchanged. Owner resolution is required before proposed Stage 3 component calibration. No fitting, holdout scoring, threshold selection or new data partition occurred. M1-002 stays IN_PROGRESS and G0 NOT_ACCEPTED.

[Scope and source audit](AUDIT.json) checks before/after repository identities, pre-existing dirty source files, locks and old canonical documents. [Inventory](INVENTORY.json) and [SHA-256 receipt](SHA256SUMS) preserve the new payload. The old research-continuity checkpoint remains intact. Research documents are still untracked in Git; no commit, push or off-machine backup is implied.
