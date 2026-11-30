# Four-H200 OpenShift experiment handoff

This package runs the Qwen3-Next FP8 P+D1 experiment on one OpenShift node with four
full H200 GPUs. Two GPUs belong to the prefill group and two to the decode group.
Each group is TP1/PP1/DP2/EP2. The package uses the existing llm-d Gateway/EPP,
NIXL and native FP8 stack. The output is evidence for research review. The
deployment has no D2 intervention.

## 1. Prepare on a CPU host

The research owner supplies the Git commit, approves the workload and reviews
physical evidence. The infrastructure operator supplies and approves the allocation,
the site configuration and resource lifecycle. Keep a copy of the workspace until
you have verified the returned archive.

```sh
git clone https://github.com/nourey/moe-mechanistic-kaggle.git
cd moe-mechanistic-kaggle
git checkout --detach REVIEWED_COMMIT
python -m h200_research.operator template --output site.json
```

Use Python 3.12+ and an approved environment with `httpx` on the operator host.
Model preparation also needs `huggingface_hub` and `transformers`. The offline
integrity and analysis commands below use only the Python standard library.
Do not edit the Python or deployed YAML to fill site inputs.

Fill **site.json** as the single site template. Use a unique short `run_id`,
an existing dedicated namespace, the exact `oc` context and HTTPS API server,
the approved allocation ID and end in UTC, and the four-GPU node hostname label.
Supply these additional inputs:

| Input | What the operator or administrator supplies |
|---|---|
| GPU and fabric | Four simultaneously available full H200 GPUs on the one selected node, no MIG. Confirm peer fabric, NVIDIA device plugin, driver, container permissions, shared memory, and approved NIXL/UCX connectivity. Allocatable resources do not prove free inventory or reservation. |
| Images and source | Immutable Linux/amd64 image manifest digests for research, sidecar, EPP and benchmark. Obtain the native build/SBOM/UCX receipts. A multi-arch index or config digest will not satisfy the runtime `imageID` check. |
| Storage and security | Bound model PVC with the pinned directory at `/models/next-fp8`, serving SA and SCC, exact node and resource limits, private Gateway and underlying rank connectivity. Set the precreated Secret name in the template. Load its credential in `MOE_RESEARCH_CONTROL_TOKEN` in the local environment. Use `MOE_RESEARCH_INFERENCE_TOKEN` only if the reviewed inference endpoint requires one. Keep credentials and kubeconfig outside the evidence directory. |
| OpenShift permissions | Read the named node, GatewayClass, SA and PVC. On the dedicated namespace, read Pods, ReplicaSets, events and logs, use Pod exec/copy, dry-run creation of representative Pods, get/create/delete the rendered objects and watch the two serving workloads and EPP rollout. Admin verifies controller and serving-SA RBAC, CRDs, SCC admission and namespace network isolation. Dry-run Pod admission as the operator complements the actual Pod SCC check. |
| Workload and observation | Explicit qualification and pilot offered-rate lists, plateau durations, client caps, follow-up and approved drain. Each scheduled episode with follow-up fits the existing 300 s metric window; the qualification workload has stricter 128-offer/120-second limits. These are operational bounds. Choose the pilot range before traffic and record the rationale. Leave the proposed SLO unapproved unless the owner has frozen numeric targets. |

Use a runner that can reach the private Pod IPs and the reviewed Gateway address.
The launcher resolves underlying P ports 8000/8001 and D1 ports 8200/8201 from the
actual Pods. It observes the real Gateway path separately. The D sidecar's
8000/8001 ports are different interfaces. Configure the operator's trusted CA
and `NO_PROXY` for the private Gateway as required by the site. Admin approval must cover the approved
node, namespace, resource budget and any profiler or DCGM use. The workspace
deadline limits new phase execution. Configure an external allocation lease or
admin cleanup policy for orphan protection if this runner disappears.

### Build and stage the assets

Follow [the sealed image build procedure](image/BUILDING.md) on the approved Linux
builder from the same Git revision. Supply the actual digest, SBOM and build context
receipt. Verify optional native modules and the UCX build from the image before
scheduling. The existing base is a candidate; preserve compatibility failures and
return them to the owner for a reviewed correction if any pinned package is absent.

With approved model-download/storage capacity, prepare a **new** directory and
stage it as the read-only PVC contents. Keep model weights and credentials outside Git and the returned ZIP. Keep
the filled site template outside Git and transfer it only through the private evidence archive. The manifest contains the file hashes. Verify
staged file hashes before serving. The live qualification rechecks the mounted
manifest hash and records the physical model evidence for review.

```sh
python -m h200_research model-prepare --target /approved/model-pvc/next-fp8
python -m h200_research.operator verify-model --target /approved/model-pvc/next-fp8
python -m h200_research prepare-corpus \
  --source deploy/openshift/h200/corpus.example.jsonl \
  --model-path /approved/model-pvc/next-fp8 --output corpus.json
sha256sum /approved/model-pvc/next-fp8/MODEL_MANIFEST.json /approved/h200-image-receipt.json
```

Have the owner review the corpus before sealing it. Use the printed hashes for
`storage.model_manifest_sha256` and `build.image_build_receipt_sha256`. The runtime
lock, native patch hash, build manifest and Python sources must agree.

```sh
python -m h200_research.operator init --site site.json --workspace evidence-run \
  --model-manifest /approved/model-pvc/next-fp8/MODEL_MANIFEST.json \
  --build-receipt /approved/h200-image-receipt.json --corpus corpus.json
```

This step runs locally from the clean reviewed checkout and seals the inputs and overlay.
An invalid configuration is rejected without creating resources.

## 2. Execute with explicit checkpoints

Keep `work=evidence-run` throughout. For each phase, generate its approval record,
send it with the relevant evidence to the approving person, and run that phase
with the returned record. This example creates a disabled approval. The reviewer
enters their identifier and UTC expiry and sets `approved` only after review.
Approval files are human authorization records distributed via your approved
channel. The script validates their scope and hash binding.

```sh
work=evidence-run
phase=preflight
python -m h200_research.operator checkpoint "$phase" --workspace "$work" --output "$phase.approval.json"
# After the signed-off record is returned:
python -m h200_research.operator run "$phase" --workspace "$work" --approval "$phase.approval.json"
```

| Phase | Action and condition for proceeding |
|---|---|
| `preflight` | Bind local context to the expected API server. Check access, PVC, node allocatable, GatewayClass, RBAC and server-side dry-run of the exact resources and Pod specs. Allocates no GPUs. |
| `deploy` | Requires completed preflight and explicit deployment/allocation approval. Uses create-only resources and records intent before each create. Checks rollout, actual Pod/SCC/image identities and records deployed object fingerprints. |
| `qualify` | Confirm deployed state, runtime imports, GPU UUID/topology, all four private rank listeners and mounted model manifest. Run four exact P→D rank paths and a small Gateway workload. Collect runtime, logs, metrics, native frames and terminal evidence. |
| `discover` | Requires the owner's reviewed physical `FULL_PASS` on the specific qualification archive contents, plus current allocation approval. The supplied range uses the frozen pilot calendar; reports offers, client submissions, terminal cohorts and wall-window completions per plateau. Review service pressure with the native and metrics records. It may return no usable bracket. |
| `e0-a`, `e0-b` | Generate the exact calendar after pilot review and bind it using `--trace` on both checkpoint and run. Approval records include `workload_review` with observed range, chosen rates, prehistory, warmup/drain and scientific scope. A client cap, request error or incomplete native collection blocks automatic progression. |
| `collect` | Read-only recovery snapshot and logs from the recorded run-owned Pods. Can be approved after failures. If the Pod incarnation changed, preserve the new diagnostic logs without joining them to prior serving state. |
| `cleanup` | Collect a final best-effort snapshot on the first attempt, then delete only recorded objects with matching ownership and UID preconditions. Check that each is absent. Repeat this phase with approval if deletion remains pending. PVC, Secret, SA and namespace stay in place. |

After qualification, inspect the [physical review criteria](../../../docs/research/moe-autoscaling/NATIVE_OBSERVATION_QUALIFICATION.md).
Attach approved bounded profiler files, DCGM exports if available, and the written
mechanism review that cites raw evidence. Use site-approved profiler commands
for the chosen runtime. Actual dispatch/combine, FP8 work, EPLB/shared behavior,
graph replay, FA/GDN continuation and observer perturbation require human review.
For the matched reduced-observer reference, use a separate approved fresh
workspace/allocation with `observer.mode=reference`, the same capture allocation,
calendar and declared prehistory. Attach the paired comparison to the diagnostic
qualification before discovery. Choose the acceptable perturbation bound with the
research owner before collecting the comparison.
For each key in the generated `mechanisms` map, enter a relative path under the
qualification attempt, such as `operator-evidence/physical-review.json`. The
script checks files exist and binds the review to their hashes. Only the reviewer
can attest to their scientific meaning. The automated structural report stays
PARTIAL after successful probes. Insufficient excitation or an unverified required
mechanism keeps discovery closed.

```sh
python -m h200_research.operator attach qualify --workspace "$work" --file /approved/physical-review.json
# Use this command again for the selected profiler/DCGM artifacts, before approving discover.
python -m h200_research.operator checkpoint discover --workspace "$work" --output discover.approval.json
python -m h200_research.operator run discover --workspace "$work" --approval discover.approval.json
```

After reviewing the measured range:

```sh
phase=e0-a   # Finish/review A before preparing B.
python -m h200_research.operator calendar "$phase" --workspace "$work" \
  --rates REVIEWED_RATES --seconds REVIEWED_PLATEAU_SECONDS --output "$phase.trace.json"
python -m h200_research.operator checkpoint "$phase" --workspace "$work" \
  --trace "$phase.trace.json" --output "$phase.approval.json"
python -m h200_research.operator run "$phase" --workspace "$work" \
  --trace "$phase.trace.json" --approval "$phase.approval.json"
```

A and B in the same workspace are sequential discovery episodes with shared
prehistory. Use a new run ID and fresh approved standup for independent runs.
Preserve natural caching and record any approved warmup/prehistory rather than
claiming a fresh cache or independent replicates. Native routing capture is a
predeclared finite per-worker window. It may be exhausted in qualification.
Later collection then contains prior frames and continuous lifecycle receipts,
with E0 routing outside coverage. Do not attribute cumulative frames to E0 by
directory name. For a claim that needs E0-specific frames, arrange a separate
reviewed capture window/diagnostic attempt and join it to actual submission IDs.

After a crash, use the same workspace for `collect`, `cleanup` or `archive`.
A phase that already attempted creation or sent traffic is never replayed on
resume. To rerun it, use a new run ID after cleanup and review. Check current Pods
and allocation release with the infrastructure owner if cleanup cannot confirm
absence. Partial and unsuccessful attempts belong in the returned evidence.

## 3. Return the evidence and analyze offline

```sh
python -m h200_research.operator archive --workspace "$work" --output result.zip
python -m h200_research.operator verify --archive result.zip --checksum result.zip.sha256 --extract verified-evidence
python -m h200_research.operator analyze --workspace verified-evidence --output offline-analysis.json
```

Send `result.zip` and `result.zip.sha256` through the agreed private channel.
Seal a new ZIP filename if you later collect more evidence. Confirm its digest
through the agreed sender channel. Run the verifier from the reviewed Git checkout.
The verifier checks the outer hash, exact member set and each member's size/hash
before extraction. The checksum verifies integrity and the approval records
describe review. Neither authenticates an untrusted sender by itself.

| Archive location | Contents |
|---|---|
| `RUN.json`, `STATE.json`, `site.json`, `source/`, `overlay/` | Source commit and files, run/input hashes, workload identity, exact rendered resources, state and ownership |
| Root model/image/lock/patch files, `corpus.json`, `calendars/` | Immutable provenance and tokenized input; no weights |
| `attempts/*/commands/`, `APPROVAL.json`, `RESULT.json`, `ERROR.json` | Command outcomes, reviewed decisions and failure/timeout receipts |
| `attempts/*/episode/`, `ANALYSIS.json`, `rank-metrics/`, `gpu-*.json` | Open-loop record, terminal ledger, descriptive timings, per-rank metrics and native GPU monitor output |
| `attempts/*/collection/`, `FLUSH.json`, `pairs.json`, `PHYSICAL_REPORT.json` | Pod and owner identity, native scheduler/worker/routing and NIXL events, failures and qualification checks where collected |
| `attempts/*/operator-evidence/`, `CLEANUP.json` | Explicitly attached profiler/DCGM/physical-review data and UID cleanup outcome |
| `SHA256_MANIFEST.json` | Exact member population, sizes and SHA-256 hashes |

Perform a confidentiality check before returning the archive. Private endpoint
addresses, lease/approval details and raw Pod/log/profiler contents can carry
site-sensitive information. Never attach credentials, kubeconfig or private keys.
Absent runtime data remain absent after failure. The offline analysis reports
terminal accounting and native correspondence separately. It cannot establish
device critical-path causality, proof of non-interference or scientific approval.
