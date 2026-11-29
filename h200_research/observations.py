"""Small host-side records; never infer absent observations as zero."""
from __future__ import annotations

import atexit
import json
import math
import os
import queue
import threading
import time
import uuid
from pathlib import Path

REQUIRED_MECHANISMS = (
    "actual_owner", "scheduler_grants", "applied_progress", "kv_state_ownership",
    "token_batch_mapping", "logical_physical_routing", "expert_execution",
    "communication_dependency", "hybrid_state_transfer", "state_release",
)


def primitive(value):
    """No Tensor.item(), CUDA copy, arbitrary dataclass walk or user repr()."""
    if isinstance(value, float) and not math.isfinite(value):
        return {"status": "UNKNOWN", "reason": "non-finite observation"}
    if value is None or isinstance(value, (str, bool, int, float)):
        return value
    if isinstance(value, (tuple, list)):
        return [primitive(x) for x in value]
    if isinstance(value, dict):
        return {str(k): primitive(v) for k, v in value.items()}
    return {"status": "UNKNOWN", "reason": "not a detached primitive", "type": type(value).__name__}


class Sink:
    """Bounded nonblocking producer; local writer thread is observer overhead."""
    def __init__(self, component, *, root=None, limit=None):
        self.instance = uuid.uuid4().hex  # observer identity, NOT EngineCore attestation
        self.root = Path(root or os.environ.get("MOE_RESEARCH_OUTPUT", "/evidence"))
        self.root.mkdir(parents=True, exist_ok=True)
        self.path = self.root / f"{component}-{os.getpid()}-{self.instance}.jsonl"
        self.limit = int(limit or os.environ.get("MOE_RESEARCH_MAX_EVENTS", "200000"))
        self.count = self.dropped = 0
        self._closed = False
        self.error = None
        self._queue = queue.Queue(maxsize=4096)
        self._thread = threading.Thread(target=self._write, daemon=True)
        self._thread.start()
        atexit.register(self.close)

    def emit(self, event, **fields):
        if self._closed:
            self.dropped += 1
            return
        if self.count >= self.limit:
            self.dropped += 1
            return
        row = {"event": event, "monotonic_ns": time.monotonic_ns(),
               "clock_domain": "local-process-monotonic", "pid": os.getpid(),
               "observer_instance": self.instance,
               "run": os.environ.get("MOE_RESEARCH_RUN"), "group": os.environ.get("MOE_RESEARCH_GROUP"),
               "pod_uid": os.environ.get("MOE_RESEARCH_POD_UID"), **primitive(fields)}
        try:
            self._queue.put_nowait(row)
            self.count += 1
        except queue.Full:
            self.dropped += 1

    def _write(self):
        try:
            with self.path.open("x") as handle:
                while True:
                    row = self._queue.get()
                    if row is None:
                        handle.write(json.dumps({"event": "observer_closed", "dropped": self.dropped}) + "\n")
                        self._queue.task_done()
                        return
                    handle.write(json.dumps(row, allow_nan=False) + "\n")
                    handle.flush()
                    self._queue.task_done()
        except Exception as error:
            self.error = type(error).__name__

    def close(self):
        if not self._closed:
            self._closed = True
            try:
                self._queue.put(None, timeout=2)
                self._thread.join(timeout=5)
            except queue.Full:
                self.dropped += 1
        return self.snapshot()

    def snapshot(self):
        # The writer flushes every line. This receipt never closes admission,
        # waits for GPU work, or claims the queue is quiescent across this read.
        return {"file": str(self.path), "events": self.count, "dropped": self.dropped,
                "pending_writer_records": self._queue.unfinished_tasks,
                "closed": self._closed,
                "writer_alive": self._thread.is_alive(), "observer_instance": self.instance,
                "error": self.error}


def schedule_record(output):
    cached = getattr(output, "scheduled_cached_reqs", None)
    return {"grants": primitive(getattr(output, "num_scheduled_tokens", {})),
            "total_granted_tokens": getattr(output, "total_num_scheduled_tokens", None),
            "cached_request_ids": primitive(getattr(cached, "req_ids", [])),
            "cached_computed_frontiers": primitive(getattr(cached, "num_computed_tokens", [])),
            "new_requests": [{"request_id": r.req_id, "num_computed_tokens": r.num_computed_tokens,
                              "block_ids": primitive(r.block_ids)}
                             for r in getattr(output, "scheduled_new_reqs", [])],
            "finished": sorted(getattr(output, "finished_req_ids", [])),
            "preempted": sorted(getattr(output, "preempted_req_ids", []) or []),
            "connector_metadata_type": type(getattr(output, "kv_connector_metadata", None)).__name__}


def block_ids(manager, request_id):
    try:
        return primitive(manager.get_block_ids(request_id))
    except (KeyError, AttributeError):
        return None


def request_state(request, manager=None):
    if request is None:
        return None
    row = {k: primitive(getattr(request, k, None)) for k in (
        "request_id", "status", "num_computed_tokens", "num_in_flight_tokens",
        "num_output_tokens", "num_prompt_tokens")}
    # Status is an enum in native vLLM; use its public name without interpreting it.
    row["status"] = getattr(getattr(request, "status", None), "name", row["status"])
    if manager is not None:
        row["cache_group_block_ids"] = block_ids(manager, row["request_id"])
    return row


def mechanism_coverage(events):
    kinds = {x.get("event") for x in events}
    supported = {"actual_owner": "native_acceptance", "scheduler_grants": "scheduler_output",
                 "applied_progress": "output_applied", "token_batch_mapping": "worker_batch",
                 "state_release": "request_release"}
    return {name: {"status": "OBSERVED" if supported.get(name) in kinds else "UNVERIFIED",
                   "reason": None if supported.get(name) in kinds else "no qualified correlated producer"}
            for name in REQUIRED_MECHANISMS}
