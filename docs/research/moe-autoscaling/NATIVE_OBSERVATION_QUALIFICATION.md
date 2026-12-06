# Native Next observation increment — 2026-11-30

**IMPLEMENTED / CPU-CHECKED, PHYSICALLY UNQUALIFIED.** This supplements the
`eb1952f` H200 checkpoint. It does not authorize cluster access, image building,
GPU work, E0 discovery, production D2 admission or an SLO decision.

The reference remains the pinned Next FP8 checkpoint, V1, P HT and decode
LL/DeepGEMM/DBO, EPLB, APC, async scheduling and native supported graph/shared
behavior. No AuxOutputConfig guard, kernel/backend selection, native scheduling
decision or native synchronization policy is bypassed. Speculation is not enabled.

## Implementation and evidence boundary

| Physical relationship | Implemented producer / artifact | Remaining physical check |
|---|---|---|
| Request → submission → token → ubatch | Optional transported SchedulerOutput observation ID; actual V1 InputBatch order/counts and CPU frontiers; actual device positions; exact native token slices, including a split request | Multiple real requests on both DP owners; async frontier reconciliation, padding and empty-owner/dummy participation |
| Layer logical routing | Standalone RoutedExpertsCapturer before EPLB remapping, separate fixed-address buffers for two ubatches | Fresh device writes during native eager/piecewise/FULL replay as actually selected; no public return-routed-experts flag |
| Effective placement | Physical routed IDs, same-forward logical-to-physical/replica map and physical-slot-to-local-weight-row map | Correct physical shard and native executed local work; mapping correspondence alone is not execution proof |
| EPLB transition | Native CPU proposal, existing-copy-ready boundary, effective adoption enqueue and event-completed map snapshot | Excite a real change, match effective execution maps; EPLB layer index is not silently equated with HF layer ID |
| FP8 real/padded work | Native DeepGemm M_sum/alignment/N/K, LL capacity/expected_m, native GPU expert token masks | Mask semantics, padded allocation versus actually executed tiles and real/dummy contributions; LL capacity is not measured work |
| Shared experts | Native MLP device visit and native overlap-order code; no forced overlap | Native kernel/stream execution and overlap interval; fused shared work remains unseparated |
| Dispatch/combine → progress | Actual selected prepare/finalize operation and callback ownership, originating versus executing ubatch, native graph lifecycle, query-gated device snapshot | Profiler/native stream dependency correspondence; host callback return is not GPU completion or critical-path delay |
| FA/GDN state → transfer → use | Typed cache-group layout, per-request block groups/allocation inputs, Mamba copy plan before bias reset, GPU non-spec indices/permutation/query starts, selected GDN core path; each NIXL normal/mixed READ handle, state, telemetry, actual release; publication and scheduler consumption | Correct FA+GDN regions transferred and consumed, no full-prompt recompute, correct continuation; some fused GDN branches have incomplete row attribution |
| Native progress → release → client | Scheduler grant/application, request block release, client terminal ledger; worker return remains separate | Correlate exact IDs across frontend/child/worker, terminal population and cache retention/fences; no backdated token commitment |

`h200_research/native_capture.py` owns the bounded device tape;
`native_lifecycle.py` observes existing callbacks; `native_mixins.py` attaches them
to the existing scheduler/worker. The native source delta is isolated in
`deploy/openshift/h200/image/patches/native-observation.patch`, with original and
patched hashes for **11 exact pinned files** in the neighboring manifest.
The separate local vLLM checkout and its accepted seven-file Core producer patch
are untouched. This image patch does not silently include that separate producer.

## Identity, time and coverage contract

Configuration (model/shards/cache specs), persistent request/cache state,
transitions and retrospective device samples stay separate. The join key is the
transported scheduler-observer-incarnation + schedule sequence, then actual row,
request ID, position, layer and native ubatch. This observer UUID identifies an
observer, **not an EngineCore attestation**. Preserve Pod UID, group, DP/EP rank,
GPU UUID, image/config hashes and exact endpoint independently.

Worker frame sequence and graph generation are process-local. They are not a
cross-rank collective ID, EPP discovery generation or eligibility epoch. Do not
join two ranks solely by matching frame numbers, token counts or nearby clocks.
Remote contribution needs the selected backend's actual collective/dependency
evidence. A frame completed on the caller stream plus its D2H copy is not a global
device barrier and does not establish every comm/shared stream's completion.

Fixed buffers are installed before graph construction. Device generation stamps
distinguish a fresh replay from old buffer contents even when routing values are
identical. Capture-only records never count as request execution. Missing writes,
unvisited maps and unsupported GDN attribution remain UNKNOWN/null, not zero work.
CPU optimistic frontiers and actual device positions are both retained; differences
require async reconciliation rather than fabricated agreement.

Predeclare `start_forward`, `max_frames` and `sample_rows`; the example's 1/8/32
and 512 MiB are operational proposals, not validated optimal budgets. Token-window
sampling is the first declared rows per ubatch, not selected by outcome. Graph
capture writes remain installed outside the export window: bounded export does
**not** imply zero ongoing observation cost. Tensor staging and all snapshot/slot-
map clones are budgeted before snapshot allocation. Pinned-host copies run on a
dependent observation stream; export queries its event and reads only CPU tensors.
There is no added per-layer/global synchronize or export-time `.cpu()`. CUDA
allocator/event bookkeeping, pinned allocation, writer/JSON cost and compiler
effects still need measurement. Event slots are never reused during the window.

## Exact qualification sequence (not executed)

First obtain the site inputs and approved four-H200 allocation described in
[the deployment runbook](../../../deploy/openshift/h200/README.md). Build the
sealed context with [BUILDING.md](../../../deploy/openshift/h200/image/BUILDING.md),
record the derived digest/SBOM/UCX build, and verify actual imports. Enter the exact
native patch hash from its manifest in `build.native_patch_sha256`; installed
source mismatches fail before model loading. No latest-package repair is allowed.

1. **Q0 functional:** preserve the existing runtime probe and four exact P→D rank
   pair tests plus the separate Gateway/sidecar test. Require four physical UUIDs,
   model/dtype/shards, actual expert kernels, completed READ bytes/error deltas,
   FA+GDN continuation and no full-prompt fallback. HTTP200 alone cannot pass Q0.
2. **Q1 attribution:** use a tiny predeclared multi-request calendar. Require all
   grants → InputBatch → real/padded slices → actual GPU positions → application
   and terminal/release joins. Include both owners and a native empty-owner case.
   Wrong identity invalidates the observation even if aggregate totals match.
3. **Q2 graphs/DBO:** retain native thresholds and modes. Require two ubatches when
   naturally excited, per-lane map/write stamps and actual capture/replay IDs.
   Repeated replay must have fresh stamps. A bounded window that never excites DBO
   or a supported graph mode yields INSUFFICIENT_EXCITATION, not a PASS or a reason
   to disable/force features. CPU stale-stamp negative controls already exist.
4. **Q3 expert/dependencies:** selected sampled rows must map logical→physical→
   local shard. In an administrator-approved bounded Nsight/CUPTI window, inspect
   native FP8 GEMMs, dispatch/combine and owner-progress dependencies on both ranks.
   Record actual masks/layout, shared-order branch and real versus padding/dummy
   coverage. Do not infer actual tile work or remote causality from kernel counts.
   Do not require per-kernel timing attribution for every individual request.
5. **Q4 EPLB/hybrid:** use the same regime to obtain an actual placement change
   and its copy/adoption completion. Retain the full NIXL handle set, including
   mixed HOST/DEVICE transfers if selected; one DONE handle is not request DONE.
   Join successful publication, scheduler readiness consumption, GDN/attention
   state and later application. No change/branch in the bounded window remains
   unqualified; do not shorten EPLB native windows to manufacture excitation.
6. **Q5 observer check:** compare independent matched `reference`/`diagnostic`
   episodes with identical trace, config, memory budget and source. Reference
   allocates the same fixed capture buffers but omits routing/device callbacks;
   basic terminal/native and some lifecycle observation remain. Record actual
   batch/graph/EPLB/cache state as well as timings. It is a reduced-observer
   comparison, not pristine observer-free execution. Numeric acceptable perturbation
   is an owner choice; none is invented here. Do not use this data for signal fitting.

After explicit authorization, examples of existing commands are:

```bash
# Tiny operational calendar only; this is not a saturation or E0 experiment.
python -m h200_research freeze --corpus corpus.json --mode E0-A --rates 1 --seconds 4 --max-requests 4 --output q-trace.json
python -m h200_research qualify-observation --config config.json --trace q-trace.json --authorization q-observation-authorization.json --output evidence/q-observation
```

After the [private rank flush](#flush-private-rank-observation-evidence), collect,
check and package the NIXL/Gateway run with these existing commands:

```bash
python -m h200_research collect --config config.json --output evidence/native-collection
python -m h200_research check-native-capture --frames NATIVE_FRAME_JSON_FILES --native NATIVE_JSONL_FILES --output evidence/native-check.json
python -m h200_research pack --root evidence
```

The authorization scope is `native-observation-qualification`, binding run/config,
owner approval and expiry. CLI enforces at most 128 offers / 120 scheduled seconds;
existing request timeouts and follow-up still apply. This is not a way to bypass
the separate FULL_PASS/`E0` gate.

### Flush private rank observation evidence

After bounded native drain and before copying `/evidence` or deleting a Pod,
run this on the operator host for **each** private underlying rank listener.
Set `RANK_VLLM_URL` to its base address and `FLUSH_RECEIPT_PATH` to a new file
in the evidence directory. Set `MOE_RESEARCH_CONTROL_TOKEN` through the approved
secret path and keep it out of logs and shell history.

```bash
python - <<'PY'
import json, os, urllib.request
request = urllib.request.Request(os.environ['RANK_VLLM_URL'].rstrip('/') + '/research/observations/flush',
    data=b'{}', method='POST', headers={'Content-Type':'application/json',
    'Authorization':'Bearer ' + os.environ['MOE_RESEARCH_CONTROL_TOKEN']})
opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))
with opener.open(request, timeout=35) as response:
    receipt = json.load(response)
with open(os.environ['FLUSH_RECEIPT_PATH'], 'x') as output:
    json.dump(receipt, output, indent=2)
PY
```

For D, use private **8200/8201** vLLM listeners behind the chosen host forwards.
P uses direct **8000/8001**. The same flush works with the temporal direct-rank
setup. Use the temporal runbook for its other commands.
Flush is a fixed worker RPC, not Core attestation, arbitrary RPC, or a GPU barrier.
Retain every returned pending/error/drop count; retry only after natural progress,
never label incomplete copies complete. No new collection transport is introduced.

The offline checker returns INVALID or PARTIAL/correspondence findings; it never
manufactures FULL_PASS. Full physical acceptance requires reviewed GPU evidence.
Stop on rank/transfer failure, unsupported actual kernel/capture path, wrong ID,
stale map/write, accounting drift, dropped/error records, unsafe memory or missing
completion. Collect failure logs before cleanup; incomplete observations stay open.

## Remaining gates

- **Offline:** no failing implemented CPU check; optional native binary/image
  presence is still unknown until a trusted Linux build/import receipt exists.
- **H200:** V1 compilation/graph capture with hooks, DBO streams, effective EPLB,
  real FP8/padding/shared work, hybrid transfer/continuation, event correspondence
  and perturbation are unqualified. Physical failures require correction or an
  explicit scoped claim; no hidden eager/backend fallback.
- **OpenShift administrator:** exact nodes/H200 fabric and driver, namespace/SA/SCC,
  model PVC/file hashes, image build/pull registry, CPU/RAM/shm limits, private rank
  access, transport devices/network policy, profiler/DCGM coexistence and allocation.

The previous OLMoE ~300 ms content/routing difference remains causally unresolved.
This increment does not establish D2 benefit, predictive signals or cross-architecture
generalization. M1-002 IN_PROGRESS; M1-007 physical Q unexecuted; G0 NOT_ACCEPTED.
