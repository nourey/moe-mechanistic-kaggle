# Proposed physical experiment protocol

## 2026-11-29 H200/OpenShift implementation update

The owner authorizes local implementation and Git publication only. Current stages: qualify four full H200 P+D1; E0-A controlled discovery; E0-B heterogeneous discovery; freeze candidates/model-free signal rules; independent six-resident-GPU validation/intervention; later scaling latency/controller. Stage-1 requires four rank paths, Stage-2 eight. A reviewed physical qualification and explicit per-run authorization are required before replay; current automatic report cannot issue full mechanistic PASS. No GPU run or numerical SLO/statistical approval follows from CPU tests.

Current implementation/evidence: [H200 checkpoint](H200_IMPLEMENTATION.md). This dated entry supersedes only conflicting hardware, allocation and execution-status references in the earlier checkpoint below; scientific safeguards and earlier results remain in force. Exact earlier text is preserved in `archive/h200-20261129-before/`.

## Earlier documentation checkpoint — retained history (9c2e8fc)

Status: design proposal, not run authorization or an implemented Next harness.
The owner-approved model/topology and unresolved runtime choices are separated in
[DECISION_LOG](DECISION_LOG.md). No RPS/SLO/benefit/statistical threshold is approved here.

## Stages and names

1. Native Next reference qualification and measurement integrity.
2. **E0-A:** controlled Stage-1 P+D1 discovery (updated by the H200 owner decision; no D2).
3. **E0-B:** heterogeneous natural-serving discovery, same Stage-1 topology.
4. At most a small number of observation-driven mechanism follow-ups.
5. Freeze candidates/threshold derivation and evaluate independent resident E0/E1.
6. Later startup/drain/cost/controller integration.

E0-A/B label workload families, not control/treatment and not OLMoE's DP-owner A/B.
Q/C/S/I labels in archived BLIS preregistration retain their historical meanings;
this physical program does not start BLIS C/S or claim their acceptance.

## Qualification before discovery

Require actual four-GPU Stage-1 / six-GPU Stage-2 identities, independent two-rank EP membership, intended
Next dtype/model files, effective runner/kernel/feature config, real model forward,
attention plus GDN state transfer and correct decode continuation. Verify all
required P-to-D rank paths individually where forcing/observation is supported;
group-level success cannot fabricate four/eight path PASS.

Record router-facing versus underlying serving ports, request/engine/transfer joins,
payload/byte/error evidence and expected trailing-token behavior. Core responsiveness,
PodReady or a configured NIXL connector is insufficient. The earlier CPU producer,
Kaggle small-model READ and OLMoE EP2 result do not replace this stage.

For each selected optimization, require a load/behavior witness. If DBO/EPLB/graph
does not activate, distinguish unsupported configuration from insufficient workload
excitation. Missing detailed observability can limit a mechanism claim without
preventing a clearly scoped functional qualification result.

## E0-A/B collection

Use [BOTTLENECK_GENERATION](BOTTLENECK_GENERATION.md). Freeze workload bytes,
tokenizer/prompt IDs, generation policy, trace hash, binding rule, initial/prehistory,
warmup, follow-up horizon, safety budget and repetition order before the comparison.
No retrospective capacity re-estimate changes a replay schedule.

Preserve each planned offer and actual send; P/D native acceptances; transfer and
readiness; grants, in-flight/executed/applied progress; client chunks/tokens/errors;
terminal state; request-associated block/state release and drain/cleanup. Failed,
cancelled, missing and censored requests remain accounted for. Natural stopping
can differ across batch conditions; report the realized workload, not oracle inputs.

Separate lightweight performance runs from bounded diagnostics without silently
changing runtime semantics. Independent episodes/repetitions are the replicate unit;
tokens, layers and successive requests within one run are not independent trials.
Use fresh declared standup/prehistory across independent runs while all groups stay
resident throughout each matched arm. Do not reload D2 at the treatment instant.

## Later resident-D2 validation

Control executes the same command path with NO_CHANGE; treatment enables a complete,
fresh, qualified D2 group through the accepted authority, not an ad hoc alternate
policy. New request captures get the committed epoch; old captured requests retain
their original epoch/destination. Independent P/D cursors continue. Real readiness,
final-role completeness and command/binding receipts must be physically qualified;
Hosted synthetic evidence is not enough.

Replay the same offered workload and P configuration, same resident hardware and
runtime policy, and a declared activation rule/decision horizon. Retain initial
placement/cache/state history, shared-resource activity and timing differences;
same seed does not guarantee identical internal execution. Do not migrate old KV/
GDN state or silently redistribute already selected requests.

## Outcomes and acceptance

Structural integrity is a hard gate: actual owners, no duplicate/orphan population,
valid request/state joins, correct phase boundaries and complete terminal accounting.
Resource ownership must use actual allocator semantics, including cached/free/fenced
states; aggregate HBM allocation need not return to zero.

Functional success and scientifically interpretable collection are not performance
superiority. Report queue/progress/state trajectories, latency distributions and
coverage separately. Goodput requires frozen valid-completion, TTFT/TPOT and any
other approved SLO conditions, eligibility denominator, deadline/follow-up and token
timing semantics. Undefined thresholds yield UNDEFINED, not zero goodput. Chunked
frontend output may leave exact token timing UNKNOWN; do not fabricate TPOT.

Preserve sources/config, exact commands/exit codes/stdout/stderr, environment/GPU/
transport evidence, raw records, publication/clock receipts, observer coverage,
failed attempts, integrity manifest and ZIP checksum. No model weights or secrets.
Stop on identity/accounting drift, unsupported essential joins, rank failure,
transfer fault/fallback, unsafe resources, invalid offered trace or failed cleanup.
Insufficient excitation, null benefit and adverse benefit are valid results.
