# Deterministic per-role picker review

PASS for the configured CPU increment. Broad regression remains PARTIAL because the independently reproduced INV1 baseline failure persists. M1-002 is IN_PROGRESS and G0 is unapproved.

The Real runner fixture and actual BLIS-hosted gateway use the same research-rank-picker declaration. Both sealed profiles reference it, and the loader constructs a separate cursor for each role within that router incarnation. The new path receives the final guarded endpoint slice before the score map or Hosted shuffle.

## Policy and lifecycle

The picker orders validated candidates by logical group and rank. Prefill uses P, while decode orders D1 before D2. Each candidate must match its frozen authority metadata, including the exact IP and port, rank, Pod identity and incarnation. Group/rank is unique in the authority configuration, and exact address validation prevents ambiguous ordering. Bootstrap also rejects malformed IP/port representations, scoped addresses and duplicate addresses after IPv4-mapped normalization.

Each cursor starts at zero. The selection index is the current cursor modulo the current candidate count. A successful role selection advances that cursor once, including a selection from a singleton set. A later profile or dispatch failure does not roll that selection back. A valid set change keeps the cursor position and applies it to the new set. A repeat rank across a membership change is possible under this rule. Invalid candidates and a missing request fail without a selection or cursor advance. The bounded counter refuses exhaustion before wrapping. A fresh router incarnation starts with two fresh cursors.

The existing sealed profile returns an already selected result before running any filter or picker. The Real fixture reuses its first binding after a discovery generation change and verifies the original result object and the subsequent cursor sequence. The guard remains responsible for eligibility and D2 completeness. The new picker independently refuses a residual single D2 rank at its input boundary. The accepted guard can remove invalid D2 membership or normalize repeated input before that boundary.

## Supported configuration and fences

The supplied prefill-first.yaml and decode-first.yaml were exercised with the configured loader. Each role references the same declaration without parameters. The existing research bootstrap and experimental-plugin flag are required. The Real fixture injects typed bootstrap and synthetic discovery. Hosted passes its accepted staged E0 bootstrap through pkg/embed.New. Both fixtures disable the endpoint-subset filter and use ports 8000 and 8001.

The loader refuses this picker outside sealed research profiles, duplicate declarations, mixed picker types across roles and picker parameters. Arbitrary scorers and extra request hooks remain refused by the sealed research loader. Ordinary profiles and legacy research configurations can still use their existing picker, including explicit MaxScore. Invalid rank identity, unsupported metadata, repeated picker input identities and partial D2 fail closed.

The accepted E0 audit describes the discovery fence, role filters, utilization filter, private completeness guard, bootstrap and parser dependencies. This increment uses the same closure through the final guard. The configured endpoint implementations expose in-memory metadata. Existing filter telemetry and filtering remain in their prior paths. After filtering, PickUnscored receives the original slice and uses identity comparisons and a local sort. It has no runtime context, scored inputs, producer callbacks or external calls. The mutex protects only cursor selection and increment, and the per-request receipt is stored after releasing it. The Hosted single-baton closure contains no yield while the cursor lock is held. The policy layers permit this audited picker and the binding still passes through the existing E0 loader checks.

The gateway test asserts that the scheduler-map-order random stream was never opened. Routing, background work, completion and shutdown finish in both stage orders with zero pending requests and zero live coroutines. Replay matches the full decision records and request timings for the same input order. The race test verifies 96 concurrent selections against their linearized cursor positions. Different concurrent arrival orders can assign different positions to requests.

## Observed CPU behavior

RANK_RECEIPTS.json retains 48 actual Hosted gateway decisions with their source lines and 24 Real role receipts. The first six requests of each Hosted replay match the corresponding Real script in both stage orders, giving 48 matched role receipts across both repeats. The comparison covers cursor, canonical candidate identities and exact selected address on those equivalent sequences. The 48 legacy MaxScore E0 decisions also match the accepted run.

The Qwen compatibility .31 CPU fixture exercised the new picker and the existing MaxScore configuration. In the new configuration cp002-00 used P instance_0 and D1 instance_2, and cp002-01 used P instance_1 and D1 instance_3. Both ranks share their group's IP and use their own ports. Both D2 engines stayed resident with their original simulated allocations and zero usage and steps. Capacity, timing and readiness in these receipts are from the CPU simulation.

| Verification | Result |
|---|---|
| Selected normal regressions | 174 PASS and 1 intentional helper SKIP |
| Same selection with race detector | 174 PASS and 1 intentional helper SKIP, zero race reports |
| Full scheduling package in normal and race modes | 29 PASS in each mode, including one overlapping function from the selection |
| Broad core packages | 574 PASS, 1 known FAIL, 2 SKIP |
| Known failure | TestINV1_NoInlineClusterConservationSums at the preserved pd_inflight_accounting_test.go:245 |
| Pure picker cases | All 24 permutations of the four-rank decode slice, interleaved role cursors, changing sets, malformed/duplicate/partial rejection and concurrent linearization |

COMMANDS.md and RESULTS.json include the exact pinned offline Go commands, stdout/stderr paths by command label and statuses. The first configured-loader test reproduced the unregistered-picker failure. A subsequent compile attempt exposed an untyped switch binding and was corrected. Existing accounting warnings remain in the raw regression logs. Broad PASS is not claimed.

## Incremental scope and hashes

The 12-file allowlist covers eight router files, three BLIS files and one additive schema development file. Source and lock validation covers 2,187 pre-existing hashes, with modifications confined to the allowlist. The accepted authority, RequestPath, discovery, engine and model sources match their recorded hashes. The host and router heads remain 5281fc964fb6053af40ffea24ddb3307374f1943 and 3ee50d490cd99a5c7c1046b2171f4602e4c133b2. The native library head is 99d3fd73d0814bfcb54ff263d7f79accbaccba2e. The existing external workspace selects the same 373 module identities. The v0.8.0 schema development patch adds an optional typed receipt to HostedEligibilityV1.

| File | Final SHA-256 |
|---|---|
| `host/cmd/wide_ep_blis_static_topology_test.go` | `2ccfe6fae13fbd11cec345322b21f65e38a76dd5e9391a4a3b1b9568b807b516` |
| `host/sim/llmd/hosted_eligibility_test.go` | `01291bf1f5ba95a982425d37ba72c4bb22588c1d1807217e6713535eb16eee12` |
| `host/sim/llmd/support.go` | `7463a14252b2bd16870a176f14e7625c641cb9f9256f397838c6edbcf9349f19` |
| `router/cmd/epp/runner/research_eligibility_test.go` | `a12bed4b18b83fb7fd4914e82106dce4288bd76b868af340e71c8603b267710d` |
| `router/cmd/epp/runner/runner.go` | `613d2ef52b895a75283c24d2cc34d75a4d06072e000e1ee4d29259f2d44ee7e4` |
| `router/pkg/embed/route.go` | `12c14d0c730cdf4f2f724225c9ed49484fb6307eea85b6094fb4aedc306881a8` |
| `router/pkg/embed/support.go` | `4e7fca2bdbf38623d93e6386310af8c5dfdcd2809998817b9471f92e68ba8c57` |
| `router/pkg/epp/framework/plugins/requestcontrol/screener/groupeligibility/rank_picker.go` | `5c66920d7d363e0977bc0da23c68fc8953424693b949a52283ddb9260798cfc6` |
| `router/pkg/epp/framework/plugins/requestcontrol/screener/groupeligibility/rank_picker_test.go` | `c09ed54858f8d823b9b2dd24b499619cdaf131017e03753b286b71853c08346a` |
| `router/pkg/epp/framework/plugins/requestcontrol/screener/groupeligibility/registration.go` | `d37db57ad909e74f39826cf6a5168c95da3f090becf3e404b32e88c1cfff369b` |
| `router/pkg/epp/scheduling/scheduler_profile.go` | `cbca4c0d62fca50cc346f29594dcb78a48436a38decc16903a999bfd17b11d0c` |
| `schema/embed/embed.go` | `6779895f821f2ae7f27700e0e71150ff5168d8f0b5e0fc4e5c8fd6659e392234` |

## Requirements before E0 to E1 execution

E1 needs an approved command/status transport and a replayable event contract for the authority incarnation, provider, generation, epoch and intent. It needs qualified D2 readiness evidence for both ranks, including a Hosted source whose callback closure can run safely under the discovery fence. The live Real bootstrap remains a separate qualification. A control/treatment gate must verify the actual transition receipts, preservation of in-flight E0 bindings, cursor continuation and complete D2 candidate membership after activation. The current comparison covers scripted CPU selection behavior.

The conservative elapsed-work proxy is 0.5 of the 8-hour ceiling, including an initial preflight allowance. The increment stops for owner review.
