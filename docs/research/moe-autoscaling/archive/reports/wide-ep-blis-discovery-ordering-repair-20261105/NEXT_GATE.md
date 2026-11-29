# Proposed next bounded increment

Recommend an atomic eligibility-authority kernel first, before a network control adapter or operational EPP deployment. This is a proposal requiring separate owner approval.

## Proposed four-file kernel scope

1. pkg/epp/datastore/datastore.go
2. pkg/epp/datastore/datastore_test.go
3. pkg/epp/framework/plugins/requestcontrol/screener/groupeligibility/authority.go (new)
4. pkg/epp/framework/plugins/requestcontrol/screener/groupeligibility/authority_test.go (new)

Proposed ceiling: eight engineer-hours, including tests and review. Preserve all accepted source, interface behavior, dependency locks and evidence. No HTTP/control ingress, picker, runner/sidecar/host wiring, Kind or GPU execution in this increment.

Implement only a reviewed datastore-generation fence plus a typed in-process authority kernel. It should hold immutable expected group membership, authority/provider incarnation, eligibility version and commit/capture receipts; initially D2 is excluded. Treat both no-change and treatment intents through the same kernel method, without exposing a network API. No requirement to invent production timestamps, source freshness or native readiness proof.

Required CPU checks:

- Complete exact two-rank current identity evidence or explicit refusal; partial, missing, duplicate, wrong-incarnation and unverified input rejected.
- A discovery write between validation and commit cannot publish an invalid admitted group.
- A request capture concurrent with commit receives one whole E/G tuple; no mixed epoch across its retained role views.
- Expected-epoch/generation conflicts fail explicitly; old immutable records remain unchanged.
- Source/provider incarnation and unsupported readiness/freshness remain distinguishable from metadata equality.
- Deterministic forced interleavings, race-detector evidence where supported, complete raw logs and mutation checks.

Stop if correct locking requires another writable file, new discovery infrastructure, altered metadata schemas, scheduler/sidecar behavior or unsupported callbacks. Do not add global registries or silently accept historical snapshots. Define the lock order and non-reentrancy boundary before editing.

## Following registration/parity increment

After kernel review, separately scope its RequestHeaderProcessor/Screener/Admitter/PreRequest integration, typed provider injection through existing runner/plugin boundaries, restricted profile composition and embedded policy admission. Inspect the exact files then; the current Handle has no snapshot provider, so registration parity cannot be inferred from common source.

That increment must demonstrate both role orders, shared immutable capture, complete composed membership, stale/partial cache rejection and preservation of existing bindings. A deterministic role picker and manual transport remain separate approvals. These steps can later be combined only with an explicitly reviewed exact allowlist and budget. No subsequent increment was started here.
