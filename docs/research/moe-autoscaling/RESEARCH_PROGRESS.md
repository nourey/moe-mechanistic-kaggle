# Research progress

Checkpoint: 2026-11-29. Documentation/preservation only; no experiments rerun.

| Area | Actual status |
|---|---|
| Earlier native/host CPU mechanics | Bounded accepted results retained; full fidelity not established |
| Hosted six-engine E0/E1 | CPU fixture PASS; 8/8 both arms, D2 dispatch 0 vs 4; synthetic readiness/time |
| Broad CPU regression | PARTIAL: 577 PASS / 1 FAIL / 2 SKIP; baseline failure and in-flight warnings retained |
| Real bootstrap/control | Controlled CPU E0/NO_CHANGE; production ENABLE_D2 refused LIVE_READINESS_UNAVAILABLE |
| EngineCore producer | Native ARM64 CPU 20/20 + separate ZeroMQ probe; physical serving/restart not established |
| Kaggle small-model NIXL | E-M1-016 bounded functional PASS; physical UCX payload transport unresolved |
| OLMoE T4x2 FP16 DP2/EP2 | Physical functional, owner/remote contribution, routing and load evidence retained |
| maxseq4/8 | Matched collection PASS; guard/waiting changes, no uniform performance dominance |
| Four-GPU capacity harness | Implemented and CPU-checked; only B two-GPU smoke physically observed |
| Qwen3-30B/4-GPU overlay | Offline candidate/render validation, not physical EP2/P-D qualification |
| Next FP8/six H100 | Owner-selected target; no physical load/qualification or E0 implementation |
| Natural Next reference and E0-A/B | Detailed proposals; runtime/feature freeze and physical verification open |
| Predictive signal/SLO benefit | Undiscovered/unvalidated; no frozen approved thresholds/controller |
| BLIS | Historical method and evidence retained; not part of active plan |
| Milestones/approval | M1-002 IN_PROGRESS; M1-007 physical Q unexecuted; G0 NOT_ACCEPTED |

## Next bounded action

Review/freeze the [reference configuration](DEPLOYMENT_CONFIGURATION.md) and its
remaining model/image/backend/feature inputs. Then separately authorize a small
Next-native qualification/observer increment that preserves graph/DBO/EPLB
semantics. Do not start by rebuilding a generic collector or rerunning old OLMoE
qualification. See [open questions](OPEN_QUESTIONS.md).

The existing dirty Qwen migration is not Next readiness: seven tracked Python
files plus six untracked Qwen/test files were present before this task. Their
hashes are in [PREEXISTING_STATE](archive/PREEXISTING_STATE.json). They are excluded
from this documentation commit and must not be treated as accepted implementation.

## Updating this checkpoint

For each result, append the run/attempt, configuration and source identity, artifact
hash/path, observed scope, failed attempts, unknowns, interpretation and next action.
Keep this table synchronized with the evidence and decision registers. A forecast
or approved plan does not change execution status. Do not update archived originals.
