"""Read-only receipts from the native filesystem tier and GPU load jobs."""
import os
import time
from pathlib import Path

from vllm.v1.kv_offload.base import get_offload_group_idx

from .contract import VARIANTS, require


class FilesystemObservationMixin:
    def observe_connector(self):
        native = self.connector.connector_scheduler
        tier, = native.manager.secondary_tiers
        require(type(tier).__name__ == "FileSystemTierManager", "expected pinned filesystem tier")
        root = Path(os.environ["NEXT_PERSISTENCE_STORE"])
        pending = {}

        def key_row(key):
            return {"hex": key.hex(), "group": get_offload_group_idx(key),
                    "path": str(Path(tier.file_mapper.get_file_name(key)).relative_to(root))}

        fine_hash, _ = VARIANTS[os.environ.get("NEXT_PERSISTENCE_VARIANT", "baseline")]
        if fine_hash:
            require(self.hash_block_size == 1 and native.config.supports_partial_tail,
                    "native partial-tail path is unavailable for the effective cache layout")
            tracker = native._events_tracker
            record_partial = tracker.record_partial_store

            def record_partial_store(request, group, boundary, key):
                result = record_partial(request, group, boundary, key)
                self.emit("partial_store", request=request.request_id, group=group.group_idx,
                          boundary=boundary, key=key.hex())
                return result

            tracker.record_partial_store = record_partial_store

        for direction in ("store", "load"):
            name = "submit_" + direction
            original = getattr(tier, name)

            def submitted(job, original=original, direction=direction):
                row = {"request": job.req_context.req_id, "direction": direction,
                       "job_identity": f"{self.rank}:{job.job_id}", "keys": [
                           {**key_row(k), "boundary": job.req_context.get_offload_key_position(k)}
                           for k in job.keys],
                       "start_ns": time.monotonic_ns()}
                require(job.job_id not in pending, "duplicate native filesystem job")
                result = original(job)
                pending[job.job_id] = row
                self.emit("fs_submitted", **row)
                return result
            setattr(tier, name, submitted)
        get_finished = tier.get_finished_jobs

        def finished():
            results = list(get_finished())
            for job in results:
                row = pending.pop(job.job_id)
                self.emit("fs_completed", **row, success=job.success,
                          bytes=job.transfer_bytes, transfer_seconds=job.transfer_time,
                          observed_elapsed_ns=time.monotonic_ns()-row["start_ns"],
                          partial_keys=[key_row(k) for k in job.successful_keys or ()])
            return results
        tier.get_finished_jobs = finished
        match = self.connector.get_num_new_matched_tokens

        def matched(request, *args, **kwargs):
            result = match(request, *args, **kwargs)
            self.emit("match", request=request.request_id, external_tokens=result[0],
                      loads_asynchronously=result[1])
            return result
        self.connector.get_num_new_matched_tokens = matched
        applied = native.update_connector_output

        def completed(output):
            meta = output.kv_connector_worker_meta
            fields = getattr(meta, "completed_jobs", {})
            snapshots = {}
            failures = sorted(output.invalid_block_ids or ())
            for ident in fields:
                if ident in native._jobs:
                    job = native._jobs[ident]
                    snapshots[ident] = {"request": job.req_id, "direction": "store" if job.is_store else "load",
                                        "job_id": ident, "keys": [key_row(k) for k in job.keys]}
            result = applied(output)
            stats = getattr(meta, "transfer_stats", None)
            if stats is not None and not stats.is_empty():
                self.emit("native_worker_transfer_stats", load_bytes=stats.load.bytes, load_seconds=stats.load.time,
                          store_bytes=stats.store.bytes, store_seconds=stats.store.time,
                          scope="rank/worker batch totals; not apportioned to requests")
            if failures:
                self.emit("invalid_gpu_blocks", blocks=failures)
            for ident, row in snapshots.items():
                if ident not in native._jobs:
                    self.emit("gpu_job_completed", **row)
            return result
        native.update_connector_output = completed
        self.emit("fs_configuration", native_type=type(tier).__name__, direct_io=tier._use_o_direct,
                  bytes_per_native_slot=tier._block_size, mapper=tier.file_mapper.get_run_config(),
                  supports_partial_tail=native.config.supports_partial_tail)
