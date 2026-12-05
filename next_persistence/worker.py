"""One isolated vLLM lifetime. Invoked by the notebook driver per phase."""
import asyncio
import json
import os
import sys
import time
from dataclasses import asdict
from pathlib import Path

from .contract import CASES, CPU_TIER_BYTES, plan, read, require, write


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
    os.environ.update(NEXT_PERSISTENCE_STAGE=str(root), NCCL_DEBUG="INFO",
                      VLLM_USE_V2_MODEL_RUNNER="0", VLLM_WORKER_MULTIPROC_METHOD="spawn",
                      HF_HUB_OFFLINE="1", TRANSFORMERS_OFFLINE="1", VLLM_ALLOW_INSECURE_SERIALIZATION="0",
                      PYTHONHASHSEED="1525", VLLM_SSM_CONV_STATE_LAYOUT="DS")
    transfer = None
    if phase != "reference":
        os.environ["NEXT_PERSISTENCE_STORE"] = spec["store"]
        transfer = KVTransferConfig(kv_connector="OffloadingConnector", kv_role="kv_both",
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
        write(root / "layouts.json", layouts)
        if phase == "reference":
            write(Path(spec["plan"]), plan(layouts, engine.vllm_config.model_config.hf_text_config.vocab_size))
        elif layouts != {int(k): v for k, v in read(root.parent / "reference/layouts.json").items()}:
            raise ValueError("hybrid cache geometry drift across processes")
        inputs = read(spec["plan"])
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
            params = SamplingParams(temperature=0, max_tokens=1 if phase == "producer" else 8,
                     ignore_eos=True, seed=1525, logprobs=1, detokenize=False)
            started = time.monotonic_ns()
            output = None
            async for result in engine.generate(TokensPrompt(prompt_token_ids=request["tokens"]), params, rid,
                                                data_parallel_rank=request["rank"]):
                output = result
            require(output is not None and output.finished, "no terminal native output")
            sample, = output.outputs
            outputs[name] = {"native_id": ids[rid], "rank_hint": request["rank"], "tokens": list(sample.token_ids),
                             "logprobs": [per[token].logprob for per, token in zip(sample.logprobs, sample.token_ids)],
                             "finish_reason": sample.finish_reason, "start_ns": started, "end_ns": time.monotonic_ns()}
            write(root / "outputs.json", outputs)
        if phase == "producer":
            # Wait for FS completions, not client terminal or merely a queued store.
            groups = {g["group"] for g in layouts[0]["groups"]}
            request_ids = {out["native_id"] for out in outputs.values()}
            until = time.monotonic() + 45
            while time.monotonic() < until:
                events = records(root)
                finished = {(e["request"], k["group"]) for e in events
                            if e["event"] == "fs_completed" and e["direction"] == "store" and e["success"]
                            for k in e["keys"]}
                inflight = {e["job_identity"] for e in events if e["event"] == "fs_submitted"} - {
                            e["job_identity"] for e in events if e["event"] == "fs_completed"}
                if finished >= {(req, g) for req in request_ids for g in groups} and not inflight:
                    break
                await asyncio.sleep(.25)
            else:
                raise ValueError("filesystem stores did not complete for every required group")
    finally:
        engine.shutdown(timeout=60)


if __name__ == "__main__":
    asyncio.run(run(read(sys.argv[1])))
