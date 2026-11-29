# Real EPP manual eligibility control and status

This increment adds a separate, runner-owned HTTP listener around the authority that the configured loader already gives the P/D request path. The tested Real runner uses the pinned router base and accepted local patches. The full CLI was built with Go 1.27.2 from the offline workspace. The Real HTTP E1 proof uses the configured loader, shared director and isolated, explicitly synthetic CPU readiness. The public executable currently refuses to start local control without explicit Real bootstrap. A configured production listener has no qualified live readiness source and rejects ENABLE_D2.

## Contract

Enable with `--research-control-port=<nonzero-port>` and `--research-control-token-file=<private-file>`. Without both settings the interface is either disabled (neither setting) or startup fails (one setting). The listener uses only IPv4 loopback, 127.0.0.1, on its own port. It does not share the inference server, Responder, metrics, or a Kubernetes Service. An operator creates a fresh random 32-byte credential per run, encodes it as 64 hexadecimal characters, and supplies a private regular file with no group or other permissions. Requests use an Authorization Bearer header. Both methods require authorization. The server compares the token hash in constant time and never returns the token. This is plaintext loopback HTTP with a per-run bearer credential. The trust boundary excludes privileged processes with access to the credential or host.

- `GET /status` returns one coherent authority snapshot, including router and provider identity, G/E, the expected and effective digests, group membership, the policy admission flag, and the discovery-effective D2 flag. The six expected identities are separate from the current effective membership. The readiness block reports availability, provenance when available, and whether live inference is verified. Synthetic CPU evidence always reports live inference unverified. A status request returns 503 if authoritative discovery cannot be captured.
- `POST /command` accepts the authority incarnation, unique command ID, intent (NO_CHANGE or ENABLE_D2), expected generation, expected epoch, and expected group digest. It preserves the backend receipt, including original outcome and replay indication. Preflight rejection records identify the refused condition and whether the backend was reached.
- Invalid credentials return 401, unsupported methods 405, and malformed commands 400. Conflicts return 409, unqualified readiness and shutdown return 503, and an accepted command or accepted replay returns 200. A command rejected by the authority retains that rejection on replay. Unauthenticated or malformed requests do not consume an ordering ID.

Example command body. Use the actual incarnation, generation, epoch and expected digest from the status response.

```json
{
  "AuthorityIncarnation": "<status.AuthorityIncarnation>",
  "ID": "manual-control-001",
  "Intent": "NO_CHANGE",
  "ExpectedGeneration": 4,
  "ExpectedEpoch": 0,
  "ExpectedDigest": "<status.Snapshot.ExpectedDigest>"
}
```

## Ordering, concurrency and shutdown

Each enabled Real run mints an authority incarnation during configuration. The loader builds its existing single authority from the injected metadata and starts at E0. There is no epoch recovery and the same configured runner cannot start a second control listener. The control wrapper refuses leader election to preserve the single-authority deployment assumption. The operator still owns replica-count enforcement.

Commands are serialized per runner for receipt attribution. The transport assigns Sequence at its admission gate, the authority commits under the existing discovery fence, and EffectiveSequence identifies an accepted backend operation in that order. A replay keeps its original effective sequence and reports Applied=false even if the retained original backend receipt has Changed=true. Ordering is independent of the HTTP response time. Preflight refusals do not reserve the command ID in the backend. This order is local to one Real authority incarnation and has no asserted numerical correspondence to Hosted event ordinals.

The lifecycle binds the listener synchronously before serving, returns and logs explicit startup failures, and closes on cancellation or manager termination at the beginning of the inference drain. Unexpected listener failure cancels the runner. The final admission check rejects commands after cancellation, including a command canceled while validating evidence. A synchronous commit already admitted at that boundary may finish while the listener closes. Shutdown waits for the serving loop and any admitted commit. Restart creates a new incarnation and rejects commands carrying the old one.

## Verified CPU behavior

The listener's authority pointer is the exact authority of the real configuration loader's research binding. In both prefill-first and decode-first configurations, NO_CHANGE returned the authority's E0 receipt and ENABLE_D2 committed E1 with a valid synthetic witness. A pre-commit request capture retained E0; a new request saw E1 and both D2 candidates. An existing bound D1 request retained the same profile results and scheduling-result object across the commit. These are request-control observations. No real model invocation or KV transfer was required for these tests.

Eight simultaneous deliveries of one command produced one commit and seven replays, with eight distinct delivery orders. Two different treatment IDs against E0 produced one commit and one epoch conflict. Invalid or partial witnesses, stale generation and epoch, wrong digest, wrong incarnation, and command-ID conflict were refused. Deleting D2 discovery membership during the synthetic readiness callback caused a backend generation conflict and left E0 unchanged. A cancellation injected during witness validation reached the final shutdown guard and left E0 unchanged. The separate loopback shutdown test proved that the listener closed, its port could be rebound, and a new runner started at E0 with a different incarnation.

The stock Real path rejects an injected CPU readiness callback at the production bootstrap boundary. The CLI also rejects opt-in without bootstrap and with leader election. CPU tests supply the synthetic witness through a private fixture dependency. The test-owned readiness validates against the captured G/E, expected rank identities and provenance. The accepted RequestPath independently checks readiness at request capture. Future deployment requires an authoritative Kubernetes/bootstrap provider and a qualified inference-readiness source that validates live engine incarnation, full group membership, freshness and fencing. Then test single-replica CLI startup, status and no-change with missing readiness, and treatment against a complete qualified group in a separately approved local integration gate.

## Evidence and reproducibility

The bundle contains the incremental patch, exact before and after source hashes, checkout receipts, CLI build metadata, the complete command/stdout/stderr records, and the current normal and race HTTP receipt streams. The initial CPU test attempt could not open loopback under default permissions. The authorized retry succeeded. An initial CLI check omitted the required endpoint-target-ports flag and stopped at existing flag validation. The final executable checks include both rank ports and prove the intended explicit refusals.

Run `python3 verify.py` from the extracted review ZIP to check the inventory, the incremental patch, and the retained receipts without the Go workspace. COMMANDS.md records the offline execution environment. REAL_CPU_RECEIPTS_NORMAL.json includes full command/status request and response examples with synthetic provenance. Go module graph and lock receipts match the accepted Hosted baseline. The accepted Hosted pair is included for comparison. Current normal and race runs re-exercised that pair and matched its retained result. Broad regression remains PARTIAL from the accepted TestINV1_NoInlineClusterConservationSums failure. The broad selection was not rerun for this increment.

The CPU proof covers local Real command transport and authority integration. Real bootstrap and live vLLM readiness, deployment, physical KV-transfer preservation, GPU fidelity and full Real/Hosted parity remain open. M1-002 remains IN_PROGRESS. G0 remains unapproved.

## Acceptance mapping

| Check | Executed evidence |
| --- | --- |
| Default off, private credential, invalid startup and bind failure | TestRealResearchControlDefaultAndStartup, TestRealResearchControlAuthorizationAndLiveReadiness, and final executable refusal commands |
| Exact shared authority, control E0, treatment E1, old binding and pre-commit capture | TestRealResearchControlEpochBindingsAndReplay for both configured stage orders |
| Readiness refusal, stale G/E/digest/incarnation and discovery fencing | TestRealResearchControlAuthorizationAndLiveReadiness, TestRealResearchControlRejectsStaleAndInvalidWitnesses and TestRealResearchControlFencesDiscoveryAfterWitness |
| Concurrent replay and distinct contenders | TestRealResearchControlConcurrentCommands and TestRealResearchControlCompetingIDs |
| Listener closes, late command refused, fresh E0 incarnation | TestRealResearchControlShutdownDuringWitness and TestRealResearchControlShutdownAndNewIncarnation |
| Existing behavior with research control off | TestRunWithFileDiscovery_Smoke, the TestServeWithDrain selection and prior Hosted C/T replay |

The final normal and race selections each report 195 top-level passes, including nine new tests, with zero failures and one skip. The skip is the legacy child-process test helper. The separately selected Hosted intervention subprocess replay ran and passed. The race logs contain zero race reports.
