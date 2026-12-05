"""Frozen open-loop input calendar. No future routing/output information."""
import copy
import math

from .contract import MODEL, MODEL_REVISION, digest, require


def freeze(corpus, mode, rates, seconds, *, max_requests, seed=1525, unique=False, drain_seconds=0):
    require(corpus.get("schema") == "moe-corpus-v1" and corpus["model"] == MODEL
            and corpus["tokenizer_revision"] == MODEL_REVISION, "unqualified corpus/tokenizer")
    require(mode in ("E0-A", "E0-B", "pilot", "temporal"), "unknown workload")
    require(len(rates) >= 1 and all(math.isfinite(r) and r > 0 for r in rates), "explicit positive offered rates required")
    require(0 < seconds <= 300 and max_requests > 0, "invalid bounded duration/population")
    require(0 <= drain_seconds <= 300, "invalid drain interval")
    rows = [r for r in corpus["rows"] if r["mode"] == ("E0-A" if mode == "pilot" else mode)]
    require(rows and all(r["prompt_ids"] and r["max_tokens"] > 0 for r in rows), "empty/invalid corpus")
    if mode == "E0-A":
        require(len({len(r["prompt_ids"]) for r in rows}) == 1, "E0-A requires equal prompt length")
    periods, arrivals = [], []
    start = 0
    for index, rate in enumerate(rates):
        duration = round(seconds * 1e9)
        periods.append({"name": f"plateau-{index}", "start_offset_ns": start,
                        "end_offset_ns": start + duration, "offered_rps": rate})
        count = int(math.ceil(seconds * rate))
        for i in range(count):
            offset = start + round(i * 1e9 / rate)
            if offset >= start + duration:
                continue
            require(len(arrivals) < max_requests, "planned population exceeds reviewed safety budget")
            require(not unique or len(arrivals) < len(rows), "calendar would reuse a frozen request")
            row = rows[(len(arrivals) + seed) % len(rows)]
            arrivals.append({"request_id": f"h200-{mode.lower()}-{len(arrivals):06d}",
                             "offset_ns": offset, "phase": periods[-1]["name"],
                             "corpus_id": row["id"], "family": row["family"],
                             "prompt_ids": list(row["prompt_ids"]), "max_tokens": row["max_tokens"]})
        start += duration
    if drain_seconds:
        end = start + round(drain_seconds * 1e9)
        periods.append({"name": "drain", "start_offset_ns": start, "end_offset_ns": end, "offered_rps": 0})
        start = end
    result = {"schema": "moe-offer-trace-v1", "mode": mode, "seed": seed,
              "model": MODEL, "tokenizer_revision": MODEL_REVISION,
              "corpus_sha256": digest(corpus), "periods": periods, "arrivals": arrivals,
              "duration_ns": start, "generation": {"temperature": 0, "ignore_eos": False},
              "rate_interpretation": "operational offered rates; not saturation thresholds or a scaling signal"}
    result["sha256"] = digest(result)
    return result


def validate(trace):
    payload = {k: v for k, v in trace.items() if k != "sha256"}
    require(digest(payload) == trace["sha256"], "offered trace hash changed")
    require(trace["schema"] == "moe-offer-trace-v1" and trace["model"] == MODEL, "wrong trace/model")
    ids = [r["request_id"] for r in trace["arrivals"]]
    offsets = [r["offset_ns"] for r in trace["arrivals"]]
    require(len(ids) == len(set(ids)) and offsets == sorted(offsets), "duplicate/reordered offers")
    require(all(0 <= n < trace["duration_ns"] for n in offsets), "arrival outside horizon")
    require(trace["generation"]["ignore_eos"] is False, "natural stopping changed")
    return copy.deepcopy(trace)
