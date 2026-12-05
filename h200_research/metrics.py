"""Bounded raw rank-metrics snapshots, outside the serving/discovery locks."""
import asyncio
import json
import os
import time
from pathlib import Path

from .contract import require, write
from .replay import completion_url


async def sample(endpoints, output, seconds, interval):
    import httpx
    require(0 < seconds <= 300 and 1 <= interval <= seconds, "invalid bounded metrics window")
    require(set(endpoints) in ({"p", "d1"}, {"p", "d1", "d2"}, {"d1", "d2"}), "exact serving groups required")
    require(all(len(v) == 2 for v in endpoints.values()), "two explicit underlying listeners per group required")
    root = Path(output); root.mkdir(parents=True, exist_ok=False)
    rows = []
    headers = {}
    if os.environ.get("MOE_RESEARCH_INFERENCE_TOKEN"):
        headers["Authorization"] = "Bearer " + os.environ["MOE_RESEARCH_INFERENCE_TOKEN"]
    started = time.monotonic()
    async with httpx.AsyncClient(timeout=min(interval, 10), trust_env=False) as client:
        index = 0
        while time.monotonic() - started < seconds:
            due = started + index * interval
            await asyncio.sleep(max(0, due - time.monotonic()))
            for group, ranks in endpoints.items():
                for rank, base in enumerate(ranks):
                    completion_url(base)  # same URL safety rule, no credentials in URL
                    url = base.rstrip("/") + "/metrics"
                    begin = time.monotonic_ns()
                    row = {"sample": index, "group": group, "rank": rank, "endpoint": base,
                           "fetch_start_monotonic_ns": begin, "client_wall_ns": time.time_ns(),
                           "source_timestamp": "UNKNOWN_UNLESS_EXPLICIT_IN_PAYLOAD"}
                    try:
                        result = await client.get(url, headers=headers)
                        row["http_status"] = result.status_code
                        result.raise_for_status()
                        path = f"{index:05d}-{group}-{rank}.prom"
                        (root / path).write_text(result.text)
                        row["payload"] = path
                    except Exception as error:
                        row["error"] = {"type": type(error).__name__, "message": str(error)}
                    row["fetch_end_monotonic_ns"] = time.monotonic_ns()
                    rows.append(row)
                    with (root / "fetch-progress.jsonl").open("a") as progress:
                        progress.write(json.dumps(row) + "\n")
            index += 1
    write(root / "METRICS_FETCHES.json", {"rows": rows, "requested_interval_seconds": interval,
          "scope": "raw publication/fetch observations; not per-request causes or synchronized source clocks"})
    return rows
