"""Thin exact-calendar HTTP adapter for request-level evidence.

The benchmark existing-stack path remains the standup/reporting integration.
This adapter adds fixed per-offer replay and forced rank-pair qualification;
it is not an EPP/router, scaling policy or replacement CI system.
"""
import asyncio
import json
import os
import time
from pathlib import Path
from urllib.parse import urlsplit

from .contract import MODEL, digest, require, write
from .workload import validate


def completion_url(base):
    url = urlsplit(base)
    require(url.scheme in ("http", "https") and url.hostname and not url.username
            and not url.password and not url.query and not url.fragment, "invalid private endpoint")
    root = base.rstrip("/")
    return root + ("/completions" if root.endswith("/v1") else "/v1/completions")


def body(offer, trace):
    return {"model": MODEL, "prompt": offer["prompt_ids"], "max_tokens": offer["max_tokens"],
            "temperature": trace["generation"]["temperature"], "ignore_eos": False,
            "stream": True, "stream_options": {"include_usage": True},
            "return_token_ids": True, "request_id": offer["request_id"]}


def sse_objects(lines):
    """Parse SSE events including multiline data; never assume one chunk=one token."""
    data = []
    for line in lines:
        if line == "":
            if data:
                payload = "\n".join(data)
                yield None if payload == "[DONE]" else json.loads(payload)
                data = []
        elif line.startswith("data:"):
            data.append(line[5:].lstrip())
    if data:
        payload = "\n".join(data)
        yield None if payload == "[DONE]" else json.loads(payload)


async def replay(config, trace, output, *, client=None, dispatch=None):
    """Requires explicit CLI authorization before invocation; no discovery-rate tuning."""
    validate(trace)
    if "max_requests" in config["safety"]:
        require(len(trace["arrivals"]) <= config["safety"]["max_requests"], "trace exceeds configured population bound")
    if config.get("runtime"):
        require(all(len(r["prompt_ids"]) + r["max_tokens"] <= config["runtime"]["max_model_len"]
                    for r in trace["arrivals"]), "trace exceeds context envelope")
    import httpx
    root = Path(output)
    root.mkdir(parents=True, exist_ok=False)
    write(root / "trace.json", trace)
    write(root / "configuration.json", config)
    records = []
    log = (root / "client.jsonl").open("x")
    t0 = time.monotonic_ns()
    deadline = t0 + trace["duration_ns"] + round(config["safety"]["followup_seconds"] * 1e9)
    def emit(event, **fields):
        row = {"event": event, "monotonic_ns": time.monotonic_ns(),
               "clock_domain": "client-process-monotonic", **fields}
        records.append(row)
        log.write(json.dumps(row) + "\n")
        log.flush()
        return row
    async def request(offer, http):
        rid = offer["request_id"]
        headers = {"X-Request-Id": rid}
        token = os.environ.get("MOE_RESEARCH_INFERENCE_TOKEN")
        if token:
            headers["Authorization"] = "Bearer " + token
        finish = usage = response_id = None
        seen_done = False
        try:
            endpoint, payload, binding = (dispatch(offer, trace) if dispatch else
                                          (config["site"]["gateway_endpoint"], body(offer, trace), {}))
            emit("submitted", request_id=rid, planned_ns=t0 + offer["offset_ns"], phase=offer["phase"], **binding)
            async with http.stream("POST", completion_url(endpoint), json=payload, headers=headers) as response:
                response.raise_for_status()
                emit("http_status", request_id=rid, status_code=response.status_code)
                pending = []
                async for line in response.aiter_lines():
                    if time.monotonic_ns() > deadline:
                        raise TimeoutError("fixed follow-up horizon reached")
                    pending.append(line)
                    if line != "":
                        continue
                    for event in sse_objects(pending):
                        if event is None:
                            seen_done = True
                            continue
                        response_id = event.get("id", response_id)
                        if event.get("usage") is not None:
                            usage = event["usage"]
                        for choice in event.get("choices", []):
                            finish = choice.get("finish_reason") or finish
                            text = choice.get("text") or choice.get("delta", {}).get("content") or ""
                            token_ids = choice.get("token_ids")
                            if text or token_ids:
                                emit("output_chunk", request_id=rid, response_id=response_id,
                                     token_ids=token_ids, content_bytes=len(text.encode()),
                                     finish_reason=choice.get("finish_reason"))
                    pending = []
                require(not pending or all(not x.strip() for x in pending), "unterminated SSE event")
                require(seen_done and finish in ("stop", "length"), "missing/abnormal terminal SSE outcome")
                emit("terminal", request_id=rid, response_id=response_id,
                     status="NORMAL", finish_reason=finish, usage=usage)
        except asyncio.CancelledError:
            emit("terminal", request_id=rid, status="CENSORED", reason="fixed follow-up elapsed")
            raise
        except Exception as error:
            emit("terminal", request_id=rid, status="ERROR", error_type=type(error).__name__,
                 reason=str(error), response_id=response_id)
    own_client = client is None
    http = client or httpx.AsyncClient(timeout=config["safety"]["request_timeout_seconds"], trust_env=dispatch is None,
        limits=httpx.Limits(max_connections=config["safety"]["max_inflight"]))
    tasks = set()
    halted = False
    try:
        for offer in trace["arrivals"]:
            due = t0 + offer["offset_ns"]
            await asyncio.sleep(max(0, (due - time.monotonic_ns()) / 1e9))
            emit("planned_offer", request_id=offer["request_id"], planned_ns=due, phase=offer["phase"])
            tasks = {task for task in tasks if not task.done()}
            if halted or len(tasks) >= config["safety"]["max_inflight"]:
                halted = True
                emit("terminal", request_id=offer["request_id"], status="NOT_SUBMITTED",
                     reason="client safety bound; offered trace invalid, not server backlog")
                continue
            tasks.add(asyncio.create_task(request(offer, http)))
        if tasks:
            remaining = max(0, (deadline - time.monotonic_ns()) / 1e9)
            _, pending = await asyncio.wait(tasks, timeout=remaining)
            for task in pending:
                task.cancel()
            await asyncio.gather(*tasks, return_exceptions=True)
    finally:
        for task in tasks:
            if not task.done():
                task.cancel()
        if tasks:
            await asyncio.gather(*tasks, return_exceptions=True)
        if own_client:
            await http.aclose()
        emit("client_closed", halted=halted)
        log.close()
    write(root / "CLIENT_RECEIPT.json", {"trace_sha256": trace["sha256"],
          "config_sha256": digest(config), "planned": len(trace["arrivals"]),
          "start_monotonic_ns": t0, "followup_deadline_ns": deadline,
          "client_bound_reached": halted, "native_acceptance": "must join separately"})
    return records


async def rank_pair_probe(prefill, decode, prompt_ids, request_id, *, max_tokens=8, client=None):
    """Pinned upstream toy_proxy protocol; direct listeners, NOT Gateway/EPP proof."""
    import httpx
    own = client is None
    http = client or httpx.AsyncClient(timeout=120, trust_env=False)
    token = os.environ.get("MOE_RESEARCH_INFERENCE_TOKEN")
    headers = {"X-Request-Id": request_id}
    if token:
        headers["Authorization"] = "Bearer " + token
    data = {"model": MODEL, "prompt": prompt_ids, "request_id": request_id,
            "max_tokens": 1, "temperature": 0, "stream": False, "return_token_ids": True,
            "kv_transfer_params": {"do_remote_decode": True, "do_remote_prefill": False,
                "remote_engine_id": None, "remote_block_ids": None, "remote_host": None, "remote_port": None}}
    try:
        p = await http.post(completion_url(prefill), json=data, headers=headers)
        p.raise_for_status()
        p_result = p.json()
        params = p_result.get("kv_transfer_params")
        require(isinstance(params, dict) and params.get("remote_engine_id"), "missing authoritative P transfer descriptor")
        data.update(max_tokens=max_tokens, kv_transfer_params=params)
        d = await http.post(completion_url(decode), json=data, headers=headers)
        d.raise_for_status()
        result = d.json()
        require(result.get("usage", {}).get("completion_tokens", 0) > 0, "no positive terminal output")
        return {"request_id": request_id, "prefill_endpoint": prefill, "decode_endpoint": decode,
                "prefill_response": p_result, "decode_response": result,
                "http_status": [p.status_code, d.status_code],
                "transfer_descriptor": params, "scope": "direct rank path; READ/error deltas and native owner joins still required"}
    finally:
        if own:
            await http.aclose()
