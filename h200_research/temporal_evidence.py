"""Offline joins for temporal store, physical qualification and measured replay."""
from collections import Counter, defaultdict
from pathlib import Path
import re

from next_persistence.contract import ATOL

from .analysis import read_jsonl, summarize
from .contract import digest, require
from .operator_archive import sha256


def native_events(directory):
    root = Path(directory)
    return [row for name in ("scheduler-*.jsonl", "worker-*.jsonl", "strict-rank-*.jsonl")
            for path in sorted(root.rglob(name)) for row in read_jsonl(path)]


def index_requests(events):
    accepted, by_request = defaultdict(list), defaultdict(list)
    applied = set()
    for e in events:
        if e["event"] == "temporal_acceptance":
            accepted[e["cache_salt"]].append(e)
        if e["event"] == "output_applied":
            applied.add(e["submission_id"])
        rid = e.get("request")
        if isinstance(rid, str):
            by_request[rid].append(e)
    return accepted, by_request, applied


def request_events(index, ident, group, rank):
    by_salt, by_request, _ = index
    accepted = by_salt.get(ident, ())
    require(len(accepted) == 1 and accepted[0]["group"] == group and accepted[0]["dp_rank"] == rank,
            f"{group}/{rank}: missing or ambiguous native ownership for {ident}")
    receipt = accepted[0]
    return receipt, by_request[receipt["request"]]


def layouts(events, group):
    rows = [e for e in events if e["event"] == "temporal_layout" and e.get("group") == group]
    require(len(rows) == 2 and {e["dp_rank"] for e in rows} == {0, 1}
            and rows[0]["groups"] == rows[1]["groups"] and all(e["hash_tokens"] == 1 for e in rows),
            f"{group}: missing coherent native layout")
    kinds = {g["kind"] for g in rows[0]["groups"]}
    require("MambaSpec" in kinds and any("AttentionSpec" in kind for kind in kinds),
            "hybrid attention/GDN geometry absent")
    return rows[0]["groups"]


def applied_grants(index, grants):
    require(grants and all(e["submission_id"] and e["submission_id"] in index[2] for e in grants),
            "scheduler grants lack native output-application receipts")


def seal_store(config, corpus, references, events, store):
    require(references["config_sha256"] == digest(config)
            and references["corpus_sha256"] == digest(corpus), "producer does not match the frozen experiment")
    layout = layouts(events, "p")
    wanted = {g["group"] for g in layout}
    submitted = {(e["observer_instance"], e["job_identity"]) for e in events
                 if e["event"] == "fs_submitted" and e["direction"] == "store"}
    completions = [e for e in events if e["event"] == "fs_completed" and e["direction"] == "store"]
    finished = {(e["observer_instance"], e["job_identity"]) for e in completions}
    require(submitted == finished and all(e["success"] for e in completions), "filesystem stores incomplete or failed")
    index = index_requests(events)
    receipts = {}
    snapshot = {}
    root = Path(store).resolve(strict=True)
    for row in corpus["rows"]:
        ident, rank, length = row["id"], row["rank"], len(row["prompt_ids"])
        ref = references["rows"][ident]
        accepted, observed = request_events(index, ident, "p", rank)
        require(accepted["prompt_tokens"] == length and ref["rank"] == rank
                and len(ref["tokens"]) >= 2 and ref["y1"] == ref["tokens"][0], "invalid producer evidence")
        grants = [e for e in observed if e["event"] == "temporal_grant"]
        applied_grants(index, grants)
        spans = [(e["position"], min(e["position"] + e["count"], length)) for e in grants if e["position"] < length]
        require(spans and spans[0][0] == 0 and spans[-1][1] == length
                and all(a[1] == b[0] for a, b in zip(spans, spans[1:])), f"{ident}: cold prompt coverage missing")
        files = [key for e in observed if e["event"] == "fs_completed" and e["direction"] == "store"
                 and e["success"] and e["bytes"] > 0 for key in e["keys"]]
        require({k["group"] for k in files if k["boundary"] == length} == wanted,
                f"{ident}: exact prompt-end file coverage incomplete")
        key_rows = {}
        for key in files:
            path = (root / key["path"]).resolve(strict=True)
            require(path.is_relative_to(root) and path.is_file() and path.stat().st_size > 0, "invalid native state file")
            file = snapshot.get(key["path"])
            if file is None:
                file = {"path": key["path"], "bytes": path.stat().st_size, "sha256": sha256(path)}
                snapshot[key["path"]] = file
            if key["boundary"] == length:
                key_rows[key["hex"]] = {**key, **file}
        receipts[ident] = {"rank": rank, "prompt_length": length, "keys": key_rows}
    return {"schema": "moe-temporal-store-v1", "status": "VERIFIED_EXACT_PROMPT_END",
            "config_sha256": digest(config), "corpus_sha256": digest(corpus),
            "reference_sha256": digest(references), "layout": layout, "files": snapshot, "rows": receipts}


def verify_release(config, store, release):
    require(store["config_sha256"] == digest(config) and store["status"] == "VERIFIED_EXACT_PROMPT_END",
            "missing producer state seal")
    require(release["node"] == config["nodes"]["primary"] and release["producer_absent"] is True
            and release["store_sha256"] == digest(store) and bool(release["reviewer"])
            and bool(release["producer_uid"]) and len(set(release["released_gpu_uuids"])) == 2
            and all(v.startswith("GPU-") for v in release["released_gpu_uuids"])
            and re.fullmatch(r"[0-9a-f]{64}", release["evidence_sha256"]),
            "missing reviewed producer/GPU release evidence")
    return {"schema": "moe-temporal-handoff-v1", "status": "REVIEWED_RELEASE", "config_sha256": digest(config),
            "store_sha256": digest(store), "release_sha256": digest(release)}


def verify_store(store, directory):
    root = Path(directory).resolve(strict=True)
    files = store["files"]
    require(files and store["status"] == "VERIFIED_EXACT_PROMPT_END", "no sealed files to verify")
    for name, receipt in files.items():
        path = (root / name).resolve(strict=True)
        require(path.is_relative_to(root) and path.is_file() and path.stat().st_size == receipt["bytes"]
                and sha256(path) == receipt["sha256"], f"sealed state file changed: {name}")
    return {"status": "SEALED_FILES_MATCH", "store_sha256": digest(store), "verified_files": len(files)}


def restore_case(store_row, index, ident, group, rank, y1, *, isolated=False):
    accepted, rows = request_events(index, ident, group, rank)
    n = store_row["prompt_length"]
    require(accepted["prompt_tokens"] == n + 1, "native consumer input differs from frozen prompt + Y1")
    grants = [e for e in rows if e["event"] == "temporal_grant"]
    applied_grants(index, grants)
    require(grants and all(e["position"] >= n and e["count"] > 0 for e in grants)
            and grants[0]["position"] == n and grants[0]["count"] == 1, "original prompt work or wrong initial grant")
    first, = [e for e in rows if e["event"] == "temporal_first_worker_input"]
    require(first["dp_rank"] == rank and first["position"] == n and first["count"] == 1
            and first["input_token"] == y1 and bool(first["submission_id"])
            and first["submission_id"] == grants[0]["submission_id"],
            "first worker input is not the producer Y1")
    if isolated:
        require(first["gdn"] and all(v == {"decode_tokens": 1, "prefill_tokens": 0}
                                     for v in first["gdn"].values()), "first GDN decode branch unverified")
    expected = store_row["keys"]
    disk = {k["hex"]: (k["path"], e["monotonic_ns"]) for e in rows if e["event"] == "fs_completed"
            and e["direction"] == "load" and e["success"] and e["bytes"] > 0 for k in e["keys"]}
    gpu = {k["hex"]: (k["path"], e["monotonic_ns"]) for e in rows if e["event"] == "gpu_job_completed"
           and e["direction"] == "load" for k in e["keys"]}
    require(all(key in disk and key in gpu and disk[key][0] == gpu[key][0] == value["path"]
                and disk[key][1] < gpu[key][1] < grants[0]["monotonic_ns"]
                for key, value in expected.items()), "exact filesystem-to-GPU restore chain missing")
    strict = [e for e in rows if e["event"] == "strict_lookup" and e["decision"] == "accept"]
    require(strict and all(e["rank"] == rank and e["floor"] == n and e["native_async_load"]
                           and e["local_tokens"] == 0 and e["native_external_tokens"] == n for e in strict),
            "strict native lookup at complete prompt boundary unverified")
    elapsed = max(t for _, t in gpu.values()) - accepted["monotonic_ns"]
    require(elapsed > 0, "restore time order invalid")
    return {"status": "PASS", "rank": rank, "group": group, "original_tokens_recomputed": 0,
            "state_groups": sorted({v["group"] for v in expected.values()}),
            "native_accept_ns": accepted["monotonic_ns"], "native_gpu_ready_ns": max(t for _, t in gpu.values()),
            "native_accept_to_gpu_ready_ns": elapsed, "first_worker_input": first}


def qualify_state(config, store, references, clients, logs):
    require(store["config_sha256"] == digest(config) and store["reference_sha256"] == digest(references)
            and clients["corpus_sha256"] == store["corpus_sha256"], "qualification inputs drifted")
    expected = {(g, r) for g in ("d1", "d2") for r in (0, 1)}
    require({(x["group"], x["rank"]) for x in clients["rows"]} == expected, "rank coverage incomplete")
    for group in logs:
        require(layouts(logs[group], group) == store["layout"], "producer and consumer cache geometry differs")
    worker_rows = [e for group in logs.values() for e in group if e["event"] == "worker_initialized"]
    require(len(worker_rows) == 4 and len({x["gpu_uuid"] for x in worker_rows}) == 4
            and {(x["group"], x["dp_rank"]) for x in worker_rows} == expected
            and all("H200" in x["gpu_name"] and x["ep_world_size"] == 2 for x in worker_rows), "four H200 rank identities unverified")
    results = {}
    indexes = {group: index_requests(events) for group, events in logs.items()}
    for row in clients["rows"]:
        ident, group, rank = row["id"], row["group"], row["rank"]
        ref = references["rows"][ident]
        require(row["tokens"] == ref["tokens"][1:] and row["finish_reason"] == ref["finish_reason"]
                and len(row["logprobs"]) == len(ref["logprobs"]) - 1
                and all(abs(a-b) <= ATOL for a, b in zip(row["logprobs"], ref["logprobs"][1:], strict=True)),
                "reference suffix or termination mismatch")
        results[ident] = restore_case(store["rows"][ident], indexes[group], ident, group, rank, ref["y1"], isolated=True)
    return {"schema": "moe-temporal-q-state-v1", "status": "STATE_PASS",
            "config_sha256": digest(config), "store_sha256": digest(store), "cases": results,
            "mechanism_review": "REQUIRED: separate physical EP/kernel, DBO/EPLB and bounded observer evidence"}


def summarize_temporal(trace, events, logs, store, references, slo, start):
    result = summarize(trace, events, slo, [e for rows in logs.values() for e in rows])
    bindings = [e for e in events if e["event"] == "submitted"]
    require(len(bindings) == len({e["request_id"] for e in bindings}), "duplicate bindings")
    restorations = {}
    indexes = {group: index_requests(rows) for group, rows in logs.items()}
    for bound in bindings:
        group, rank, ident = (bound[k] for k in ("group", "rank", "corpus_id"))
        require(group != "d2" or bound["eligibility_epoch"] == 1, "D2 received traffic at E0")
        try:
            restorations[bound["request_id"]] = restore_case(store["rows"][ident], indexes[group], ident, group,
                                                            rank, references["rows"][ident]["y1"])
        except (KeyError, ValueError) as error:
            restorations[bound["request_id"]] = {"status": "FAIL", "reason": str(error)}
    ready_queues = {}
    for group, rank in sorted({(e["group"], e["rank"]) for e in bindings}):
        timing = [restorations[e["request_id"]] for e in bindings if (e["group"], e["rank"]) == (group, rank)]
        deltas = Counter()
        for row in timing:
            if row["status"] == "PASS":
                deltas[row["native_accept_ns"]] += 1
                deltas[row["native_gpu_ready_ns"]] -= 1
        outstanding = 0
        trajectory = []
        for timestamp, delta in sorted(deltas.items()):
            outstanding += delta
            trajectory.append({"native_monotonic_ns": timestamp, "verified_states_pending": outstanding})
        ready_queues[f"{group}:{rank}"] = {"observed": sum(r["status"] == "PASS" for r in timing),
                                            "planned_for_rank": len(timing), "trajectory": trajectory}
    intervals = []
    for period in trace["periods"]:
        a, b = (start + period[k] for k in ("start_offset_ns", "end_offset_ns"))
        in_window = [e for e in events if a <= e["monotonic_ns"] < b]
        counts = Counter(e["event"] for e in in_window)
        chunks = [e.get("token_ids") for e in in_window if e["event"] == "output_chunk"]
        duration = (b - a) / 1e9
        normal = sum(e.get("status") == "NORMAL" for e in in_window)
        tokens = sum(map(len, chunks)) if all(isinstance(c, list) for c in chunks) else None
        cohort = [restorations[e["request_id"]] for e in bindings if e["phase"] == period["name"]]
        intervals.append({**period, "client_event_counts": dict(counts),
                          "normal_completions": normal, "completions_per_second": normal / duration,
                          "delivered_new_tokens": tokens, "delivered_new_tokens_per_second": tokens / duration if tokens is not None else None,
                          "cohort_native_accept_to_gpu_ready_ns": [e["native_accept_to_gpu_ready_ns"]
                                                                   for e in cohort if e["status"] == "PASS"]})
    result.update(periods=intervals, restorations=restorations, native_restore_queues=ready_queues,
                  decode_only_valid=(len(bindings) == result["planned"] == result["normal"]
                                     and result["accounting"] == "PASS"
                                     and all(r["status"] == "PASS" for r in restorations.values())))
    return result


def compare_arms(control, treatment):
    c, t = control["run"], treatment["run"]
    require(control["decode_only_valid"] and treatment["decode_only_valid"]
            and (c["arm"], t["arm"]) == ("control", "treatment")
            and c["activation_offset_ns"] is not None and c["activation_offset_ns"] == t["activation_offset_ns"]
            and control["trace_sha256"] == treatment["trace_sha256"]
            and c["checkpoint"]["config_sha256"] == t["checkpoint"]["config_sha256"]
            and c["checkpoint"]["inputs"]["store"] == t["checkpoint"]["inputs"]["store"],
            "valid runs with the same state, configuration, calendar and intervention boundary required")
    admitted = sum(r["group"] == "d2" for r in treatment["restorations"].values())
    require(admitted > 0 and all(r["group"] == "d1" for r in control["restorations"].values()),
            "real D2 admission contrast absent")
    deltas = []
    for a, b in zip(control["periods"], treatment["periods"], strict=True):
        require(a["name"] == b["name"], "period labels differ")
        output_delta = None
        if a["delivered_new_tokens_per_second"] is not None and b["delivered_new_tokens_per_second"] is not None:
            output_delta = b["delivered_new_tokens_per_second"] - a["delivered_new_tokens_per_second"]
        deltas.append({"period": a["name"],
                       "output_tokens_per_second_delta": output_delta,
                       "completed_requests_per_second_delta": b["completions_per_second"] - a["completions_per_second"]})
    return {"status": "MATCHED_DESCRIPTIVE_COMPARISON", "d2_restorations": admitted, "period_deltas": deltas,
            "scope": "fresh state snapshots, placement, shared resources and repeat validity require physical receipts"}
