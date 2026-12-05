"""Observe the pinned native scheduler and filesystem jobs. No replacement KV path."""
import json
import os
import time
from pathlib import Path

from vllm.v1.core.sched.scheduler import Scheduler
from vllm.v1.worker.gpu_worker import Worker

from .contract import require
from .filesystem import FilesystemObservationMixin


class ObservedScheduler(FilesystemObservationMixin, Scheduler):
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
