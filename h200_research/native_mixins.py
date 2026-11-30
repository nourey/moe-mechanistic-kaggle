"""Observation-only native subclasses, isolated from the older dirty observers.

No routing-capture compatibility guard is bypassed. Missing graph/DBO routing
provenance is emitted as UNVERIFIED and prevents a full mechanistic PASS.
"""
import os
import time
import json

from .contract import digest
from .observations import Sink, block_ids, primitive, request_state, schedule_record


class SchedulerObservationMixin:
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._research_sink = Sink("scheduler")
        self._research_seq = 0
        self._research_mode = os.environ.get("MOE_RESEARCH_MODE", "diagnostic")
        self._research_sample_every = max(1, int(os.environ.get("MOE_RESEARCH_SAMPLE_EVERY", "32")))
        self._research_sink.emit("scheduler_initialized", scheduler=type(self).__name__,
            dp_rank=self.parallel_config.data_parallel_rank,
            async_scheduling=self.scheduler_config.async_scheduling,
            max_num_seqs=self.scheduler_config.max_num_seqs,
            max_num_batched_tokens=self.scheduler_config.max_num_batched_tokens,
            max_num_running_reqs=getattr(self, "max_num_running_reqs", None),
            max_num_active_reqs=getattr(self, "max_num_active_reqs", None),
            max_num_scheduled_tokens=getattr(self, "max_num_scheduled_tokens", None),
            observation_semantics="host-native state, not GPU completion")
        if self._research_mode == "diagnostic":
            self._observe_allocations()
        if hasattr(self, "_update_waiting_for_remote_kv"):
            from .native_lifecycle import install_scheduler_transfers
            install_scheduler_transfers(self)

    def _observe_allocations(self):
        manager = self.kv_cache_manager
        allocate, free = manager.allocate_slots, manager.free
        groups = getattr(getattr(manager, "kv_cache_config", None), "kv_cache_groups", None)
        layout = [] if groups is not None else None
        for index, group in enumerate(groups or ()):
            spec = group.kv_cache_spec
            layout.append({"cache_group_index": index, "layer_names": list(group.layer_names),
                "spec_class": type(spec).__name__, "block_size": getattr(spec, "block_size", None),
                "dtype": str(spec.dtype) if hasattr(spec, "dtype") else None,
                "state_shapes": primitive(getattr(spec, "shapes", None)),
                "state_dtypes": [str(v) for v in spec.dtypes] if hasattr(spec, "dtypes") else None,
                "host_resident": getattr(group, "host_resident", None),
                "enable_kv_transfer": getattr(group, "enable_kv_transfer", None),
                "role": str(getattr(group, "role", "UNVERIFIED"))})
        self._research_sink.emit("native_cache_group_layout", cache_groups=layout,
            semantics="configuration of block-ID group indices; not physical transfer or state contents")
        # Preserve the pinned native call's explicitly supplied allocation inputs.
        # Omitted arguments remain unknown here rather than guessed as zero.
        allocation_fields = ("num_new_tokens", "num_new_computed_tokens", "new_computed_blocks",
            "num_lookahead_tokens", "num_external_computed_tokens", "delay_cache_blocks",
            "num_encoder_tokens", "full_sequence_must_fit", "reserved_blocks", "has_scheduled_reqs")

        def allocated(request, *args, **kwargs):
            before = block_ids(manager, request.request_id)
            begin = time.monotonic_ns()
            result = allocate(request, *args, **kwargs)
            self._research_sink.emit("allocation_return", request_id=request.request_id,
                accepted=result is not None, before_blocks=before,
                after_blocks=block_ids(manager, request.request_id),
                num_new_tokens=kwargs.get("num_new_tokens", args[0] if args else None),
                allocation_inputs={name: primitive(kwargs.get(name, args[i] if i < len(args) else None))
                                   for i, name in enumerate(allocation_fields)},
                native_interval_ns=[begin, time.monotonic_ns()],
                semantics="native allocation result; not a physical HBM-free measurement")
            return result

        def freed(request):
            before = block_ids(manager, request.request_id)
            result = free(request)
            self._research_sink.emit("request_release", request_id=request.request_id,
                before_blocks=before, after_blocks=block_ids(manager, request.request_id),
                terminal=request_state(request),
                semantics="KV manager free returned; cached/fenced state must be checked separately")
            return result

        manager.allocate_slots, manager.free = allocated, freed

    def add_request(self, request):
        result = super().add_request(request)
        self._research_sink.emit("native_acceptance", request=request_state(request, self.kv_cache_manager),
                                dp_rank=self.parallel_config.data_parallel_rank)
        return result

    def schedule(self, throttle_prefills=False):
        result = super().schedule(throttle_prefills=throttle_prefills)
        self._research_seq += 1
        if hasattr(result, "research_observation_id"):
            result.research_observation_id = f"{self._research_sink.instance}:{self._research_seq}"
        if self._research_mode == "diagnostic":
            record = schedule_record(result)
            sampled = self._research_seq % self._research_sample_every == 0
            self._research_sink.emit("scheduler_output", sequence=self._research_seq,
                schedule_signature=digest(record), **record,
                submission_id=getattr(result, "research_observation_id", None),
                populations={"running": len(self.running), "waiting": len(self.waiting),
                             "deferred": len(self.deferred_waiting)},
                state=[request_state(r, self.kv_cache_manager) for r in self.requests.values()] if sampled else None,
                detailed_state_sampled=sampled,
                named_guard_decisions="UNVERIFIED; correlate native per-rank metrics and qualified branch evidence")
        return result

    def update_from_output(self, scheduler_output, model_runner_output):
        record = schedule_record(scheduler_output)
        ids = list(record["grants"])
        detailed = self._research_mode == "diagnostic"
        before = {rid: request_state(self.requests.get(rid), self.kv_cache_manager) for rid in ids} if detailed else None
        result = super().update_from_output(scheduler_output, model_runner_output)
        self._research_sink.emit("output_applied", schedule_signature=digest(record),
            submission_id=getattr(scheduler_output, "research_observation_id", None),
            before=before, after={rid: request_state(self.requests.get(rid), self.kv_cache_manager) for rid in ids} if detailed else None,
            unfinished=len(self.requests),
            semantics="scheduler application boundary; not frontend delivery or device wall time")
        return result


class WorkerObservationMixin:
    def load_model(self, *, load_dummy_weights=False):
        options = json.loads(os.environ.get("MOE_RESEARCH_NATIVE_CAPTURE", '{"enabled":false}'))
        provenance = None
        if options.get("enabled"):
            from .producer_provenance import verify_installed
            provenance = verify_installed("/opt/moe-research/native-observation.manifest.json",
                                          os.environ.get("MOE_RESEARCH_NATIVE_PATCH_SHA256"))
        result = super().load_model(load_dummy_weights=load_dummy_weights)
        self._research_sink = Sink("worker")
        self._research_steps = 0
        self._research_current_signature = None
        self._research_last_kernel_witness = None
        self._research_capture = None
        self._research_submission_id = None
        if os.environ.get("MOE_RESEARCH_MODE", "diagnostic") == "diagnostic":
            self._install_batch_hook()
        witness = self._kernel_witness()
        self._research_ep_rank = witness["ep_rank"]
        self._research_sink.emit("worker_initialized", **witness,
            routing_capture={"status": "UNVERIFIED", "reason":
                "native return-routed-experts requires V2 and rejects NIXL; no guard bypass"})
        if provenance is not None:
            self._research_sink.emit("native_producer_provenance", **provenance)
        if options.get("enabled"):
            from vllm.v1.core.sched.output import SchedulerOutput
            if "research_observation_id" not in SchedulerOutput.__dataclass_fields__:
                raise ValueError("native observation patch missing; no guessed submission join")
            from .native_capture import NativeCapture
            self._research_capture = NativeCapture(self, options)
            self._install_forward_capture()
        from .native_lifecycle import NativeLifecycle
        self._research_lifecycle = NativeLifecycle(self, self._research_capture)
        self._research_lifecycle.install_eplb()
        if self._research_capture is not None:
            for _, module, _ in self._research_capture.bindings:
                impl = module._quant_method.moe_kernel.impl
                self._research_lifecycle.wrap_prepare_finalize(impl.prepare_finalize, module.layer_id)
        return result

    def _install_forward_capture(self):
        runner, capture = self.model_runner, self._research_capture
        runner._research_observer = capture
        original = runner._model_forward
        def forward(*a, **kw):
            from vllm.forward_context import get_forward_context
            capture.begin(get_forward_context(), kw["positions"], kw.get("input_ids"))
            try:
                result = original(*a, **kw)
            except BaseException:
                capture.abort()
                raise
            capture.end()
            return result
        if os.environ.get("MOE_RESEARCH_MODE", "diagnostic") == "diagnostic":
            runner._model_forward = forward

    def _install_batch_hook(self):
        runner = self.model_runner
        # V1 and V2 have different actual interfaces. Observe, do not substitute one.
        name = "_prepare_inputs" if hasattr(runner, "_prepare_inputs") else "prepare_inputs"
        original = getattr(runner, name, None)
        if original is None:
            self._research_sink.emit("coverage_gap", mechanism="token_batch_mapping", reason="unknown runner input API")
            return

        def prepared(*args, **kwargs):
            # V1 computes positions from these CPU frontiers. Preserve them
            # before async preparation; actual GPU positions are captured too.
            previous_ids = list(getattr(getattr(runner, "input_batch", None), "req_ids", []))
            frontiers = getattr(getattr(runner, "input_batch", None), "num_computed_tokens_cpu", None)
            frontiers = frontiers[:len(previous_ids)].tolist() if frontiers is not None else None
            prompts = getattr(getattr(runner, "input_batch", None), "num_prompt_tokens", None)
            prompts = prompts[:len(previous_ids)].tolist() if prompts is not None else None
            result = original(*args, **kwargs)
            batch = getattr(runner, "input_batch", result)
            request_ids = list(getattr(batch, "req_ids", []))
            # Only CPU arrays from the known V1 preparation call are copied.
            counts = args[1].tolist() if name == "_prepare_inputs" and len(args) > 1 and hasattr(args[1], "tolist") else None
            ranges, cursor = [], 0
            if counts is not None and len(counts) == len(request_ids):
                for rid, count in zip(request_ids, counts):
                    ranges.append({"request_id": rid, "start_row": cursor, "end_row": cursor + int(count)})
                    cursor += int(count)
            capture = getattr(self, "_research_capture", None)
            if capture is not None:
                from .capture_contract import token_rows
                if previous_ids != request_ids or frontiers is None or prompts is None:
                    raise ValueError("unverified native InputBatch identity/frontier; stop capture")
                capture.rows = token_rows(request_ids, counts, frontiers, prompts)
            self._research_sink.emit("worker_batch", schedule_signature=self._research_current_signature,
                submission_id=getattr(self, "_research_submission_id", None),
                runner=type(runner).__name__, request_ids=request_ids, token_row_ranges=ranges or None,
                coverage="OBSERVED_NATIVE_V1_ROWS" if ranges else "UNVERIFIED_ROW_LAYOUT",
                semantics="prepared rows; no claim of executed/committed tokens or per-ubatch routing")
            return result
        setattr(runner, name, prepared)

    def _kernel_witness(self):
        runner = self.model_runner
        model = runner.get_model() if hasattr(runner, "get_model") else runner.model
        rows = []
        for name, module in model.named_modules():
            routed = getattr(module, "routed_experts", None)
            if routed is None:
                continue
            method = getattr(routed, "quant_method", None)
            kernel = getattr(method, "moe_kernel", None)
            impl = getattr(kernel, "impl", None)
            rows.append({"name": name, "quant_method": type(method).__name__,
                         "kernel": type(kernel).__name__, "implementation": type(impl).__name__,
                         "experts": type(getattr(impl, "fused_experts", None)).__name__,
                         "prepare_finalize": type(getattr(impl, "prepare_finalize", None)).__name__,
                         "monolithic": getattr(method, "is_monolithic", None)})
        if not rows:
            self._research_sink.emit("coverage_gap", mechanism="expert_execution",
                                     reason="no supported routed_experts module layout found")
        import torch
        from vllm.distributed import get_ep_group
        properties = torch.cuda.get_device_properties(self.device)
        ep = get_ep_group()
        return {"runner": type(runner).__name__, "gpu_name": properties.name,
                "gpu_uuid": str(getattr(properties, "uuid", "UNVERIFIED")),
                "gpu_total_memory": properties.total_memory,
                "dp_rank": self.parallel_config.data_parallel_rank,
                "ep_rank": ep.rank_in_group, "ep_world_size": ep.world_size,
                "moe_layers": rows,
                "effective": {"all2all_backend": self.parallel_config.all2all_backend,
                              "enable_eplb": self.parallel_config.enable_eplb,
                              "enable_dbo": self.parallel_config.enable_dbo,
                              "shared_overlap": "native safety-selected; dynamic behavior unverified"}}

    def execute_model(self, scheduler_output):
        self._research_steps += 1
        record = schedule_record(scheduler_output)
        self._research_current_signature = digest(record)
        self._research_submission_id = getattr(scheduler_output, "research_observation_id", None)
        capture = getattr(self, "_research_capture", None)
        if capture is not None:
            if self._research_submission_id is None:
                if scheduler_output.total_num_scheduled_tokens:
                    raise ValueError("real scheduled work lacks transported observation ID")
                self._research_submission_id = f"{self._research_sink.instance}:worker-local-dummy:{self._research_steps}"
            capture.submission_id, capture.rows = self._research_submission_id, None
        lifecycle = getattr(self, "_research_lifecycle", None)
        if lifecycle is not None:
            lifecycle.install_nixl()
            if hasattr(self.model_runner, "input_batch"):
                self.model_runner.input_batch._research_observer = lifecycle
        try:
            result = super().execute_model(scheduler_output)
        finally:
            self._research_submission_id = None
            if capture is not None:
                capture.submission_id = None
        if self._research_steps == 1:
            self._research_sink.emit("native_kernel_witness", **self._kernel_witness())
        self._research_sink.emit("worker_return", schedule_signature=self._research_current_signature,
            submission_id=getattr(scheduler_output, "research_observation_id", None),
            return_type=type(result).__name__,
            semantics="native worker returned; async GPU completion not implied")
        return result

    def research_flush(self):
        # Fixed read-only collector method. No CUDA synchronization, routing mutation or utility dispatch.
        receipt = self._research_sink.snapshot()
        if getattr(self, "_research_capture", None) is not None:
            receipt["native_capture"] = self._research_capture.drain_ready()
        if getattr(self, "_research_lifecycle", None) is not None:
            receipt["native_lifecycle"] = self._research_lifecycle.drain_ready()
        receipt["quiescence"] = "must be established by terminal/native drain records"
        receipt["mechanistic_routing"] = "NATIVE_CAPTURE_IMPLEMENTED_PHYSICAL_QUALIFICATION_REQUIRED"
        return receipt
