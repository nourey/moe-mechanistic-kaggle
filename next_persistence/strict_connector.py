"""Require an opt-in restore floor while the pinned native connector does the I/O."""
import json
import os
import time
from dataclasses import dataclass, field
from pathlib import Path

from vllm.distributed.kv_transfer.kv_connector.v1.offloading_connector import OffloadingConnector
from vllm.v1.kv_offload.base import get_offload_group_idx

from .contract import RESTORE_FLOOR, require


@dataclass
class LookupTrace:
    attempts: int = 0
    last_decision: tuple | None = None
    last_results: dict[bytes, str] = field(default_factory=dict)


class StrictOffloadingConnector(OffloadingConnector):
    def __init__(self, vllm_config, role, kv_cache_config):
        super().__init__(vllm_config, role, kv_cache_config)
        if self.connector_scheduler is None:
            return
        self._traces: dict[str, LookupTrace] = {}
        self._active_lookup = None
        self._rank = vllm_config.parallel_config.data_parallel_rank
        self._log = Path(os.environ["NEXT_PERSISTENCE_STAGE"]) / f"strict-rank-{self._rank}.jsonl"
        manager = self.connector_scheduler.manager
        lookup = manager.lookup

        def observed(key, req_context, *args, **kwargs):
            result = lookup(key, req_context, *args, **kwargs)
            if self._active_lookup is not None:
                request_id, changes = self._active_lookup
                if request_id == req_context.req_id:
                    trace = self._traces[request_id]
                    if trace.last_results.get(key) != result.name:
                        trace.last_results[key] = result.name
                        changes.append({"key": key.hex(), "group": get_offload_group_idx(key),
                                        "boundary": req_context.get_offload_key_position(key),
                                        "result": result.name})
            return result

        manager.lookup = observed

    def get_num_new_matched_tokens(self, request, num_computed_tokens):
        params = request.kv_transfer_params or {}
        if RESTORE_FLOOR not in params:
            return super().get_num_new_matched_tokens(request, num_computed_tokens)

        floor = params[RESTORE_FLOOR]
        require(type(floor) is int and 0 < floor < request.num_prompt_tokens,
                "strict restore requires a positive boundary before the last consumer input token")
        trace = self._traces.setdefault(request.request_id, LookupTrace())
        trace.attempts += 1
        changes = []
        self._active_lookup = (request.request_id, changes)
        try:
            external, load_async = super().get_num_new_matched_tokens(request, num_computed_tokens)
        finally:
            self._active_lookup = None

        if external is None:
            decision = "defer_native"
        elif num_computed_tokens + external < floor:
            decision = "defer_below_floor"
        else:
            decision = "accept"
        signature = (decision, num_computed_tokens, external, load_async)
        # Repeated identical attempts stay visible through the attempt counter
        # without duplicating the key list on every scheduling step.
        if changes or signature != trace.last_decision:
            with self._log.open("a") as stream:
                stream.write(json.dumps({
                    "event": "strict_lookup", "request": request.request_id, "rank": self._rank,
                    "monotonic_ns": time.monotonic_ns(), "attempt": trace.attempts, "floor": floor,
                    "local_tokens": num_computed_tokens, "native_external_tokens": external,
                    "native_async_load": load_async, "decision": decision, "key_changes": changes,
                }) + "\n")
            trace.last_decision = signature
        return (external, load_async) if decision == "accept" else (None, False)

    def request_finished_all_groups(self, request, block_ids):
        try:
            return super().request_finished_all_groups(request, block_ids)
        finally:
            self._traces.pop(request.request_id, None)
