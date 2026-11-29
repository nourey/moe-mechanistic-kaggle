# Bottleneck generation and recovery

## 2026-11-29 H200/OpenShift implementation update

E0-A/B first run on Stage-1 P+D1, with no D2 allocated. Arrival calendar, content, natural EOS, caps, warmup/prehistory and repetitions remain frozen/declared. Mixed P/D load is not pure-decode capacity. Implemented client hard caps retain unsent/censored offers. Named scheduler branch attribution, expert/GPU dependencies and hybrid state joins remain explicit coverage gaps rather than inferred causes. The same six-resident topology is only required in later Stage-2 matched arms.

Current implementation/evidence: [H200 checkpoint](H200_IMPLEMENTATION.md). This dated entry supersedes only conflicting hardware, allocation and execution-status references in the earlier checkpoint below; scientific safeguards and earlier results remain in force. Exact earlier text is preserved in `archive/h200-20261129-before/`.

## Earlier documentation checkpoint — retained history (9c2e8fc)

Status: revised design proposal; no Next load run. See
[protocol](EXPERIMENT_PROTOCOL.md) and [interactions](MECHANISM_INTERACTIONS.md).

## Physical meaning

Under a fixed declared model/runtime/hardware and workload composition, sustained
accepted work exceeding realized useful progress creates a service deficit. A
finite run can demonstrate that deficit; it cannot alone prove asymptotic queue
instability or the GPU's absolute capacity. High SM usage, KV occupancy, expert
skew or collective duration is not by itself a binding constraint.

Distinguish external demand, scheduler-imposed limits, allocation restrictions,
execution dependencies and user-visible degradation. A SLO violation needs an
owner-approved SLO. Before that, report latency/progress trajectories, not a
fabricated SLO crossing or saturation knee.

## Inputs and resulting state

Control the offered calendar, prompt token material/content, context distribution,
generation policy/caps, prefix reuse/prehistory and deterministic new-binding rule.
Record actual send, gateway/P/D acceptance and realized generation. Active
concurrency, batch composition, actual output length, expert routing, cache hits,
grant decisions and pressure are outcomes. A cap is not the realized output;
generation observed after completion is not prospective information.

Use open-loop arrivals so slower responses do not automatically slow offers. If
the client's safety in-flight/connection bound or pacing is reached, record the
deviation and stop increasing load. Do not silently substitute a closed-loop trace.

## E0-A: controlled discovery

Keep natural optimizations from the qualified reference. Use one fixed token-length
condition and versioned content sequence, fixed generation policy, balanced verified
DP ownership and D2 excluded. Only arrival intensity changes. The earlier 512-input/
256-output-cap example is an operational proposal, not mandatory or representative.
Natural EOS is preferred; forcing full-length output is a separately labelled
synthetic-work intervention and changes the scientific domain.

1. After qualification/declared warmup, run a few bounded increasing open-loop plateaus.
2. Use observed completion/progress and backlog to locate a safe operating bracket;
   a single-request rate is a seed, not maximum capacity.
3. Freeze the calendar, then low -> medium -> first safe deficit -> low -> no arrivals/drain.
4. Repeat independently with the same trace and declared initial/prehistory conditions.

Plateaus must cover relevant request residence and any enabled EPLB adaptation
window. Wall-clock budgets are safety caps, not evidence that a mechanism had time
to react. If no pressure or mapping change occurs within budget, report insufficient
excitation. Do not shorten EPLB windows or raise scheduler limits merely to obtain
the desired visual trajectory.

## E0-B: heterogeneous natural serving

Freeze a mixed trace containing short interactions, longer-context analysis or
summaries, and genuine shared-prefix conversations/documents. Keep natural stopping
and variable output caps; include quiet, transient and sustained arrivals. Record
tokenized lengths, content hashes, sampling and cache prehistory. Without production
traffic evidence this is a defined heterogeneous workload, not a claim of production
representativeness. It complements, not replaces, E0-A's control.

Choose proportions and safe length/rate bounds before outcomes, within measured
runtime memory. Do not create a Cartesian product. A composition change can be
examined at constant offered request rate, but prompt/output changes can alter
several physical demands; count those mediators rather than inventing a pure cause.

## Locate the limiting stage

| Candidate | Supporting observation | Alternative or required extra evidence |
|---|---|---|
| Client/gateway | Actual sends/acceptances lag planned offers | Connection/CPU/queue delay; not server capacity |
| P | P backlog grows and processed prefill cannot feed D | APC hits, batching and transfer preparation alter actual work |
| NIXL | Transfer/deferred age grows before D becomes runnable | Receive consumption/tahsis can lag a completed payload |
| Scheduler | Ready work exists but a named guard prevents grant | Max-active/token policy versus real allocation restriction |
| Hybrid memory | Authoritative allocation refusal/preemption by group | Shared pool percentage alone cannot identify state shortage |
| GPU/EP | Granted ready work fails to progress at incoming rate | Kernel shapes, peer waits, CPU submission, overlap, clocks and shared fabric |

If P or transfer preparation limits first, D1 was not sufficiently excited. If a
configuration guard binds first, report configured capacity; do not call it a
GPU limit. A later separately authorized one-knob test may investigate the guard.

## Recovery and stopping

Observe backlog growth stopping, age distributions draining, grants/batches changing,
state/checkpoint release, expert/collective work, group intervals and client outcomes
by cohort. Pool capacity may remain reserved on GPU after logical release. Pressure
can shift between dependencies while draining. One metric returning to baseline
is not complete recovery. Lowering demand does not reproduce adding D2.

Stop increasing load on integrity/accounting failure, unknown owner, identity drift,
transfer fault/fallback, OOM/rank failure, unsafe resource budget, client pacing
failure or unbounded drain. Preserve incomplete/censored work and cleanup results;
do not drop failures to improve throughput. No numeric safety/SLO threshold is
invented by this documentation checkpoint.
