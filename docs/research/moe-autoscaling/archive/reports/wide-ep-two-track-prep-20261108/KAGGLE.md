# Kaggle 2×T4 · issue #1525

Use a new dedicated Linux notebook. Select **GPU T4 x2** and enable Internet
only if permitted for the official package indexes and public Qwen checkpoint.
Upload this bundle and extract it under `/kaggle/working/issue-1525-t4`.
Run the following in separate Bash cells, keeping the same working directory.
This runbook is for a separately authorized future run. The bundle contains no
wheel, model weights, Kaggle credentials or cloud deployment code.

## 1. Inventory

```bash
cd /kaggle/working/issue-1525-t4
sha256sum -c UPSTREAM_SHA256SUMS
python kaggle_nixl_smoke.py probe --output evidence-inventory
df -h /kaggle/working /dev/shm
```

Review the two actual devices, compute capability, topology, driver, glibc,
Python and available storage. Use glibc >=2.28 and Python 3.10–3.13 for the
documented CUDA path. A T4 must be SM75. Treat `nvidia-smi`'s CUDA display as
driver information. The runtime check below runs a real FP16 operation on
each device.

## 2. Isolated binary environment

One candidate only: the official Linux x86-64 vLLM 0.31.0 release wheel,
PyTorch 2.13.0+cu129, and NIXL 1.4.1 from the pinned source requirements.
This uses the published release corresponding to source commit
`db9527a46873454610df6dbedf79a36d6bf1a7f6`; it does not include the local
EngineCore instrumentation patch. Do not substitute a nightly, use CPU
buffers, or compile a fork if this candidate fails.

```bash
set -euo pipefail
cd /kaggle/working/issue-1525-t4
python -m venv .venv
mkdir wheels
p=.venv/bin/python
$p -m pip --isolated download --index-url https://pypi.org/simple --no-deps --only-binary=:all: -d wheels 'vllm==0.31.0'
printf '%s  %s\n' \
  39132b433967f0962d03d8a5f633b9bee6b32708f566c7d5637b79f8d0ef3433 \
  wheels/vllm-0.31.0-cp38-abi3-manylinux_2_28_x86_64.whl | sha256sum -c -
$p -m pip --isolated install --index-url https://pypi.org/simple --only-binary=:all: \
  --extra-index-url https://download.pytorch.org/whl/cu129 --report install.json \
  'torch==2.13.0+cu129' 'nixl==1.4.1' \
  wheels/vllm-0.31.0-cp38-abi3-manylinux_2_28_x86_64.whl 2>&1 | tee install.log
$p -m pip check
$p kaggle_nixl_smoke.py runtime --output evidence-runtime
```

The resolver report captures transitive versions, URLs and hashes. The
receipt is specific to this environment. Before repeating a successful run,
reuse that resolved dependency set. If installation, CUDA kernels, vLLM
native import or NIXL import fail, preserve the first failing log and stop.
Allow one bounded install attempt and one smoke attempt after the runtime
gate. No driver changes, package substitutions or compatibility patches.

## 3. One isolated request

```bash
set -euo pipefail
cd /kaggle/working/issue-1525-t4
sha256sum -c UPSTREAM_SHA256SUMS
.venv/bin/python kaggle_nixl_smoke.py smoke --output evidence-smoke
```

The test starts two private loopback vLLM processes with separate CUDA
devices and ports. It calls the pinned upstream NIXL toy proxy's P/D HTTP
helpers directly, with one request in a fresh decoder metrics window. It
retains P's transfer parameters, the D worker's internal request ID and
producer engine ID, NIXL metrics before/after, and terminal output. PASS
requires nonempty remote blocks, a uniquely joined consumer READ start,
positive completed byte/count delta, unchanged failure counters and normal
terminal output. Missing telemetry blocks the claim. The pinned worker
uses READ and records transfer bytes after NIXL reports DONE. The exporter
uses an isolated metrics delta, without attributing an aggregate from
concurrent traffic to an individual request.

Review `environment.json`, the launch receipts, both full engine logs,
`transfer-evidence.json`, `receipt.json` and the raw response before sharing.
Keep failed attempts in separate directories. UCX logging is enabled. If the
specific UCX lane or staging behavior is absent from the output, mark it
unverified. CUDA buffers and a completed READ do not by themselves prove
GPUDirect, NIC/RDMA, the llm-d sidecar, BF16, DeepEP, EP2, or physical Q.

The full upstream `run_accuracy_test.sh` runs a GSM8K suite and uses broad
`pkill` cleanup. This bundle reuses its P/D transport helpers for a single
bounded request and cleans up only its own process groups.
