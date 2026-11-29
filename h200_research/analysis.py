"""Evidence completeness and descriptive outcomes; no automatic scaling signal."""
import collections
import json
from pathlib import Path

from .contract import require, validate_slo
from .observations import mechanism_coverage


def read_jsonl(path):
    return [json.loads(line) for line in Path(path).read_text().splitlines() if line.strip()]


def summarize(trace, events, slo, native_events=()):
    validate_slo(slo)
    expected = {r["request_id"] for r in trace["arrivals"]}
    terminals = collections.defaultdict(list)
    by_id = collections.defaultdict(list)
    for row in events:
        if row.get("request_id"):
            by_id[row["request_id"]].append(row)
        if row["event"] == "terminal":
            terminals[row["request_id"]].append(row)
    rows = []
    for rid in sorted(expected):
        ev = by_id[rid]
        sent = next((r for r in ev if r["event"] == "submitted"), None)
        chunks = [r for r in ev if r["event"] == "output_chunk"]
        term = terminals.get(rid, [])
        n = (term[0].get("usage") or {}).get("completion_tokens") if len(term) == 1 else None
        precise = bool(chunks) and all(isinstance(r.get("token_ids"), list) and len(r["token_ids"]) == 1 for r in chunks) and n == len(chunks)
        normal = len(term) == 1 and term[0]["status"] == "NORMAL" and isinstance(n, int) and n > 0
        ttft = (chunks[0]["monotonic_ns"] - sent["monotonic_ns"]) / 1e9 if sent and chunks else None
        tpot = (chunks[-1]["monotonic_ns"] - chunks[0]["monotonic_ns"]) / ((n - 1) * 1e9) if precise and n > 1 else None
        passed = None
        if not normal:
            passed = False
        elif slo["approved"]:
            known_failure = (ttft is not None and ttft > slo["ttft_seconds"]) or (tpot is not None and tpot > slo["mean_tpot_seconds"])
            passed = False if known_failure else (True if ttft is not None and tpot is not None else None)
        rows.append({"request_id": rid, "normal": normal, "generated_tokens": n,
            "ttft_seconds": ttft, "mean_tpot_seconds": tpot,
            "token_timing": "SINGLE_TOKEN_DELIVERY" if precise else "UNKNOWN_COALESCED_OR_ABSENT_IDS",
            "slo_pass": passed, "terminal_count": len(term),
            "send_lateness_seconds": (sent["monotonic_ns"] - sent["planned_ns"]) / 1e9 if sent else None,
            "e2e_seconds": (term[0]["monotonic_ns"]-sent["monotonic_ns"])/1e9 if sent and len(term)==1 else None})
    missing = sorted(expected - terminals.keys())
    duplicate = sorted(r for r, values in terminals.items() if len(values) != 1)
    orphan = sorted(terminals.keys() - expected)
    coverage = mechanism_coverage(native_events)
    # Event presence is only collection coverage; it is not a validated causal join.
    return {"schema": "moe-e0-analysis-v1", "planned": len(expected),
            "normal": sum(r["normal"] for r in rows), "requests": rows,
            "missing": missing, "duplicates": duplicate, "orphans": orphan,
            "accounting": "PASS" if not (missing or duplicate or orphan) else "FAIL",
            "client_invalid": any(r.get("status") == "NOT_SUBMITTED" for r in events),
            "goodput": {"status": "BOUNDED_UNKNOWN" if slo["approved"] else "UNDEFINED_UNAPPROVED_SLO",
                        "known_slo_completions": sum(r["slo_pass"] is True for r in rows),
                        "unknown_slo_outcomes": sum(r["slo_pass"] is None for r in rows),
                        "denominator": len(expected)},
            "mechanism_coverage": coverage, "mechanistic_validity": "PARTIAL_UNVERIFIED_JOINS",
            "pressure_cause": "UNCLASSIFIED; use correlated native branches and physical dependencies",
            "notes": ["No threshold/signal fitted", "No claim of D2 benefit or steady-state capacity",
                      "Native observation event presence does not certify identity/critical-path joins"]}


def qualification(config, probes, native_events, runtime_probes):
    workers = [e for e in native_events if e.get("event") == "worker_initialized"]
    wanted = {"p", "d1"} if config["stage"] == 1 else {"p", "d1", "d2"}
    membership = {(r.get("group"), r.get("dp_rank")) for r in workers}
    expected = {(g, rank) for g in wanted for rank in (0, 1)}
    uuids = [r.get("gpu_uuid") for r in workers]
    pairs = {(r.get("prefill_rank"), r.get("decode_group"), r.get("decode_rank")) for r in probes}
    expected_pairs = {(p, d, rank) for d in wanted - {"p"} for p in (0, 1) for rank in (0, 1)}
    pair_ids = [r.get("request_id") for r in probes]
    checks = {
        "exact_rank_membership": membership == expected and len(workers) == len(expected),
        "distinct_full_h200": len(uuids) == len(set(uuids)) == len(expected) and all(
            isinstance(u, str) and u.startswith("GPU-") for u in uuids)
            and all("H200" in r.get("gpu_name", "") and r.get("ep_world_size") == 2 for r in workers),
        "runtime_import_probes": len(runtime_probes) == len(wanted) and all(r.get("status") == "IMPORT_PROBE_PASS" for r in runtime_probes),
        "forced_pair_receipts": pairs == expected_pairs and len(probes) == len(expected_pairs)
            and len(set(pair_ids)) == len(pair_ids) and all(pair_ids)
            and all(r.get("http_status") == [200, 200] and
                    (r.get("decode_response", {}).get("usage", {}).get("completion_tokens") or 0) > 0 for r in probes),
    }
    # Do not promote HTTP success and class metadata to remote READ or collective proof.
    structural_pass = all(checks.values())
    checks.update({"request_correlated_completed_read": None,
                   "actual_ep_kernel_dependency": None,
                   "hybrid_state_continuation": None,
                   "gateway_sidecar_path": None,
                   "graph_dbo_routing_attribution": None})
    return {"schema": "moe-qualification-v1", "status": "PARTIAL" if structural_pass else "BLOCKED",
            "checks": checks, "config_sha256": __import__("h200_research.contract", fromlist=["digest"]).digest(config),
            "missing": [k for k, v in checks.items() if not v],
            "notes": ["null means UNVERIFIED, false means a failed structural check; neither is a zero observation",
                      "The current bounded collector cannot certify these links from HTTP/counters alone",
                      "No production ENABLE_D2 or E0 discovery release is issued"]}
