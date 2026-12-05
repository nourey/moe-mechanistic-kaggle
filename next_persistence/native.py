"""Observe the pinned native scheduler and filesystem jobs. No replacement KV path."""
import json
import os
import time
from pathlib import Path

from vllm.v1.core.sched.scheduler import Scheduler
from vllm.v1.kv_offload.base import get_offload_group_idx
from vllm.v1.worker.gpu_worker import Worker

from .contract import VARIANTS, require


class ObservedScheduler(Scheduler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.rank = self.parallel_config.data_parallel_rank
        self.log = Path(os.environ["NEXT_PERSISTENCE_STAGE"]) / f"rank-{self.rank}.jsonl"
        self.pending_grants = {}
        self.prompt_lengths = {}
        cfg = self.kv_cache_config
        self.emit("layout", layout={
            "hash_tokens": self.hash_block_size, "mamba_mode": self.cache_config.mamba_cache_mode,
            "groups": [{"group": i, "kind": type(g.kv_cache_spec).__name__, "layers": g.layer_names,
                        "block": g.kv_cache_spec.block_size, "page_bytes": g.kv_cache_spec.page_size_bytes,
                        "shapes": getattr(g.kv_cache_spec, "shapes", ()),
                        "dtypes": [str(x) for x in getattr(g.kv_cache_spec, "dtypes",
                                   (getattr(g.kv_cache_spec, "dtype", None),))]}
                       for i, g in enumerate(cfg.kv_cache_groups)],
        })
        if self.connector is not None:
            self.observe_connector()

    def emit(self, event, **values):
        with self.log.open("a") as stream:
            stream.write(json.dumps({"event": event, "pid": os.getpid(), "rank": self.rank,
                                     "monotonic_ns": time.monotonic_ns(), **values}) + "\n")

    def add_request(self, request):
        result = super().add_request(request)
        self.prompt_lengths[request.request_id] = request.num_prompt_tokens
        self.emit("accepted", request=request.request_id, prompt_tokens=request.num_prompt_tokens)
        return result

    def schedule(self, throttle_prefills=False):
        result = super().schedule(throttle_prefills=throttle_prefills)
        jobs = {}
        new_requests = {entry.req_id for entry in result.scheduled_new_reqs}
        for rid, count in result.num_scheduled_tokens.items():
            request = self.requests[rid]
            frontier = request.num_computed_tokens - count
            require(frontier >= 0, "unexpected native grant frontier")
            prompt_work = max(0, min(count, self.prompt_lengths[rid] - frontier))
            jobs[rid] = {"request": rid, "grant": count, "frontier_before_grant": frontier,
                         "prompt_work": prompt_work, "scheduler_is_prefill_chunk": request.is_prefill_chunk,
                         "new_worker_request": rid in new_requests,
                         "scheduler_output_history_length": request.num_output_tokens}
            self.emit("grant", **jobs[rid])
        if jobs:
            self.pending_grants[id(result)] = jobs
        return result

    def update_from_output(self, scheduler_output, model_runner_output):
        rows = self.pending_grants.pop(id(scheduler_output), {})
        require(set(rows) == set(scheduler_output.num_scheduled_tokens), "worker output lacks original owned grant")
        result = super().update_from_output(scheduler_output, model_runner_output)
        for row in rows.values():
            self.emit("applied", **row)
        return result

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
                       "job_identity": f"{self.rank}:{job.job_id}", "keys": [key_row(k) for k in job.keys],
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


class ObservedWorker(Worker):
    def load_model(self, *, load_dummy_weights: bool = False) -> None:
        super().load_model(load_dummy_weights=load_dummy_weights)
        root = Path(os.environ["NEXT_PERSISTENCE_STAGE"])
        if root.name != "restore" or os.environ.get("NEXT_PERSISTENCE_VARIANT", "baseline") == "baseline":
            return
        rank = self.parallel_config.data_parallel_rank
        runner = self.model_runner
        build_metadata = runner._build_attention_metadata

        def observe(*args, **kwargs):
            metadata, shared = build_metadata(*args, **kwargs)
            scheduled = kwargs.get("num_scheduled_tokens")
            if scheduled:
                require(len(scheduled) == 1 and isinstance(metadata, dict), "expected isolated eager request")
                ((rid, count),) = scheduled.items()
                index = runner.input_batch.req_ids.index(rid)
                start = int(runner.query_start_loc.np[index])
                end = int(runner.query_start_loc.np[index + 1])
                position = int(runner.input_batch.num_computed_tokens_cpu[index])
                prompt_length = int(runner.input_batch.num_prompt_tokens_cpu_tensor[index])
                require(end - start == count > 0, "native query span does not match grant")
                gdn = {layer: {"prefills": row.num_prefills, "decodes": row.num_decodes,
                               "prefill_tokens": row.num_prefill_tokens, "decode_tokens": row.num_decode_tokens}
                       for layer, row in metadata.items() if type(row).__name__ == "GDNAttentionMetadata"}
                require(bool(gdn), "native GDN execution metadata unavailable")
                with (root / f"worker-rank-{rank}.jsonl").open("a") as stream:
                    stream.write(json.dumps({
                        "event": "worker_input", "rank": rank, "pid": os.getpid(), "request": rid,
                        "monotonic_ns": time.monotonic_ns(), "position": position, "query_tokens": count,
                        "first_input_token": int(runner.input_ids.np[start]),
                        "last_input_token": int(runner.input_ids.np[end - 1]),
                        "runner_is_prefilling": position < prompt_length, "native_prompt_length": prompt_length,
                        "gdn": gdn,
                    }) + "\n")
            return metadata, shared

        runner._build_attention_metadata = observe

    def determine_available_memory(self) -> int:
        rank = self.parallel_config.data_parallel_rank
        start_ns = time.monotonic_ns()
        print(f"next_persistence memory_profile_start rank={rank} monotonic_ns={start_ns} "
              f"batch_tokens={self.scheduler_config.max_num_batched_tokens}", flush=True)
        available = super().determine_available_memory()
        end_ns = time.monotonic_ns()
        print(f"next_persistence memory_profile_end rank={rank} monotonic_ns={end_ns} "
              f"duration_ns={end_ns - start_ns} available_bytes={available}", flush=True)
        return available

    def persistence_identity(self):
        import torch
        from vllm.distributed import get_ep_group
        rank = self.parallel_config.data_parallel_rank
        ep = get_ep_group()
        model = self.model_runner.get_model()
        names = list(model.named_modules())
        # The graph is live and generation runs through these native modules.
        return {"pid": os.getpid(), "sid": os.getsid(0), "rank": rank, "ep_rank": ep.rank_in_group,
                "linux_start_ticks": int(Path("/proc/self/stat").read_text().rsplit(")", 1)[1].split()[19]),
                "ep_world": ep.world_size, "backend": self.parallel_config.all2all_backend,
                "gpu_uuid": str(torch.cuda.get_device_properties(self.device).uuid),
                "runner": type(self.model_runner).__name__,
                "routed_modules": [n for n,m in names if hasattr(m, "routed_experts")],
                "shared_modules": [n for n,m in names if n.endswith(".shared_expert")],
                "model_class": type(model).__name__,
                "parameter_dtype": str(next(model.parameters()).dtype)}
