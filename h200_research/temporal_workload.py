"""Frozen natural prompts, reference generation, and decode-only admissions."""
import hashlib
import itertools
import math
import os
import random
import re
from pathlib import Path

from next_persistence.contract import RESTORE_FLOOR

from .contract import MODEL, MODEL_REVISION, digest, read, require, write
from .replay import body, completion_url
from .workload import freeze

DATASET = "HuggingFaceH4/ultrachat_200k"
GENERATION_LIMIT = 256


def select_corpus(rows, tokenizer, revision, *, discovery, validation, qualification, seed, scan, context):
    require(re.fullmatch(r"[0-9a-f]{40}", revision), "pin UltraChat to an immutable dataset revision")
    require(discovery > 0 and validation > 0 and qualification >= 4 and qualification % 2 == 0
            and scan >= discovery + validation + qualification, "invalid bounded corpus selection")
    unique = {}
    for row in itertools.islice(rows, scan):
        messages = row.get("messages") or []
        user = next((m.get("content") for m in messages if m.get("role") == "user"), None)
        if not isinstance(user, str) or not user.strip():
            continue
        ids = tuple(tokenizer.apply_chat_template([{"role": "user", "content": user}],
                                                   tokenize=True, add_generation_prompt=True, return_dict=False))
        if 0 < len(ids) and len(ids) + GENERATION_LIMIT <= context:
            unique.setdefault(ids, row.get("prompt_id"))
    size = discovery + validation + qualification
    require(len(unique) >= size, "not enough unique unmodified prompts in the bounded dataset scan")
    sample = random.Random(seed).sample(list(unique), size)
    ranges = [("qualification", qualification), ("discovery", discovery), ("validation", validation)]
    cursor = 0
    result = []
    for partition, count in ranges:
        for i, ids in enumerate(sample[cursor:cursor + count]):
            ident = digest(ids)
            result.append({"id": ident, "source_prompt_id": unique[ids], "prompt_ids": list(ids),
                           "rank": i % 2, "partition": partition, "family": "ultrachat-user",
                           "mode": "temporal", "max_tokens": GENERATION_LIMIT})
        cursor += count
    return {"schema": "moe-corpus-v1", "model": MODEL, "tokenizer_revision": MODEL_REVISION,
            "dataset": DATASET, "dataset_revision": revision, "split": "train_sft",
            "seed": seed, "scan_limit": scan, "context_limit": context, "rows": result}


def prepare_corpus(args, config):
    from datasets import load_dataset
    from transformers import AutoTokenizer

    model = Path(args.model_path)
    manifest = read(model / "MODEL_MANIFEST.json")
    require(manifest["repo"] == MODEL and manifest["revision"] == MODEL_REVISION, "wrong tokenizer provenance")
    require(hashlib.sha256((model / "MODEL_MANIFEST.json").read_bytes()).hexdigest() ==
            config["storage"]["model_manifest_sha256"], "model manifest differs from the reviewed site pin")
    require(re.fullmatch(r"[0-9a-f]{40}", args.dataset_revision), "pin UltraChat to a dataset commit")
    tokenizer = AutoTokenizer.from_pretrained(str(model), local_files_only=True)
    rows = load_dataset(DATASET, revision=args.dataset_revision, split="train_sft", streaming=True)
    return select_corpus(rows, tokenizer, args.dataset_revision, discovery=args.discovery,
                         validation=args.validation, qualification=args.qualification, seed=args.seed,
                         scan=args.scan, context=config["runtime"]["max_model_len"])


def temporal_calendar(corpus, partition, rates, seconds, *, drain, max_requests):
    require(partition in ("discovery", "validation"), "use a frozen workload partition")
    selected = {**corpus, "rows": [r for r in corpus["rows"] if r["partition"] == partition]}
    trace = freeze(selected, "temporal", rates, seconds, max_requests=max_requests,
                   seed=corpus["seed"], unique=True, drain_seconds=drain)
    trace.update(partition=partition, frozen_corpus_sha256=digest(corpus))
    trace.pop("sha256")
    trace["sha256"] = digest(trace)
    return trace


def endpoints(value, groups):
    require(set(value) == set(groups) and all(isinstance(ports, list) and len(ports) == 2
                                             for ports in value.values()), "two explicit private rank listeners per group required")
    urls = [completion_url(url) for ports in value.values() for url in ports]
    require(len(set(urls)) == len(urls), "duplicate rank endpoint")
    return value


def restore_payload(payload, row, y1):
    require(type(y1) is int and y1 >= 0, "missing producer token")
    return {**payload, "prompt": [*row["prompt_ids"], y1], "max_tokens": row["max_tokens"] - 1,
            "seed": 1525, "ignore_eos": False, "cache_salt": row["id"],
            "kv_transfer_params": {RESTORE_FLOOR: len(row["prompt_ids"])}}


def route_calendar(trace, corpus, references, ranks, *, activate_after=None, control=False):
    require(trace["frozen_corpus_sha256"] == digest(corpus)
            and references["corpus_sha256"] == digest(corpus), "trace and reference corpus identities differ")
    require(len({r["corpus_id"] for r in trace["arrivals"]}) == len(trace["arrivals"]), "duplicate corpus offer")
    boundaries = {p["start_offset_ns"] for p in trace["periods"] if p["offered_rps"] > 0}
    if activate_after is not None:
        require(activate_after in boundaries and activate_after > 0, "activation must be a frozen positive plateau boundary")
    rows = {r["id"]: r for r in corpus["rows"]}
    counters = [0, 0]
    bindings = {}
    for offer in trace["arrivals"]:
        row = rows[offer["corpus_id"]]
        require(row["partition"] == trace["partition"] and row["prompt_ids"] == offer["prompt_ids"]
                and row["max_tokens"] == offer["max_tokens"], "offer differs from frozen input")
        rank = row["rank"]
        active = activate_after is not None and offer["offset_ns"] >= activate_after
        group = "d1"
        if active and not control:
            group = ("d2", "d1")[counters[rank] % 2]
            counters[rank] += 1
        ref = references["rows"][row["id"]]
        require(ref["rank"] == rank, "the decode rank must retain the producer's filesystem rank identity")
        binding = {"group": group, "rank": rank, "corpus_id": row["id"],
                   "eligibility_epoch": int(active and not control), "after_intervention": active}
        bindings[offer["request_id"]] = (
            ranks[group][rank], restore_payload(body(offer, trace), row, ref["y1"]), binding)
    return bindings


async def complete(http, url, payload):
    token = os.environ.get("MOE_RESEARCH_INFERENCE_TOKEN")
    headers = {"X-Request-Id": payload["request_id"]}
    if token:
        headers["Authorization"] = "Bearer " + token
    response = await http.post(completion_url(url), headers=headers, json=payload)
    response.raise_for_status()
    value = response.json()
    choice, = value["choices"]
    tokens = choice["token_ids"]
    probs = choice["logprobs"]["token_logprobs"]
    require(choice["finish_reason"] in ("stop", "length") and tokens and len(probs) == len(tokens)
            and all(math.isfinite(p) for p in probs), "missing terminal token evidence")
    return {"http_id": value["id"], "tokens": tokens, "logprobs": probs, "finish_reason": choice["finish_reason"]}


def request_payload(row, request_id):
    return {"model": MODEL, "prompt": row["prompt_ids"], "max_tokens": row["max_tokens"],
            "temperature": 0, "seed": 1525, "ignore_eos": False, "stream": False,
            "return_token_ids": True, "logprobs": 1, "cache_salt": row["id"], "request_id": request_id}


async def produce(config, corpus, ranks, output):
    import httpx

    require(0 < len(corpus["rows"]) <= config["safety"]["max_requests"], "producer exceeds reviewed population bound")
    receipts = {"schema": "moe-temporal-reference-v1", "corpus_sha256": digest(corpus),
                "config_sha256": digest(config), "rows": {}}
    write(output, receipts)
    async with httpx.AsyncClient(trust_env=False, timeout=config["safety"]["request_timeout_seconds"]) as client:
        for row in corpus["rows"]:
            ident, rank = row["id"], row["rank"]
            result = await complete(client, ranks["p"][rank], request_payload(row, "producer-" + ident))
            receipts["rows"][ident] = {**result, "rank": rank, "y1": result["tokens"][0]}
            write(output, receipts)
            require(len(result["tokens"]) >= 2, "reference stopped at Y1; no qualified decode continuation for this corpus row")
    return receipts


async def qualify(config, corpus, references, ranks, output):
    import httpx

    require(digest(corpus) == references["corpus_sha256"], "reference corpus identity mismatch")
    selected = [r for r in corpus["rows"] if r["partition"] == "qualification"]
    require(4 <= len(selected) <= config["safety"]["max_requests"], "invalid qualification population")
    receipts = {"schema": "moe-temporal-q-client-v1", "corpus_sha256": digest(corpus), "rows": []}
    write(output, receipts)
    counter = [0, 0]
    async with httpx.AsyncClient(trust_env=False, timeout=config["safety"]["request_timeout_seconds"]) as client:
        for row in selected:
            rank = row["rank"]
            group = ("d1", "d2")[counter[rank] % 2]
            counter[rank] += 1
            reference = references["rows"][row["id"]]
            require(reference["rank"] == rank, "qualification cannot change state rank ownership")
            req = restore_payload(request_payload(row, f"qual-{group}-{row['id']}"), row, reference["y1"])
            result = await complete(client, ranks[group][rank], req)
            receipts["rows"].append({**result, "id": row["id"], "rank": rank, "group": group})
            write(output, receipts)
    return receipts
