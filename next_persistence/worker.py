"""One isolated vLLM lifetime. Invoked by the notebook driver per phase."""
import asyncio
import json
import os
import sys
import time
from dataclasses import asdict
from pathlib import Path

from .contract import (
    CASES, CPU_TIER_BYTES, RESTORE_FLOOR, VARIANTS, frozen_plan, persisted_tail_keys, plan, read, require, write,
)


def records(root):
    return [json.loads(line) for f in sorted(root.glob("rank-*.jsonl")) for line in f.read_text().splitlines()]


async def worker_identities(core):
    # The DP load-balancing client's broadcast utility returns only its first result.
    ranks = (0, 1)
    targets = [rank.to_bytes(2, "little") for rank in ranks]
    require(sorted(core.core_engines) == targets, "expected exactly DP EngineCore targets 0 and 1")
    replies = await asyncio.wait_for(asyncio.gather(*(
        core._call_utility_async("collective_rpc", "persistence_identity", 30, (), None, engine=target)
        for target in targets
    )), timeout=30)
    workers = []
    for rank, reply in zip(ranks, replies, strict=True):
        require(isinstance(reply, list) and len(reply) == 1 and isinstance(reply[0], dict)
                and reply[0].get("rank") == rank, f"expected one matching worker receipt from DP EngineCore {rank}")
        workers.append(reply[0])
    return workers


async def run(spec):
    from vllm import SamplingParams
    from vllm.config import KVTransferConfig
    from vllm.engine.arg_utils import AsyncEngineArgs
    from vllm.inputs import TokensPrompt
    from vllm.v1.attention.backends.registry import AttentionBackendEnum
    from vllm.v1.engine.async_llm import AsyncLLM

    root, phase = Path(spec["out"]), spec["phase"]
    variant = spec.get("variant", "baseline")
    fine_hash, reuse_y1 = VARIANTS[variant]
    strict = spec.get("strict_restore", False) and phase == "restore"
    os.environ.update(NEXT_PERSISTENCE_STAGE=str(root), NCCL_DEBUG="INFO",
                      VLLM_USE_V2_MODEL_RUNNER="0", VLLM_WORKER_MULTIPROC_METHOD="spawn",
                      HF_HUB_OFFLINE="1", TRANSFORMERS_OFFLINE="1", VLLM_ALLOW_INSECURE_SERIALIZATION="0",
                      PYTHONHASHSEED="1525", VLLM_SSM_CONV_STATE_LAYOUT="DS")
    os.environ["NEXT_PERSISTENCE_VARIANT"] = variant
    transfer = None
    if phase != "reference":
        os.environ["NEXT_PERSISTENCE_STORE"] = spec["store"]
        transfer = KVTransferConfig(
            kv_connector="StrictOffloadingConnector" if strict else "OffloadingConnector",
            kv_connector_module_path="next_persistence.strict_connector" if strict else None, kv_role="kv_both",
            kv_load_failure_policy="fail", kv_connector_extra_config={
                "spec_name": "TieringOffloadingSpec", "cpu_bytes_to_use": CPU_TIER_BYTES,
                "offload_prompt_only": True, "secondary_tiers": [
                    {"type": "fs", "root_dir": spec["store"], "n_read_threads": 2,
                     "n_write_threads": 2}], "blocks_per_chunk": 1})
    options = dict(model=spec["model"], dtype="float16", skip_tokenizer_init=True,
        tensor_parallel_size=1, pipeline_parallel_size=1, data_parallel_size=2,
        data_parallel_size_local=2, data_parallel_address="127.0.0.1", enable_expert_parallel=True,
        all2all_backend="allgather_reducescatter", moe_backend="triton", gdn_prefill_backend="triton",
        attention_backend=AttentionBackendEnum.TRITON_ATTN,
        enable_prefix_caching=True, prefix_caching_hash_algo="sha256", mamba_cache_mode="align",
        prefix_match_unit=1 if fine_hash else None,
        enable_chunked_prefill=True, async_scheduling=False, enforce_eager=True,
        max_model_len=8192, max_num_batched_tokens=8192, max_num_seqs=2, gpu_memory_utilization=0.45,
        scheduler_cls="next_persistence.native.ObservedScheduler",
        worker_cls="next_persistence.native.ObservedWorker")
    write(root / "configuration.json", {"engine_args": {**options, "attention_backend": "TRITON_ATTN"},
                                        "kv_transfer": asdict(transfer) if transfer is not None else None,
                                        "pid": os.getpid(), "sid": os.getsid(0), "phase": phase})
    engine = AsyncLLM.from_engine_args(AsyncEngineArgs(**options, kv_transfer_config=transfer))
    try:
        await engine.check_health()
        workers = await worker_identities(engine.engine_core)
        write(root / "workers.json", workers)
        require(len(workers) == 2 and {w["rank"] for w in workers} == {0, 1}
                and {w["ep_rank"] for w in workers} == {0, 1} and len({w["gpu_uuid"] for w in workers}) == 2
                and all(w["ep_world"] == 2 and w["model_class"] == "Qwen3NextForCausalLM"
                        and w["routed_modules"] and w["shared_modules"] and w["parameter_dtype"] == "torch.float16"
                        and w["backend"] == "allgather_reducescatter" and w["runner"] == "GPUModelRunner"
                        and w["sid"] == os.getsid(0) for w in workers), "unexpected physical worker or MoE topology")
        rows = [e for e in records(root) if e["event"] == "layout"]
        require(len(rows) == 2 and len({e["pid"] for e in rows}) == 2, "missing independent native scheduler ranks")
        layouts = {e["rank"]: e["layout"] for e in rows}
        require(set(layouts) == {0, 1} and layouts[0] == layouts[1], "different cache layouts on DP owners")
        write(root / "layouts.json", layouts)
        if phase == "reference":
            vocab = engine.vllm_config.model_config.hf_text_config.vocab_size
            current_plan = (plan(layouts, vocab) if variant == "baseline"
                            else frozen_plan(vocab, max_length=options["max_model_len"]))
            write(Path(spec["plan"]), current_plan)
        elif layouts != {int(k): v for k, v in read(root.parent / "reference/layouts.json").items()}:
            raise ValueError("hybrid cache geometry drift across processes")
        inputs = read(spec["plan"])
        reuse_here = reuse_y1 and phase in ("restore", "empty")
        producer = read(root.parent / "producer/outputs.json") if reuse_here else {}
        # Native input processor translates externally named requests before IPC.
        ids = {}
        assign = engine.input_processor.assign_request_id
        def assigned(request):
            result = assign(request)
            ids[request.external_req_id] = request.request_id
            return result
        engine.input_processor.assign_request_id = assigned
        outputs = {}
        for name in CASES:
            request = inputs[name]
            rid = phase + "-" + name
            # Process Y1 in the producer to trigger the native running-request
            # CoW handoff of the prefix state. Y2 is never sent to the consumer.
            output_count = (1 if variant == "baseline" else 2) if phase == "producer" else 8 - int(reuse_here)
            y1 = producer[name]["tokens"][0] if reuse_here else None
            tokens = request["tokens"] + ([y1] if reuse_here else [])
            extra_args = {"kv_transfer_params": {RESTORE_FLOOR: len(request["tokens"])}} if strict else None
            params = SamplingParams(temperature=0, max_tokens=output_count,
                     ignore_eos=True, seed=1525, logprobs=1, detokenize=False, extra_args=extra_args)
            started = time.monotonic_ns()
            output = None
            async for result in engine.generate(TokensPrompt(prompt_token_ids=tokens), params, rid,
                                                data_parallel_rank=request["rank"]):
                output = result
            require(output is not None and output.finished, "no terminal native output")
            sample, = output.outputs
            outputs[name] = {"native_id": ids[rid], "rank_hint": request["rank"], "tokens": list(sample.token_ids),
                             "logprobs": [per[token].logprob for per, token in zip(sample.logprobs, sample.token_ids)],
                             "finish_reason": sample.finish_reason, "start_ns": started, "end_ns": time.monotonic_ns(),
                             "reused_y1": y1}
            write(root / "outputs.json", outputs)
        if phase == "producer":
            # Wait for FS completions, not client terminal or merely a queued store.
            groups = {g["group"] for g in layouts[0]["groups"]}
            required = {(out["native_id"], group) for out in outputs.values() for group in groups}
            missing, inflight = required, set()
            until = time.monotonic() + 45
            while time.monotonic() < until:
                events = records(root)
                finished = {(e["request"], k["group"]) for e in events
                            if e["event"] == "fs_completed" and e["direction"] == "store" and e["success"]
                            for k in e["keys"]}
                if fine_hash:
                    block = layouts[0]["groups"][0]["block"]
                    for name, output in outputs.items():
                        length = len(inputs[name]["tokens"])
                        if length % block == 0:
                            continue
                        rid = output["native_id"]
                        tail = persisted_tail_keys([e for e in events if e.get("request") == rid], length)
                        tail_groups = set(tail.values())
                        finished.difference_update((rid, group) for group in groups - tail_groups)
                inflight = {e["job_identity"] for e in events if e["event"] == "fs_submitted"} - {
                            e["job_identity"] for e in events if e["event"] == "fs_completed"}
                missing = required - finished
                if not missing and not inflight:
                    break
                await asyncio.sleep(.25)
            else:
                raise ValueError(f"required filesystem stores incomplete: request/group={sorted(missing)}, "
                                 f"in-flight jobs={sorted(inflight)}")
    finally:
        engine.shutdown(timeout=60)


if __name__ == "__main__":
    asyncio.run(run(read(sys.argv[1])))
