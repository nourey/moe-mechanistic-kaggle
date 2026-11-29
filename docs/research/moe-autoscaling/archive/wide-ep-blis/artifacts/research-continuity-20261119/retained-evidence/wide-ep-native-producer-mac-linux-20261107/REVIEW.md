# EngineCore incarnation producer on Apple Silicon

## Scope and environment

Docker Desktop was started with `/usr/bin/open -a /Applications/Docker.app`. The
host is an Apple M1 with 8 GB of RAM. Docker CLI and server report 29.8.1. The
Docker Desktop VM reports aarch64, eight CPUs and 6,210,043,904 bytes of memory.
Homebrew was present. Colima was absent and no installation or Docker settings
change was needed.

The two Alpine runs reported x86_64 for linux/amd64 and aarch64 for linux/arm64.
The AMD64 result uses emulation on Apple Silicon. The vLLM tests ran in a
native ARM64 Linux container in Docker Desktop's ARM64 VM.

The official `vllm/vllm-openai-cpu:v0.31.0` release index resolved to
`sha256:495c84fe30f3572b83a78100a1e8ba423dbb77fc532ecefebe114e6b77327bd9`.
The selected platform manifest was
`sha256:045fb648a61cfcd32d4b9ca5d0c391013afadae0178d2e23ac292597f2f64036`.
The owner approved the pull. The manifest listed about 1.09 GB of compressed
layers and Docker reported an image size of 4,528,108,891 bytes. The installed
release reported `0.31.0+cpu` and build commit `gdb9527a46`. The container
had Python 3.12.15, glibc 2.35, and PyTorch 2.13.0+cpu. The pinned repository
CPU Dockerfile defines `vllm-test` as a build target. This run used the official
CPU release image plus seven targeted test-only package pins from the checkout
instead of building that target. The frozen base inventory is in the logs and
the test package overrides are listed in `test-requirements.txt`.

The checkout remained read-only to the containers and matched full commit
`db9527a46873454610df6dbedf79a36d6bf1a7f6`. Five original installed Python files
matched their exact pinned-HEAD SHA-256 values before staging. The six
instrumented Python files were then copied into the disposable container layer.
All seven accepted hashes, including the retained test file, matched the
manifest. The final pytest wrapper imports and checks the installed package path
before starting pytest. The test imports and native probe used that installed
package. No source or dependency-lock change was made.

## Coverage

| Check | Evidence and boundary |
| --- | --- |
| Authenticated challenge, wrong rank, stale response, dead or missing client, disabled endpoint | The retained 20-case pytest module. It uses ASGITransport and a controlled engine client for HTTP contract cases. |
| Core ownership, stable nonce and different construction | The retained test imports and constructs native `EngineCoreProc`, calls its actual utility handler and inspects native outputs. Model initialization and its socket threads are fixtures in that test. |
| Actual frontend-to-core IPC | The supplemental probe uses the installed `AsyncLLM` adapter, external-DP client factory, `DPAsyncMPClient`, native `DPEngineCoreProc`, utility dispatcher, msgpack codecs and ZMQ ROUTER/DEALER and PULL/PUSH I/O. The ASGI request reaches a separate real OS process. |
| Disconnect, late reply and future cleanup | The probe delayed a real worker utility dispatch until after the frontend timeout, checked zero outstanding futures and confirmed subsequent responses still work. Killing the fixture child then yielded HTTP 503 and zero outstanding futures. |
| Rank and process reconstruction | Two separate rank trials responded with correct rank identities and distinct nonces. Two challenges per process preserved its nonce. Replacing the rank-1 child and recreating its frontend/client at the same IPC addresses changed both PID and nonce. An ordinary utility remained responsive. |
| Native serving supervisor, inference, EP2, and NIXL | Unexercised. The supplemental probe supplies a fixture handshake, model/executor, scheduler pause state, and skips DP collective initialization. It does not load weights, run the serving supervisor or attempt GPU inference. |

The first pytest run passed but emitted a source-tree package discovery warning.
The explicit installed-package rerun resolved that ambiguity. The first name-based
Docker launch failed to resolve the application; launching the installed bundle
by absolute path worked. The unprivileged CLI access attempt was denied by the
sandbox. The approved Docker access succeeded. No CPU test remained blocked.
See the retained logs for full output and exit status.

Production ENABLE_D2 remains closed. M1-002 remains IN_PROGRESS and G0 remains
unapproved. The next separately authorized physical gate is the four-GPU P+D1
serving smoke from the prior qualification runbook, including the supported
supervisor failure/replacement path and real EP2 and NIXL evidence.

## Reproduce

From this review directory, use the local Docker Desktop context. Pull the same
digest only if it is missing and the storage use is approved. The `deps` mode
downloads the seven pinned test-only wheels. The `test` and `rpc` modes start
offline containers with the checkout and fixture dependencies mounted read-only.

```sh
/usr/bin/open -a /Applications/Docker.app
docker run --rm --platform linux/amd64 alpine:3.20 uname -m
docker run --rm --platform linux/arm64 alpine:3.20 uname -m

docker --context desktop-linux pull --platform linux/arm64 \
  docker.io/vllm/vllm-openai-cpu@sha256:045fb648a61cfcd32d4b9ca5d0c391013afadae0178d2e23ac292597f2f64036

mkdir -p test-deps
./run-native.sh "$PWD/test-deps" deps > dependencies.log 2>&1
./run-native.sh "$PWD/test-deps" test > native-tests-final.log 2>&1
./run-native.sh "$PWD/test-deps" rpc > native-rpc-final.log 2>&1
```

The retained native probe is evidence-only and is outside the vLLM repository.
Its rank trials are sequential and do not establish multi-rank collectives.
No model or GPU work was performed.
