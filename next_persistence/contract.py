"""Offline evidence contract. Imports neither vLLM nor torch."""
import collections
import json
import math
from pathlib import Path

VLLM_REVISION = "db9527a46873454610df6dbedf79a36d6bf1a7f6"
MODEL = "tiny-random/qwen3-next-moe"
MODEL_REVISION = "f1b9c0ff6f26e829cba51151b9c62f66c7bbc503"
ATOL = 0.08  # predeclared absolute sampled-token log probability tolerance
CPU_TIER_BYTES = 128 * 1024**2  # per DP owner; not measured capacity
CASES = {"dp0-aligned": 0, "dp0-unaligned": 0, "dp1-aligned": 1, "dp1-unaligned": 1}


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
    require(type(grain) is int and grain > 0 and block % grain == 0 and block >= 2
            and 2 * block + 9 <= 8192, "unsupported or over-budget native checkpoint span")
    # An extra input token leaves a checkpoint strictly before the sampling boundary.
    return {name: {"rank": rank, "boundary": block, "hash_tokens": grain,
                   "max_tail": 1 if name.endswith("-aligned") else 1 + max(1, min(grain, block - 1)),
                   "tokens": random.Random(1525 + index).sample(
                       range(32, min(vocab, 150000)),
                       block + 1 if name.endswith("-aligned") else block + 1 + max(1, min(grain, block - 1)))}
            for index, (name, rank) in enumerate(CASES.items())}


def check_case(name, expected, layout, outcomes, events, stored_files):
    """Require per-request file-to-GPU joins in addition to output equivalence."""
    owner, n = expected["rank"], len(expected["tokens"])
    ids = {p: outcomes[p]["native_id"] for p in ("reference", "producer", "restore", "empty")}
    require(len(set(ids.values())) == 4, f"{name}: reused native request identity")
    for phase, ident in ids.items():
        rows = [e for e in events[phase] if e.get("request") == ident]
        accepted = [e for e in rows if e["event"] == "accepted"]
        require(len(accepted) == 1 and accepted[0]["rank"] == owner and accepted[0]["prompt_tokens"] == n,
                f"{name}/{phase}: wrong native owner or request length")
        require(outcomes[phase]["rank_hint"] == owner and outcomes[phase]["finish_reason"] == "length"
                and not any(e["event"] == "invalid_gpu_blocks" for e in events[phase]),
                f"{name}/{phase}: abnormal controlled generation")
    target = outcomes["reference"]["tokens"]
    require(len(target) == 8 and target == outcomes["restore"]["tokens"] == outcomes["empty"]["tokens"]
            and outcomes["producer"]["tokens"] == target[:1], f"{name}: generated token mismatch")
    ref = outcomes["reference"]["logprobs"]
    differences = []
    for phase in ("restore", "empty"):
        other = outcomes[phase]["logprobs"]
        require(len(ref) == len(other) == 8 and all(math.isfinite(x) for x in ref + other),
                f"{name}/{phase}: missing sampled log probability evidence")
        differences.extend(abs(x-y) for x,y in zip(ref, other))
    require(max(differences) <= ATOL, f"{name}: continuation log probability mismatch")
    work, hits = {}, {}
    for phase, ident in ids.items():
        rows = [e for e in events[phase] if e.get("request") == ident]
        grants = [e for e in rows if e["event"] == "applied"]
        require(grants and all(e["rank"] == owner for e in grants), f"{name}/{phase}: missing native applied grants")
        work[phase] = sum(e["prompt_work"] for e in grants)
        known_matches = [e["external_tokens"] for e in rows
                         if e["event"] == "match" and e["external_tokens"] is not None]
        hits[phase] = max(known_matches, default=0)
        require(phase == "reference" or known_matches, f"{name}/{phase}: native match evidence missing")
        if phase != "restore":
            require(work[phase] == n and hits[phase] == 0, f"{name}/{phase}: cold prompt work mismatch")
            require(not any(e["event"] == "fs_submitted" and e["direction"] == "load" for e in rows),
                    f"{name}/{phase}: unexpected FS read on a cold request")
    replay = work["restore"]
    require(0 < replay <= expected["max_tail"] and hits["restore"] == n - replay
            and hits["restore"] >= expected["boundary"], f"{name}: unverified or excessive prompt recomputation")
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
    return {"status": "PASS", "owner": owner, "prompt_work": work, "external_tokens": hits["restore"],
            "loaded_groups": sorted(groups), "max_sample_logprob_abs_difference": max(differences),
            "fs_job_bytes": sum(e["bytes"] for e in unique_jobs.values()),
            "observed_accept_to_gpu_load_ns": max(load_done) - next(e["monotonic_ns"] for e in events["restore"]
                if e["event"] == "accepted" and e.get("request") == ids["restore"]),
            "fs_jobs": [{k:e[k] for k in ("job_identity", "bytes", "transfer_seconds", "observed_elapsed_ns")}
                        for e in unique_jobs.values()]}


def analyze(work, inputs, layout, outcomes, cases=CASES):
    root = Path(work)
    files = read(root / "store-after-producer.json")
    events = {}
    for phase in outcomes:
        events[phase] = [json.loads(line) for f in sorted((root / phase).glob("rank-*.jsonl"))
                         for line in f.read_text().splitlines()]
    result = {}
    for case in cases:
        try:
            result[case] = check_case(case, inputs[case], layout,
                 {phase: rows[case] for phase, rows in outcomes.items()}, events, files)
        except (ValueError, KeyError, TypeError) as exc:
            result[case] = {"status": "FAIL", "reason": str(exc)}
    return result
