"""Extra receipts for the temporal filesystem experiment on the existing observer."""
import os

from next_persistence.filesystem import FilesystemObservationMixin

from .native import ObserverAsyncScheduler, ObserverWorker


class TemporalScheduler(FilesystemObservationMixin, ObserverAsyncScheduler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.rank = self.parallel_config.data_parallel_rank
        self.emit("temporal_layout", hash_tokens=self.hash_block_size, groups=[
            {"group": i, "kind": type(g.kv_cache_spec).__name__,
             "block": g.kv_cache_spec.block_size,
             "layers": list(g.layer_names), "shapes": list(getattr(g.kv_cache_spec, "shapes", ()))}
            for i, g in enumerate(self.kv_cache_config.kv_cache_groups)])
        self.observe_connector()

    def emit(self, event, **fields):
        self._research_sink.emit(event, dp_rank=self.rank, **fields)

    def add_request(self, request):
        result = super().add_request(request)
        self.emit("temporal_acceptance", request=request.request_id, cache_salt=request.cache_salt,
                  prompt_tokens=request.num_prompt_tokens)
        return result

    def schedule(self, throttle_prefills=False):
        output = super().schedule(throttle_prefills)
        for rid, count in output.num_scheduled_tokens.items():
            request = self.requests[rid]
            self.emit("temporal_grant", request=rid, count=count,
                      position=request.num_computed_tokens - count,
                      prompt_tokens=request.num_prompt_tokens,
                      prior_outputs=request.num_output_tokens,
                      submission_id=getattr(output, "research_observation_id", None))
        return output


class TemporalWorker(ObserverWorker):
    def load_model(self, *, load_dummy_weights=False):
        result = super().load_model(load_dummy_weights=load_dummy_weights)
        if os.environ["MOE_RESEARCH_GROUP"] == "p":
            return result
        runner = self.model_runner
        original = runner._build_attention_metadata
        rank = self.parallel_config.data_parallel_rank
        first = set()

        def observed(*args, **kwargs):
            metadata, shared = original(*args, **kwargs)
            scheduled = kwargs.get("num_scheduled_tokens")
            if not scheduled:
                return metadata, shared
            for index, rid in enumerate(runner.input_batch.req_ids):
                count = scheduled.get(rid, 0)
                if not count or rid in first:
                    continue
                first.add(rid)
                start = int(runner.query_start_loc.np[index])
                position = int(runner.input_batch.num_computed_tokens_cpu[index])
                # Qualification sends one request at a time. Mixed/DBO batches
                # retain their native captures but do not receive this per-row label.
                gdn = None
                if len(scheduled) == 1 and isinstance(metadata, dict):
                    gdn = {layer: {"decode_tokens": row.num_decode_tokens, "prefill_tokens": row.num_prefill_tokens}
                           for layer, row in metadata.items() if type(row).__name__ == "GDNAttentionMetadata"}
                self._research_sink.emit("temporal_first_worker_input", request=rid, dp_rank=rank,
                    position=position, count=count,
                    native_prompt_tokens=int(runner.input_batch.num_prompt_tokens_cpu_tensor[index]),
                    input_token=int(runner.input_ids.np[start]) if count == 1 else None,
                    gdn=gdn, submission_id=getattr(self, "_research_submission_id", None))
            return metadata, shared

        runner._build_attention_metadata = observed
        return result
