# Kaggle T4 ×2: Qwen3-Next prefill state restart diagnostic

This experiment checks real FA KV, GDN recurrent and convolution state after
terminating a producer and launching a fresh process. It uses the pinned
vLLM 0.31.0 release (`db9527a46873454610df6dbedf79a36d6bf1a7f6`), with
`OffloadingConnector` / `TieringOffloadingSpec` / native `fs`. It leaves the
H200/OpenShift deployment alone.

Use a fresh Kaggle notebook with T4 ×2 and Internet. No API tokens, external
listeners, compilation, alternate version or changes to the notebook's
base Python are required. The base PyTorch 2.11 cannot satisfy this vLLM
release's 2.13 pin. Installation uses a new venv without ensurepip. Base pip
first resolves binary wheels from PyPI, computes a disk envelope from resolved
wheel lengths, and then installs using the exact resolved SHA-256 hashes.
System dependencies, GPU state, /dev/shm and disk are checked first.
An unsupported runtime is a recorded blocker. Do not retry by modifying
driver/CUDA files or silently substituting another backend.

From the repository checkout:

```bash
python -m next_persistence.run --workspace /kaggle/working/next-state-run --install
```

For a metadata-only preflight, use `--preflight-only` with a separate new workspace.
Return the printed `next-persistence-*.zip` and `.sha256`. The driver prints the
archive path even on a failed attempt. All work directories are preserved.
Do not start the driver again with the same working directory.

The first model is `tiny-random/qwen3-next-moe` at
`f1b9c0ff6f26e829cba51151b9c62f66c7bbc503`. Its UNQUANTIZED weights are loaded as FP16.
It retains three GDN layers and one full-attention layer, 32 routed experts, top-10
and a shared expert. Token IDs are fixed synthetic input text equivalents.
All distributed work uses TP1/PP1/DP2/EP2 with native Triton GDN/attention/MoE and
AllGather/ReduceScatter. ModelRunnerV1, eager mode and synchronous scheduling are
explicit choices for this Turing functional diagnostic. There is no DBO/EPLB,
DeepEP/GEMM, FP8, NIXL, CUDA Graph or throughput claim here.

If physical startup specifically rejects the tiny checkpoint's kernel dimensions,
the explicit `--reduced` option generates deterministic local Next weights and
uses the same native cache path. It keeps four layers, 128-dimensional GDN head
state, routed/shared experts and equivalent TP/DP/EP. It widens the MoE hidden and
intermediate dimensions and reduces vocab and head counts. It is a different
checkpoint and will be reported as such. Reuse the first verified interpreter
(e.g. `/kaggle/working/next-state-run/venv/bin/python` without `--install`) with
a fresh workspace. No automatic retry or fallback is attempted on a persistence,
storage, ABI or unsupported-kernel failure.

## Sequence and outcome rules

On 2026-12-05 the first T4 run
(`next-persistence-20261205T085158Z-c015811a.zip`) passed the installed-runtime
probe and loaded the tiny checkpoint but timed out after 440 seconds during
reference initialization. No requests or filesystem restoration were verified.
The attempted 1,152-token batch retry
(`next-persistence-20261205T085616Z-39517bb6.zip`) stopped at the pip
preflight before launching vLLM, as reported by the notebook. An already
installed interpreter no longer requires its own pip to run the qualification.
Keep both the batch token budget and the context limit at 8,192 for the next
retry, and pass `--phase-timeout-seconds 900` to extend the worker deadline.
Both workers log entry and return of native memory profiling in `engine.log`.
The deadline is per phase and does not change native profiling or request
acceptance checks.

The 900-second, 8,192-token retry
(`next-persistence-20261205T090112Z-783cb3ce.zip`) completed memory profiling
on both ranks, initialized both schedulers and shut down cleanly. It failed
before submitting a request because the broadcast DP utility returned only one
worker receipt. The harness now queries each EngineCore explicitly and validates
both identities before proceeding.

In `next-persistence-20261205T090520Z-71e20937.zip`, the reference completed
all four owner/alignment cases with eight generated tokens each. Scheduler
records show 545 and 1,088 computed prompt tokens on each DP owner. The
producer exited before engine construction because the configuration receipt
called a BaseModel method on the native `KVTransferConfig` dataclass. The
receipt now uses dataclass serialization. No filesystem writes, restore or
empty-store control were exercised in that run.

In `next-persistence-20261205T091058Z-66b67713.zip`, the producer
completed all four requests and ten native filesystem store jobs (6,684,672
bytes). Both 545-token cases wrote all four cache groups. Both 1,088-token
cases wrote only attention KV. With a 544-token block and hash grain, the
old “unaligned” input ended exactly at the second block boundary. The native
scheduler granted all 1,088 tokens at once, with no intermediate GDN
checkpoint at 544. The revised corpus ends strictly between the first and
second boundary (1,087 tokens for that layout) and retains the all-group store,
restore and negative-control checks. Restore was not launched in that run.

- A starts a normal cold reference and measures both native cache layouts.
  The corpus uses the common native cache block boundary B. Aligned cases target
  the checkpoint at B and provide one trailing input token. Unaligned cases
  provide an additional predeclared short suffix, recording the effective restored
  frontier and how much of the suffix executes. All runs use the exact frozen
  token lists on both owner ranks. A different model layout fails the join.
- B has two lifetimes. The producer runs real prefill and produces one token.
  It waits for successful filesystem store receipts on all cache groups and then
  shuts down. The outer driver checks the process group is gone, compute process
  inventory empty and both GPU memory readings returned to the initial envelope
  before hashing the persisted files and launching the fresh reader.
- The reader obtains files via the native scheduler. The checker requires per-owner
  per-request filesystem store→load→GPU load completion before the decode grant,
  positive byte counts, exact group coverage and the prompt tokens actually applied.
  The GDN group's receipt includes the native convolution and recurrent state
  shapes and dtypes. Files are hashed as native packed blocks, not decoded as
  individual tensor dumps. Native transfer and host-observation durations are
  reported separately.
- C starts a third cold connector lifetime with a distinct empty store. The
  checker requires a native miss and full prompt work. B requires a native hit
  and only the allowed tail. Matching sampled token IDs is required but not
  sufficient. Selected-token log probabilities use a predeclared 0.08 absolute
  functional tolerance. These are log probabilities, not full logits.

**PASS** requires all four case rows to pass, with clean process teardown, unchanged
persisted source file hashes and no invalid GPU blocks.
**FAIL** means the model phase started and a required launch, state, identity,
arithmetic or cleanup check failed. **BLOCKED** records preflight, storage,
installation, runtime or model-preparation barriers before experiment launch.
`PREFLIGHT_PASS` verifies only hardware inventory and release metadata.

The ZIP contains the environment, model/revision and package receipts, wheel
resolution and hashes, processes, rank event streams, GPU release evidence,
store file hashes/sizes, frozen prompts, outputs, comparisons, and all available
error logs. Large weights, wheel downloads and raw cache payloads are outside the
ZIP. The archive manifest verifies exactly the bytes returned for review.

## Complete original-prefix restore diagnostic

The retained physical baseline `next-persistence-20261205T091857Z-3057cb19.zip`
(`75611fa4c63d2999aa62f6708583e486ecd23df4de59a4a56bf92fc2c3da16a4`)
passed 4/4 and restored 544 tokens per request. It recomputed 1 or 543 original
input tokens, so it did not demonstrate zero original-input recomputation.
`frozen_plan.json` is the exact prompt plan from that ZIP. The new variants
verify its SHA-256 before use. Neither original prompt is padded, truncated or
regenerated.

| `--variant` | Prefix match unit | Consumer input | Question |
|---|---|---|---|
| `baseline` | Native default | Original prompt | Reproduce the historical prefix-reuse protocol |
| `control` | Native default | Original prompt | Optional matched rerun with the same two-step producer as A/B/C |
| `A` | 1 | Original prompt | Can fine-grained state be stored, and what remains replayed without Y1? |
| `B` | Native default | Original prompt plus producer Y1 | What does reusing Y1 change at coarse granularity? |
| `C` | 1 | Original prompt plus producer Y1 | Can all original tokens be restored before the Y1 forward? |

Run C first in a fresh workspace using the established interpreter, for example:

```bash
/kaggle/working/next-state-grj3irhj/run/venv/bin/python -m next_persistence.run \
  --workspace /kaggle/working/next-persistence-zero-C \
  --phase-timeout-seconds 900 --variant C
```

Run A and B independently with distinct workspace names for the controls. Each
variant runs its own uninterrupted reference, producer, restore and empty-store
lifetimes. No extra model/kernel/NCCL trial is needed. The runtime/package and
effective-layout checks still execute. The original baseline is sufficient to
show the earlier replay counts. Use `control` if estimating marginal effects
with producer execution held fixed across all four conditions.

The fine variants require the connector's native partial-tail capability at
runtime. Its pinned checks include divisible cache-group and state alignment,
a uniform physical block, one block per offload chunk, an aligned recurrent
group with a finer hash unit, compatible sliding-window groups, DCP1 and no
EAGLE. They also require exact prompt-end store records and successful file
completions for every group at a partial boundary. Terminal delivery alone does
not prove materialization. The producer processes Y1 in a normal second token
step. This exercises the supported running-request copy-on-write handoff before
the GDN state is overwritten. The filesystem connector does not implement the
finish-only partial-tail handoff used by some other connectors. No vLLM guard
or source is changed.

C requires a native hit at the original prompt length, contiguous applied
positions with zero original prompt work and Y1 observed once at position N
in the first worker query. It joins the exact per-group prompt-end keys through
file hash, native load, GPU completion and grant. Producer Y2 is not provided
to the consumer. The consumer's seven sampled tokens and sampled-token log
probabilities are compared with reference Y2–Y8 under the original 0.08
tolerance. The empty-store run uses the same appended Y1 where applicable,
requires zero external hit and verifies full original prompt work.

The benchmark uses a fresh request for the appended-Y1 diagnostic. This
does not rehydrate an EngineCore request with a populated generated-token
history, RNG, penalties, stopping state or lifecycle. The archive separately
records the scheduler's new-request and post-grant prefilling flags, prior
output-history length, the runner's prompt-frontier predicate and actual GDN
prefill/decode metadata delivered to the model. A one-token GDN decode kernel
and a fresh logical request can coexist. A PASS in C applies to zero original
input work and deterministic suffix correctness for this fixture. Production
native request migration and other model/parallelism regimes require separate
evidence.

### 2026-12-05 physical C result

`next-persistence-20261205T103634Z-cb068081.zip`
(`a706bc22fee87e3878f9ff987f5bdddc35ff92b858d6da2b5c63b7fff1ee66b3`,
experiment `92e3f7df516ba098949a0e03c53eb3e6b0edda05`) completed all four
process lifetimes and failed zero recomputation on all four cases. The
producer saved all four exact prompt-end keys per request. The archive's
original analyzer reported incorrect request-length errors because it dropped
the variant between `analyze()` and `check_case()`. With that fixed, replaying
the same archive reports the physical result: a 544-token hit and 1 or 543
original tokens recomputed. The first consumer query included Y1 and the
recomputed suffix, and GDN metadata classified it as prefill. Y2–Y8 matched the
reference, and the empty-store control processed the full original prompt.

An offline replay of the pinned scheduler's `_lookup` using the archived
prompt hashes reproduces the 544-token fallback when the longer candidate's
filesystem lookup or promotion is pending. With all four exact tail keys
ready, the same method selects the full original length. The submitted GPU
archive does not trace the per-key lookup enum, so this is a source-level
explanation of the observed fallback. A proposed native follow-up should
preserve definitive misses while deferring a required longer hit whose
lookup or promotion is still pending. Physical confirmation requires a
fresh attempt with the reviewed policy and per-key lookup receipts.

### Bounded strict C experiment

Run C with `--strict-restore` in a new workspace:

```bash
/kaggle/working/next-state-retry-g3n15307/run/venv/bin/python -m next_persistence.run \
  --workspace /kaggle/working/next-persistence-strict-C \
  --phase-timeout-seconds 900 --variant C --strict-restore
```

Only the restore lifetime selects the external `StrictOffloadingConnector`.
Each request sets its required boundary to the original token count. The
connector delegates to native lookup on each scheduler call and defers a
short match with `(None, False)`. The same native filesystem, CPU promotion,
GPU allocation and transfer paths handle a ready match. The ordinary
empty-store control remains a full-recompute control. If the strict phase
never completes, the outer phase timeout stops the process group and
packages its trace and cleanup status as a failure.

`restore/strict-rank-*.jsonl` records rank, request, attempt, required
boundary, native offer, decision and per-key status changes. Attempt
numbers can skip identical polls. These records join through request, key
and group to filesystem submission/completion and native GPU completion
on the scheduler side, then to the worker query and GDN observations.
In addition to the existing C acceptance checks, strict qualification
requires an exact accepted match and later GDN decode work for every
case. The first Y1 execution classification still comes from the worker
receipt. The bounded experiment relies on process timeout and cleanup for
missing state and makes no production admission or error-recovery claim.

### 2026-12-05 physical strict C result

`next-persistence-20261205T111818Z-5ecfc8a7.zip`
(`5ab31fd14726ba1f595a2be08fe102e61cce63633307f6f8df79da32dec5f0f6`,
experiment `27d765c69ce641e0921a6a325b8b244a15751563`) passed 4/4 on
the pinned tiny Qwen3-Next FP16 DP2/EP2 T4 fixture. Producer process 2127
and both workers exited cleanly and released GPU memory before fresh
restore process 2426. Both owners restored all 545 or 1,087 original tokens.
Their first worker query consumed only Y1 at position N. It and the six
following queries used GDN decode metadata across all three GDN layers.
The scheduler created a new request with empty output history, and the
runner's prompt-frontier predicate still reported prefill on the first query.
Y2–Y8 matched the uninterrupted reference for all cases. The largest
selected-token log-probability difference was 0.00098515. The ordinary
empty-store control loaded no state and computed the full original inputs.

On both ranks and for both lengths, the connector deferred the ready
544-token offer twice while all four exact-tail keys advanced through
`RETRY`, `HIT_PENDING` and `HIT`. It accepted the exact boundary on attempt
five. Per request, eight keys were read from disk into the CPU tier and
five were loaded onto the GPU: two attention keys and the three terminal
GDN keys. The exact producer keys, file paths and GPU completion join
before the first grant. Total filesystem reads were 17,825,792 bytes.
This physical result qualifies zero original-prompt recomputation within
the four frozen cases. Strict missing-store behavior was only tested on
CPU. Native request migration, other model/layout regimes and H200
qualification remain separate.
