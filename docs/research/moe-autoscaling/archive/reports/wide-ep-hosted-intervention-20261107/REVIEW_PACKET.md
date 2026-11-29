# Hosted eligibility command transport and first E0→E1 intervention

The bounded CPU fixture uses Qwen3-30B-A3B, native compatibility 0.31, and the configured Hosted EPP loader, accepted Authority and RequestPath, and deterministic per-role picker. Each trial starts with three logical Pods and six native rank engines. The eight offers, seed 71, sampler, initial discovery and resource records are identical across the two arms. The command at simulated microsecond 1,000 is the intervention.

## Scope and provenance

The incremental source patch covers ten files across BLIS, router and the isolated schema module. The existing `embed.Router` interface is unchanged. `HostedEligibilityControllerV1` is optional and applies the existing serial call rule. Both intents reach the same Hosted command adapter and, with valid provenance, the same `Authority.Commit`. The adapter journals delivery timestamps for authority receipts. The authority still owns admission, replay, and epoch transitions. Native source, authority code, picker algorithm, queue ordering, module locks, and the CP-001 fixture were preserved. The before and after source bytes and hashes are in this bundle.

Bootstrap and readiness use explicit synthetic simulator identities. At delivery, the gateway samples all six bound engine instances, checks their current registration and routability, rejects warming engines, and checks expected positive rank-local KV capacity. The router compares all six witnesses to the boot identities and checks unique exact addresses. The engine-backed witness is synthetic. At request entry, the same mechanism supplies the accepted RequestPath readiness callback with immutable context values. D2 stays out of the route if its witnesses cannot be established. The opted-in gateway aborts the run if a routing decision yields across simulation events. This is a bounded synchronous experiment configuration.

The external offline workspace links the selected local router, blis-schemas v0.8.0 with unpublished additive changes, and blis-vllm v0.32.0 with the accepted local source patch and a compatibility 0.31 fixture configuration. `cli-build-info.stdout` proves the actual built binary's replacements. `MODULE_RECEIPT.json` adds the source bases, binary SHA-256 and dependency comparison. The native engine module package version and selected compatibility-engine version are distinct.

## Event order and routing

BLIS schedules each eligibility command as a non-daemon callback at the existing request-event priority 2. The cluster already orders events by time, priority and insertion sequence. Discovery changes apply when their owning cluster event executes. A discovery update earlier in that order is visible to the command and request capture. A later update is not. The receipt ordinal counts relevant executed observations and is not the raw cluster heap sequence. All times below are simulation microseconds relative to Hosted startup.

| Time | Ordinal | Executed observation | Control | Treatment |
| --- | --- | --- | --- | --- |
| 0 | 9 | cp002-00 dispatches | D1 rank 0 | D1 rank 0 |
| 1000 | 10 | cp002-01 enters capture | G4/E0 | G4/E0 |
| 1000 | 11 | cp002-01 selects | D1 rank 1 | D1 rank 1 |
| 1000 | 12 | Command reaches authority | NO_CHANGE, E0→E0 | COMMITTED, E0→E1 |
| 1000 | 13 | cp002-02 enters capture | G4/E0 | G4/E1 |
| 1000 | 14 | cp002-02 selects | D1 rank 0 | D2 rank 0 |
| 1000 | 15 | cp002-01 dispatches | Original D1 rank 1 | Original D1 rank 1 |
| 1000 | 16 | cp002-02 dispatches | D1 rank 0 | D2 rank 0 |

The fixture has two unchanged P endpoints at ADDRESS_562ae54e8151:8000 and :8001. E0 decode candidates are ADDRESS_cbb122b02f23:8000 and :8001. E1 adds both ADDRESS_4e50f98a756e:8000 and :8001. Each rank retains one simulated GPU allocation. P has 4,096 rank-local KV blocks and each decode rank has 2,048. P and decode selections use the captured snapshot for both roles. Both cursors proceed from 1 to 2 across the command. The binding of cp002-00 was already dispatched and still in flight at commit. The binding of cp002-01 was captured and selected at E0 but dispatched after commit. Both retained their original D1 ranks. Selection, cluster handoff and terminal completion are distinguishable records.

All eight requests completed in each arm. Four treatment requests dispatched to D2, two per rank. No control request dispatched there. D2 retains both native rank engines and the same resource and KV capacity records throughout. Its ranks ran 48 lockstep steps each during treatment and zero during control. These modeled steps establish CPU execution under the tested configuration. They do not estimate physical work, goodput, or capacity gain.

## Rejections, replay and progress

The negative ordering trial runs a real command before the expected E0 capture and confirms that the boundary verifier detects the mistake. The duplicate trial sends the same treatment ID at time 1,001 and obtains a replay with the original effective event at time 1,000 and no new application. Sending the same ID with different intent at 1,002 returns COMMAND_ID_CONFLICT. The fixed-id receipt distinguishes original delivery, replay delivery and committed epoch. Preflight refusals that do not reach the authority do not reserve a command ID.

An earlier same-tick discovery event removes readiness of a D2 rank. The subsequent command refuses that live witness, records the advanced discovery generation and leaves D1 traffic at E0. Separate embed tests cover stale expected generation or epoch, wrong digest, incarnation mismatch, absent or unready synthetic witnesses, partial discovery and invalid event time. A cursor test separates an actual selection whose flight terminates before dispatch from a malformed request rejected before any selection. It verifies the next cursor and D1 fallback when the route witness is absent at E1.

The paired fixture repeats in-process and under fresh subprocesses. Each trial drains all requests and ends with zero live Hosted coroutines. The reproduced pair digest is ec5a1422ec9c39ca897bcf8079a6fab8af244ca3aa72a832c26e46b8281099d3. The C/T fixture uses prefill-first. Existing configured-picker and E0 regressions cover both supported profile stage orders. This is an event-ordered Hosted test, with no assertion that Real and Hosted discovery-generation numbers correspond.

## Review boundaries

The result covers in-process Hosted command delivery and a matched CPU eligibility intervention. Real loopback HTTP control/status, authoritative Real bootstrap and live readiness, full Real/Hosted parity, and empirical GPU or SLO-goodput prediction remain unvalidated. M1-002 remains IN_PROGRESS and G0 remains unapproved.

The broad core regression retains TestINV1_NoInlineClusterConservationSums. The failure identifies the same existing inline assertion at pd_inflight_accounting_test.go:245 as the accepted baseline. The complete broad stdout and stderr, skips and prior baseline excerpt are preserved.

## Reproduce or verify

Extract the review ZIP and run `python3 verify.py` from the extracted directory. The verifier reads SHA-256 inventory and source receipts, reconstructs the exact incremental patch from the before and after source bytes, matches raw JSON receipts to retained test logs, and checks boundary, cursor, dispatch and replay invariants. It requires no Go dependencies or original workspace. For execution, use the pinned source and local patches listed in PRECHECK.json, SOURCE_SHA256.json and MODULE_RECEIPT.json. COMMANDS.md contains the exact Go invocations, working directories, offline environment and exit codes. The offline cache and binary are external to the source checkouts.

## Executed CPU validation

| Selection | PASS | FAIL | SKIP | Exit |
| --- | ---: | ---: | ---: | ---: |
| Focused intervention and refusal | 6 | 0 | 0 | 0 |
| Selected normal regressions | 180 | 0 | 1 | 0 |
| Selected race regressions | 180 | 0 | 1 | 0 |
| Broad core | 577 | 1 | 2 | 1 |

Counts are top-level Go tests. The selected race run produced no race report. The new paired subprocess test ran and passed in both selected runs. The separate legacy TestDeterminism_ChildProcess helper is the selected skip. Both selected suites also exercised configured picker/E0, discovery, authority, registration, P/D and host-accounting regressions. The 48 existing Hosted E0 records, 48 configured Hosted picker records, and 24 configured Real picker records match the accepted prior normal run in order.

No host in-flight warning appeared in the focused run. Warning-line counts were 20 in selected normal, 22 in selected race and 40 in broad core. The prior corresponding counts were 15, 15 and 47. All current warning lines occur under existing regression test sections. The count variation was not diagnosed in this increment. BASELINE_COMPARISON.json preserves line-level receipts and RESULTS.json records the outcomes and raw log hashes.

Effort is estimated from elapsed time and a preflight allowance rather than a separate timesheet. See EFFORT.json.
