"""Offline evidence contract. Imports neither vLLM nor torch."""
import collections
import hashlib
import json
import math
from pathlib import Path

VLLM_REVISION = "db9527a46873454610df6dbedf79a36d6bf1a7f6"
MODEL = "tiny-random/qwen3-next-moe"
MODEL_REVISION = "f1b9c0ff6f26e829cba51151b9c62f66c7bbc503"
ATOL = 0.08  # predeclared absolute sampled-token log probability tolerance
CPU_TIER_BYTES = 128 * 1024**2  # per DP owner; not measured capacity
CASES = {"dp0-aligned": 0, "dp0-unaligned": 0, "dp1-aligned": 1, "dp1-unaligned": 1}
VARIANTS = {"baseline": (False, False), "control": (False, False), "A": (True, False),
            "B": (False, True), "C": (True, True)}
RESTORE_FLOOR = "min_required_cached_tokens"
FROZEN_PLAN_SHA256 = "052f3072a92dc9e3a983459a0b95c7e7ed6b7dffae74e75fd04a0fb3c619a7ce"


def require(condition, message):
    if not condition:
        raise ValueError(message)


def read(path):
    return json.loads(Path(path).read_text())


def write(path, value):
    path = Path(path)
    temp = path.with_suffix(path.suffix + ".tmp")
    temp.write_text(json.dumps(value, indent=2, allow_nan=False) + "\n")
    temp.replace(path)


def plan(layouts, vocab):
    import random
    require(set(layouts) == {0, 1} and layouts[0] == layouts[1], "different cache layouts on DP owners")
    layout = layouts[0]
    require(any(g["kind"] == "MambaSpec" and len(g["shapes"]) == len(g["dtypes"]) == 2
                for g in layout["groups"]) and any("AttentionSpec" in g["kind"] for g in layout["groups"]),
            "hybrid attention/recurrent convolution state not verified")
    require(layout["mamba_mode"] == "align", "expected native align mode")
    block = math.lcm(*(g["block"] for g in layout["groups"]))
    grain = layout["hash_tokens"]
    require(type(grain) is int and grain > 0 and block % grain == 0 and block >= 3
            and 2 * block + 9 <= 8192, "unsupported or over-budget native checkpoint span")
    cases = {}
    for index, (name, rank) in enumerate(CASES.items()):
        # Keep a full shared checkpoint strictly inside the prefill. Ending
        # at the next full boundary can prevent the native GDN split at B.
        tail = 1 if name.endswith("-aligned") else min(grain + 1, block - 1)
        cases[name] = {"rank": rank, "boundary": block, "hash_tokens": grain, "max_tail": tail,
                       "tokens": random.Random(1525 + index).sample(
                           range(32, min(vocab, 150000)), block + tail)}
    return cases


def frozen_plan(vocab, *, max_length):
    raw = Path(__file__).with_name("frozen_plan.json").read_bytes()
    require(hashlib.sha256(raw).hexdigest() == FROZEN_PLAN_SHA256, "frozen corpus differs from the physical baseline")
    cases = json.loads(raw)
    require({name: case["rank"] for name, case in cases.items()} == CASES, "frozen case ownership differs")
    require(all(0 < len(case["tokens"]) and len(case["tokens"]) + 8 <= max_length
                and all(type(token) is int and 0 <= token < vocab for token in case["tokens"])
                for case in cases.values()), "frozen corpus is unsupported by this model")
    return cases


def persisted_tail_keys(rows, prompt_length):
    completed = {key["hex"] for e in rows if e["event"] == "fs_completed"
                 and e["direction"] == "store" and e["success"] and e["bytes"] > 0
                 for key in e["keys"]}
    return {e["key"]: e["group"] for e in rows if e["event"] == "partial_store"
            and e["boundary"] == prompt_length and e["key"] in completed}


def check_case(name, expected, layout, outcomes, events, stored_files, *, variant="baseline", strict_restore=False):
    """Require per-request file-to-GPU joins in addition to output equivalence."""
    owner, n = expected["rank"], len(expected["tokens"])
    _, reuse_y1 = VARIANTS[variant]
    ids = {p: outcomes[p]["native_id"] for p in ("reference", "producer", "restore", "empty")}
    require(len(set(ids.values())) == 4, f"{name}: reused native request identity")
    for phase, ident in ids.items():
        rows = [e for e in events[phase] if e.get("request") == ident]
        accepted = [e for e in rows if e["event"] == "accepted"]
        input_length = n + int(reuse_y1 and phase in ("restore", "empty"))
        require(len(accepted) == 1 and accepted[0]["rank"] == owner
                and accepted[0]["prompt_tokens"] == input_length,
                f"{name}/{phase}: wrong native owner or request length")
        require(outcomes[phase]["rank_hint"] == owner and outcomes[phase]["finish_reason"] == "length"
                and not any(e["event"] == "invalid_gpu_blocks" for e in events[phase]),
                f"{name}/{phase}: abnormal controlled generation")
    target = outcomes["reference"]["tokens"]
    offset = int(reuse_y1)
    producer_count = 1 if variant == "baseline" else 2
    require(len(target) == 8 and target[offset:] == outcomes["restore"]["tokens"] == outcomes["empty"]["tokens"]
            and outcomes["producer"]["tokens"] == target[:producer_count], f"{name}: generated token mismatch")
    if reuse_y1:
        require(all(outcomes[phase]["reused_y1"] == outcomes["producer"]["tokens"][0]
                    for phase in ("restore", "empty")), f"{name}: wrong producer token reused")
    ref = outcomes["reference"]["logprobs"]
    differences = []
    for phase in ("restore", "empty"):
        other = outcomes[phase]["logprobs"]
        require(len(ref) == 8 and len(other) == 8 - offset and all(math.isfinite(x) for x in ref + other),
                f"{name}/{phase}: missing sampled log probability evidence")
        differences.extend(abs(x-y) for x,y in zip(ref[offset:], other, strict=True))
    require(max(differences) <= ATOL, f"{name}: continuation log probability mismatch")
    work, hits = {}, {}
    for phase, ident in ids.items():
        rows = [e for e in events[phase] if e.get("request") == ident]
        grants = [e for e in rows if e["event"] == "applied"]
        require(grants and all(e["rank"] == owner for e in grants), f"{name}/{phase}: missing native applied grants")
        if variant == "baseline":
            work[phase] = sum(e["prompt_work"] for e in grants)
        else:
            spans = [(e["frontier_before_grant"], e["frontier_before_grant"] + e["grant"]) for e in grants]
            require(all(0 <= start < end for start, end in spans), f"{name}/{phase}: invalid grant span")
            require(all(left[1] == right[0] for left, right in zip(spans, spans[1:])),
                    f"{name}/{phase}: executed positions are not contiguous")
            work[phase] = sum(max(0, min(end, n) - start) for start, end in spans)
            if phase == "producer" or (reuse_y1 and phase in ("restore", "empty")):
                require(sum(start <= n < end for start, end in spans) == 1,
                        f"{name}/{phase}: Y1 must execute exactly once")
        known_matches = [e["external_tokens"] for e in rows
                         if e["event"] == "match" and e["external_tokens"] is not None]
        hits[phase] = max(known_matches, default=0)
        if variant != "baseline":
            require(spans[0][0] == hits[phase], f"{name}/{phase}: first executed position differs from native hit")
        require(phase == "reference" or known_matches, f"{name}/{phase}: native match evidence missing")
        if phase != "restore":
            require(work[phase] == n and hits[phase] == 0, f"{name}/{phase}: cold prompt work mismatch")
            require(not any(e["event"] == "fs_submitted" and e["direction"] == "load" for e in rows),
                    f"{name}/{phase}: unexpected FS read on a cold request")
    replay = work["restore"]
    require(hits["restore"] == n - replay, f"{name}: native hit and executed prompt work disagree")
    if variant == "C":
        require(replay == 0 and hits["restore"] == n,
                f"{name}: original prompt was not restored in full "
                f"(logical prompt={n}, external hit={hits['restore']}, original tokens recomputed={replay})")
    elif variant == "baseline":
        require(0 < replay <= expected["max_tail"] and hits["restore"] >= expected["boundary"],
                f"{name}: unverified or excessive prompt recomputation")
    else:
        require(hits["restore"] > 0, f"{name}: control did not observe a native hit")
        if variant in ("control", "A"):
            require(replay > 0, f"{name}: prompt-only restore must leave work for sampling")
    groups = {g["group"] for g in layout["groups"]}
    wanted = []
    load_done = []
    for row in events["restore"]:
        if row["event"] == "gpu_job_completed" and row["request"] == ids["restore"] and row["direction"] == "load":
            require(row["rank"] == owner, f"{name}: GPU load attributed to the wrong owner")
            wanted.extend(row["keys"])
            load_done.append(row["monotonic_ns"])
    require(wanted and {x["group"] for x in wanted} == groups and len({x["hex"] for x in wanted}) == len(wanted),
            f"{name}: GPU load did not cover exact hybrid groups")
    first_grant = min(e["monotonic_ns"] for e in events["restore"]
                      if e["event"] == "grant" and e.get("request") == ids["restore"])
    require(max(load_done) < first_grant, f"{name}: decode grant preceded native load completion")
    fs_store, fs_load = {}, {}
    for phase, target_map, direction in (("producer", fs_store, "store"), ("restore", fs_load, "load")):
        for e in events[phase]:
            if e["event"] == "fs_completed" and e["direction"] == direction and e.get("request") == ids[phase]:
                require(e["rank"] == owner and e["success"] and e["bytes"] > 0,
                        f"{name}: FS owner/completion error or absent byte evidence")
                for key in e["keys"]:
                    target_map[key["hex"]] = (key["path"], e)
    for key in wanted:
        ident = key["hex"]
        require(ident in fs_store and ident in fs_load and fs_store[ident][0] == fs_load[ident][0]
                and fs_load[ident][0] in stored_files and stored_files[fs_load[ident][0]]["bytes"] > 0,
                f"{name}: no committed producer file to consumer GPU join for {ident}")
        require(fs_load[ident][1]["monotonic_ns"] <= max(load_done), f"{name}: FS-to-GPU completion order disagrees")
    unique_jobs = {e["job_identity"]: e for _, e in (fs_load[x["hex"]] for x in wanted)}
    if variant == "C" and n % math.lcm(*(g["block"] for g in layout["groups"])):
        stored_tail = persisted_tail_keys([e for e in events["producer"] if e.get("request") == ids["producer"]], n)
        require({k["group"] for k in wanted if stored_tail.get(k["hex"]) == k["group"]} == groups,
                f"{name}: no file-to-GPU match for the exact prompt-end state of every group")
    result = {"status": "PASS", "owner": owner, "prompt_work": work, "external_tokens": hits["restore"],
            "loaded_groups": sorted(groups), "max_sample_logprob_abs_difference": max(differences),
            "fs_job_bytes": sum(e["bytes"] for e in unique_jobs.values()),
            "observed_accept_to_gpu_load_ns": max(load_done) - next(e["monotonic_ns"] for e in events["restore"]
                if e["event"] == "accepted" and e.get("request") == ids["restore"]),
            "fs_jobs": [{k:e[k] for k in ("job_identity", "bytes", "transfer_seconds", "observed_elapsed_ns")}
                        for e in unique_jobs.values()]}
    if variant != "baseline":
        scheduled = [e for e in events["restore"] if e.get("request") == ids["restore"] and e["event"] == "grant"]
        forwards = [e for e in events["restore"] if e.get("request") == ids["restore"]
                    and e["event"] == "worker_input"]
        applied = next(e for e in events["restore"] if e.get("request") == ids["restore"] and e["event"] == "applied")
        first = scheduled[0]
        require(forwards and forwards[0]["rank"] == owner
                and forwards[0]["position"] == first["frontier_before_grant"]
                and forwards[0]["query_tokens"] == first["grant"]
                and first["monotonic_ns"] <= forwards[0]["monotonic_ns"] <= applied["monotonic_ns"]
                and applied["frontier_before_grant"] == first["frontier_before_grant"]
                and applied["grant"] == first["grant"],
                f"{name}: first restored grant lacks a matching worker observation")
        gdn = forwards[0]["gdn"]
        require(gdn and all(meta["prefill_tokens"] + meta["decode_tokens"] == first["grant"]
                            for meta in gdn.values()), f"{name}: incomplete GDN execution metadata")
        if reuse_y1:
            y1 = outcomes["producer"]["tokens"][0]
            containing = [e for e in forwards if e["position"] <= n < e["position"] + e["query_tokens"]]
            require(len(containing) == 1 and containing[0]["rank"] == owner
                    and containing[0]["position"] + containing[0]["query_tokens"] == n + 1
                    and containing[0]["last_input_token"] == y1,
                    f"{name}: worker did not observe the producer token at the continuation position")
            if variant == "C":
                require(containing[0] is forwards[0] and forwards[0]["first_input_token"] == y1
                        and forwards[0]["position"] == n and forwards[0]["query_tokens"] == 1,
                        f"{name}: first consumer forward was not exactly Y1")
        result.update(variant=variant, first_worker_input=forwards[0],
                      first_scheduler_chunk_is_prefill=first["scheduler_is_prefill_chunk"],
                      first_scheduler_output_history_length=first["scheduler_output_history_length"],
                      first_scheduler_grant_is_new_request=first["new_worker_request"],
                      native_request_continuation=False, reused_y1=outcomes["restore"].get("reused_y1"))
        if strict_restore:
            decisions = [e for e in events["restore"] if e.get("request") == ids["restore"]
                         and e["event"] == "strict_lookup"]
            accepted = [e for e in decisions if e["decision"] == "accept"]
            require(accepted and all(e["rank"] == owner and e["floor"] == n
                                     and e["local_tokens"] + e["native_external_tokens"] == n
                                     and e["native_async_load"]
                                     for e in accepted) and accepted[0]["monotonic_ns"] < min(load_done),
                    f"{name}: missing exact strict lookup acceptance on the owning rank")
            decode_steps = sum(all(row["decode_tokens"] > 0 and row["prefill_tokens"] == 0
                                   for row in e["gdn"].values()) and bool(e["gdn"]) for e in forwards[1:])
            require(decode_steps, f"{name}: subsequent GDN decode execution was not observed")
            result.update(strict_restore=True, strict_lookup_acceptance=accepted[0],
                          subsequent_gdn_decode_steps=decode_steps)
    return result


def analyze(work, inputs, layout, outcomes, cases=CASES, *, variant="baseline", strict_restore=False):
    root = Path(work)
    files = read(root / "store-after-producer.json")
    events = {}
    for phase in outcomes:
        events[phase] = [json.loads(line) for pattern in ("rank-*.jsonl", "worker-rank-*.jsonl", "strict-rank-*.jsonl")
                         for f in sorted((root / phase).glob(pattern)) for line in f.read_text().splitlines()]
    result = {}
    for case in cases:
        try:
            result[case] = check_case(case, inputs[case], layout,
                 {phase: rows[case] for phase, rows in outcomes.items()}, events, files,
                 variant=variant, strict_restore=strict_restore)
        except (ValueError, KeyError, TypeError) as exc:
            result[case] = {"status": "FAIL", "reason": str(exc)}
    return result
