# vLLM EngineCore incarnation producer

**Implemented. CPU evidence PARTIAL.** The HTTP contract and a lightweight subprocess restart over real loopback HTTP and ZeroMQ IPC passed. The standalone test of the imported vLLM EngineCoreProc constructor is blocked in the available dependency environment. The full launcher and physical restart remain unverified.

The isolated checkout is /Users/ayberk/dev/vllm at detached HEAD db9527a46873454610df6dbedf79a36d6bf1a7f6, the v0.31.0 tag commit. Seven source/test files changed. The router, BLIS, benchmark, sidecar, dependency locks and accepted authority were preserved.

## Wire contract

The Python generating frontend attaches POST /internal/wide-ep/v1/enginecore-incarnation only when VLLM_RESEARCH_ENGINECORE_TOKEN_FILE is set. It reads a separate 64-character lowercase hex bearer credential from a private regular file at startup. The credential is generated per run by the operator. The route requires a direct loopback peer, rejects forwarding headers, and independently checks Authorization: Bearer <private token> using a constant-time comparison. The default vLLM inference API key is separate. The route is omitted from OpenAPI, sends Cache-Control: no-store, and refuses startup with developer RPC or response-body logging enabled. Under the pinned built-in stack it emits neither token nor payload to logs or metrics. A trusted operator still controls custom middleware, proxies, and local credential handling.

Send exactly a 64-character lowercase hex challenge and an integer expected_dp_rank. The bounded request cannot name a utility. Missing authorization or forwarded access returns 401. Malformed or extra fields return 400. An unsupported rank topology, dead/unavailable core, timeout, stale echo, malformed response or wrong returned rank returns 503. The rank-local direct utility timeout is two seconds. A late reply does not retain or resurrect a timed-out probe future. Normal utility cancellation remains on its prior path.

The frontend only supports an asynchronous multiprocess core client that manages exactly the expected rank and has the corresponding ZMQ identity. It calls the fixed observe_research_incarnation method through the direct EngineCore utility path. The model-executor collective_rpc path is outside this route. The core creates its nonce in EngineCoreProc.__init__, inside the spawned core process, once per construction. The method reads the running configuration's data_parallel_index, checks it against the core's routing index, and returns the challenge, nonce, protocol version, actual DP rank, utility responsiveness and scheduler pause state. The frontend checks the version, echo, shape and rank, then returns the core reply. It holds no previous response or nonce. The token file path is excluded from compiled-graph cache factors.

The reply proves that the addressed core answered the fixed utility at that moment. It carries no Pod UID assertion. It gives no model-serving, EP or remote KV credit. Even a responsive unpaused scheduler does not prove model execution. The local access boundary assumes a trusted frontend and IPC channel in a trusted Pod/host namespace. The nonce is an incarnation observation, with no remote attestation guarantee.

The planned P direct serving ports are 8000/8001. The planned D1 and D2 router-facing ports 8000/8001 belong to the sidecar, with vLLM upstream serving ports 8200/8201 inside each Pod. Probe the underlying vLLM listener from the local namespace. The sidecar's local health response is irrelevant. The producer does not establish the deployed port map or enable cross-Pod scraping.

## Executed evidence

| Evidence | Result | Boundary |
| --- | --- | --- |
| Focused frontend HTTP contract | 19 passed, one constructor test deselected in the final selected run | Actual FastAPI route via ASGI. Access, forwarded headers, request shape, disabled behavior, stale and wrong rank, unavailable core and log/dev opt-in conflicts. |
| Loopback HTTP and ZeroMQ subprocess lifecycle | PASS | Two rank frontends on separate localhost ports. Exact pinned constructor and utility bodies compiled from source into a fixture with lightweight model, handshake and codec setup. No full imported vLLM engine or supervisor. |
| Imported EngineCoreProc constructor with mocked model/IO | BLOCKED | Initial import reached a missing openai_harmony dependency after installing several pure CPU wheels. A further isolated common-wheel attempt hit incompatible pydantic and pydantic-core during pytest collection. The environment also has Torch 2.12.0 versus the pinned CPU requirement of 2.13.0. The constructor assertion never ran in a full imported stack. |
| Ruff lint and format, git diff --check | PASS | All seven files. |
| Physical EngineCore restart, model, EP, and KV | NOT TESTED | Requires the pinned installed serving runtime and separately approved qualification. |

In the loopback lifecycle fixture, the same rank-1 frontend and HTTP port served two challenges against one subprocess and one against its replacement. The two original challenges returned a stable nonce, the replacement returned a different nonce, and the untouched rank-0 nonce stayed stable. The test correlates each successful HTTP response with the actual reply captured from the rank subprocess. Both ranks have distinct nonces. An incorrect requested rank was refused, as were injected wrong-rank and stale-cache replies. A persistent frontend-minted nonce failed the independent restart verifier even with a fresh echo. After killing rank 1, a probe returned 503 with no pending utility future, and a late reply was harmless. The fixture kept a simulated Pod UID constant but did not start a Pod. The harness uses source extraction and substitutes configuration, executor, model initialization, codec framing and native startup/shutdown setup. Its Uvicorn TCP listeners and subprocess IPC are real. The pinned DP supervisor may replace the whole frontend/container on failure. Same-frontend reconnect in this fixture is a controlled stress case, not a claim that the deployed supervisor restarts that way.

The retained first IPC attempt hit local-socket permission restrictions before process startup. After approval, a missing fixture namespace import was corrected and the ASGI+IPC variant passed. The final version adds two actual loopback HTTP listeners and runs against the final patched production method bodies.

## Next bounded scope

First execute the checked-in constructor test and the same authenticated rank-local challenge against the pinned installed CPU runtime if available, and later qualify on the actual serving stack. Keep the producer disabled outside the reviewed experiment. The eventual router consumer needs an independently approved authenticated collection path from each Pod's loopback frontend. Then use only the existing Real status surface and the accepted datastore fence: capture G and the expected Pod UID/rank/address, perform the challenge outside the fence, revalidate the tuple before accepting the reply, and publish one expiry-bounded observation per rank. Bind the first trusted nonce explicitly and invalidate on change, wrong rank or expiry. Preserve previously selected bindings. Keep production ENABLE_D2 closed while qualifying the read-only consumer.

M1-002 remains IN_PROGRESS and G0 remains unapproved.

## Reproduce

The review bundle includes source.patch, exact before/after bytes, hashes, raw command/exit/stdout/stderr, the standalone subprocess fixture, and a portable verify.py. The fixture runs with Python 3.13.5, FastAPI 0.141.1, httpx 0.28.1, pyzmq 26.2.0, msgspec 0.22.0 and Uvicorn 0.48.0 in the isolated uv test environment. These are fixture dependencies. They do not constitute a pinned vLLM installation. Run the retained commands from the vLLM checkout with local IPC and loopback permissions and an equivalent isolated environment.
