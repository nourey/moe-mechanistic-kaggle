"""Bounded experimental device capture, independent of AuxOutputConfig.

No compatibility guard or kernel choice is changed. Tensor writes live inside
the native graph; immutable per-forward clones follow the caller's compute
stream. Pinned host copies run on a dependent observation stream; export only
reads those host copies after their event queries complete.
"""
import json
import functools
import os
import time
from pathlib import Path

from .capture_contract import ReadySlots, descriptor
from .contract import require, digest


class NativeCapture:
    def __init__(self, worker, options):
        import torch
        from vllm.model_executor.layers.fused_moe.routed_experts_capturer import RoutedExpertsCapturer
        from vllm.model_executor.layers.fused_moe.layer import MoERunner
        from vllm.model_executor.layers.fused_moe.router.base_router import BaseRouter
        from vllm.v1.worker.ubatching import dbo_current_ubatch_id

        self.torch, self.worker, self.options = torch, worker, options
        self.collect = os.environ.get("MOE_RESEARCH_MODE", "diagnostic") == "diagnostic"
        self.sink = worker._research_sink
        self.ubatch_id = dbo_current_ubatch_id
        self.active = None
        self.frame_sequence = 0
        self.forward_seen = 0
        self.outside_window = 0
        self.pending = ReadySlots(options["max_frames"])
        self.paths = []
        self.graph_generations = {}
        self.graph_sequence = 0
        self.rows = None
        self.submission_id = None
        self.sequence_by_layer = {}
        runner = worker.model_runner
        cfg, parallel = runner.vllm_config, runner.parallel_config
        require(parallel.tensor_parallel_size == parallel.pipeline_parallel_size == 1
                and parallel.data_parallel_size == 2 and parallel.enable_expert_parallel,
                "native capture qualified contract is TP1/PP1/DP2/EP2 only")
        require(getattr(parallel, "num_ubatches", 2) == 2, "native capture requires exactly two DBO slots")
        self.bindings = []
        model = runner.get_model()
        for name, module in model.named_modules():
            if not isinstance(module, MoERunner):
                continue
            method, router = module._quant_method, module.router
            require(not method.is_monolithic and isinstance(router, BaseRouter),
                    "unsupported natural monolithic/router capture; never substitute a kernel")
            require(router.capture_fn is None, "another routing-capture owner is already bound")
            self.bindings.append((name, module, router))
        require(self.bindings and len({m.layer_id for _, m, _ in self.bindings}) == len(self.bindings),
                "missing or ambiguous native layer identity")
        layers = cfg.model_config.get_total_num_hidden_layers()
        experts = cfg.model_config.get_num_experts()
        topk = cfg.model_config.get_num_experts_per_tok()
        maximum = cfg.scheduler_config.max_num_batched_tokens
        self.layer_ids = sorted(m.layer_id for _, m, _ in self.bindings)
        require(all(0 <= i < layers for i in self.layer_ids), "native layer outside capturer shape")
        # Four native staging buffers, bounded snapshots and map/count witnesses.
        # This is declared observer memory, not model/KV capacity or an overhead proof.
        minimum_bytes = 4 * maximum * layers * topk * 4
        snapshot_bytes = options["max_frames"] * 2 * options["sample_rows"] * layers * topk * 8
        require(minimum_bytes + snapshot_bytes < options["max_buffer_bytes"],
                "declared capture memory budget insufficient before allocation")
        self.logical = [RoutedExpertsCapturer(maximum, cfg) for _ in range(2)]
        self.physical = [RoutedExpertsCapturer(maximum, cfg) for _ in range(2)]
        self.visits = torch.zeros((2, layers, 4), dtype=torch.int32, device=worker.device)
        self.generation = torch.full((1,), -1, dtype=torch.int64, device=worker.device)
        self.route_generations = torch.full((2, layers, 2), -1, dtype=torch.int64, device=worker.device)
        self.layouts = torch.full((2, layers, 4), -1, dtype=torch.int64, device=worker.device)
        self.state_indices = torch.full((2, layers, options["sample_rows"]), -1,
                                       dtype=torch.int64, device=worker.device)
        self.state_codes = torch.zeros((2, layers), dtype=torch.int32, device=worker.device)
        self.state_token_rows = torch.full_like(self.state_indices, -1)
        self.state_query_starts = torch.full((2, layers, options["sample_rows"] + 1), -1,
                                            dtype=torch.int64, device=worker.device)
        self.expert_kinds = {}
        self.state_prefill_indices = torch.full_like(self.state_indices, -1)
        self.shared_order_codes = torch.zeros((2, layers), dtype=torch.int32, device=worker.device)
        self.maps = {}
        self.counts = {}
        self.copy_stream = torch.cuda.Stream(device=worker.device)
        self.reserved_snapshot_bytes = 0
        for name, module, router in self.bindings:
            layer = module.layer_id
            state = router.eplb_state
            require(state is not None, "selected EPLB regime has no initialized layer map")
            routed = getattr(module, "routed_experts", None)
            # Some MoERunner layouts expose RoutedExperts through _quant_method.layer.
            if routed is None:
                routed = getattr(module, "_routed_experts", None)
            expert_map = getattr(routed, "expert_map", None)
            if expert_map is None:
                expert_map = getattr(module, "expert_map", None)
            require(expert_map is not None, "native physical-slot ownership map unavailable")
            self.maps[layer] = [{
                "logical_to_physical": torch.empty_like(state.logical_to_physical_map),
                "replicas": torch.empty_like(state.logical_replica_count),
                "local_expert_map": torch.empty_like(expert_map),
            } for _ in range(2)]
            self.counts[layer] = [torch.full((routed.local_num_experts,), -1,
                dtype=torch.int64, device=worker.device) for _ in range(2)]
            if os.environ.get("MOE_RESEARCH_MODE", "diagnostic") == "diagnostic":
                self._bind_router(layer, router, expert_map)
                self._bind_experts(layer, module)
        if os.environ.get("MOE_RESEARCH_MODE", "diagnostic") == "diagnostic":
            self._bind_shared_and_state(model)
        # Include map/count staging and snapshot copies in the strict budget.
        actual = sum(t.numel() * t.element_size() for c in self.logical + self.physical for t in [c.device_buffer])
        actual += sum(t.numel() * t.element_size() for t in (self.visits, self.generation, self.route_generations))
        actual += sum(t.numel() * t.element_size() for t in (self.layouts, self.state_indices, self.state_codes, self.state_prefill_indices, self.shared_order_codes,
                                                           self.state_token_rows, self.state_query_starts))
        map_bytes = sum(t.numel() * t.element_size() for pairs in self.maps.values() for pair in pairs for t in pair.values())
        count_bytes = sum(t.numel() * t.element_size() for pair in self.counts.values() for t in pair)
        auxiliary = sum(t.numel() * t.element_size() for t in (self.visits, self.route_generations, self.layouts, self.state_indices, self.state_prefill_indices, self.shared_order_codes,
                         self.state_codes, self.state_token_rows, self.state_query_starts))
        require(actual + (1 + options["max_frames"]) * (map_bytes + count_bytes) + snapshot_bytes
                + options["max_frames"] * (auxiliary + 2 * options["sample_rows"] * 16) < options["max_buffer_bytes"],
                "actual observer allocation exceeds declared memory budget")
        self.staging_bytes = actual + map_bytes + count_bytes
        self.sink.emit("native_capture_installed", layers=self.layer_ids,
            staging_bytes=actual + map_bytes + count_bytes, declared_max_bytes=options["max_buffer_bytes"],
            max_frames=options["max_frames"], sample_rows=options["sample_rows"],
            source="standalone RoutedExpertsCapturer; AuxOutputConfig untouched",
            qualification="UNQUALIFIED_H200_GRAPH_DBO_STREAMS")

    def _bind_router(self, layer, router, expert_map):
        original = router._apply_eplb_mapping
        def logical(ids):
            ub = self.ubatch_id()
            self.logical[ub].capture(layer, ids)
            self.route_generations[ub, layer, 0].copy_(self.generation[0])
            self.visits[ub, layer, 0].add_(1)
        def mapped(ids):
            result = original(ids)
            ub = self.ubatch_id()
            self.physical[ub].capture(layer, result)
            self.route_generations[ub, layer, 1].copy_(self.generation[0])
            maps = self.maps[layer][ub]
            maps["logical_to_physical"].copy_(router.eplb_state.logical_to_physical_map)
            maps["replicas"].copy_(router.eplb_state.logical_replica_count)
            maps["local_expert_map"].copy_(expert_map)
            self.visits[ub, layer, 1].add_(1)
            return result
        router.set_capture_fn(logical)
        router._apply_eplb_mapping = mapped

    def observe_expert_counts(self, layer, counts):
        """Called on the native expert path; graph-resident copy, no CPU read."""
        if counts is not None:
            ub = self.ubatch_id()
            target = self.counts[layer][ub]
            n = counts.numel()
            target[:n].copy_(counts.reshape(-1))
            self.visits[ub, layer, 2].add_(1)

    def observe_shared(self, layer):
        self.visits[self.ubatch_id(), layer, 3].add_(1)

    def _bind_experts(self, layer, module):
        kernel = getattr(module._quant_method, "moe_kernel", None)
        implementation = getattr(kernel, "impl", None)
        experts = getattr(implementation, "fused_experts", None)
        require(experts is not None and type(experts).__name__ in ("DeepGemmExperts", "BatchedDeepGemmExperts"),
                "selected native FP8 expert implementation unavailable; no substitution")
        original = experts.apply
        @functools.wraps(original)
        def applied(*args, **kwargs):
            result = original(*args, **kwargs)
            meta = kwargs.get("expert_tokens_meta", args[13] if len(args) > 13 else None)
            if meta is not None:
                self.observe_expert_counts(layer, meta.expert_num_tokens)
            return result
        experts.apply = applied
        self.expert_kinds[layer] = type(experts).__name__
        class Layout:
            def expert_layout(_, m_sum, alignment, n, k):
                tensor = self.layouts[self.ubatch_id(), layer]
                for i, value in enumerate((m_sum, alignment, n, k)):
                    tensor[i].fill_(int(value))
        experts._research_observer = Layout()
        self.sink.emit("native_expert_binding", layer=layer, implementation=type(experts).__name__,
                       layout_semantics="HT M_sum is native allocation/alignment; LL shape/expected_m is capacity, not executed work")

    def _bind_shared_and_state(self, model):
        for name, module in model.named_modules():
            parts = name.split(".")
            if "layers" not in parts:
                continue
            i = parts.index("layers")
            if i + 1 >= len(parts) or not parts[i + 1].isdigit():
                continue
            layer = int(parts[i + 1])
            if layer not in self.layer_ids:
                continue
            # Actual native shared MLP (including replicated path). Fused shared
            # execution has no separate module and remains explicitly unseparated.
            if name.endswith("shared_expert"):
                original = module.forward
                def bind_shared(original=original, layer=layer):
                    @functools.wraps(original)
                    def shared(*a, **kw):
                        result = original(*a, **kw)
                        self.observe_shared(layer)
                        return result
                    return shared
                module.forward = bind_shared()
            for code, method in enumerate(("_forward_core", "_forward_core_decode_non_spec", "_forward_core_fused_norm_packed",
                    "_forward_core_fused_norm", "_forward_core_decode_spec_fused_norm",
                    "_forward_core_decode_spec_post_conv_fused_norm"), start=1):
                original = getattr(module, method, None)
                if original is None:
                    continue
                def bind_state(original=original, layer=layer, code=code, method=method, module=module):
                    @functools.wraps(original)
                    def state(*a, **kw):
                        from vllm.forward_context import get_forward_context
                        meta = kw.get("attn_metadata", a[4] if len(a) > 4 else None)
                        if meta is None:
                            raw = get_forward_context().attn_metadata
                            meta = raw.get(module.prefix) if isinstance(raw, dict) else None
                        indices = getattr(meta, "non_spec_state_indices_tensor", None)
                        if indices is not None:
                            ub = self.ubatch_id()
                            n = min(indices.numel(), self.options["sample_rows"])
                            self.state_indices[ub, layer, :n].copy_(indices.reshape(-1)[:n])
                            self.state_codes[ub, layer].fill_(code)
                            tokens = getattr(meta, "non_spec_token_indx", None)
                            query = getattr(meta, "non_spec_query_start_loc", None)
                            if tokens is not None:
                                nt = min(tokens.numel(), self.options["sample_rows"])
                                self.state_token_rows[ub, layer, :nt].copy_(tokens.reshape(-1)[:nt])
                            if query is not None:
                                nq = min(query.numel(), self.options["sample_rows"] + 1)
                                self.state_query_starts[ub, layer, :nq].copy_(query.reshape(-1)[:nq])
                            prefill = getattr(meta, "prefill_state_indices", None)
                            if prefill is not None:
                                np = min(prefill.numel(), self.options["sample_rows"])
                                self.state_prefill_indices[ub, layer, :np].copy_(prefill.reshape(-1)[:np])
                        return original(*a, **kw)
                    return state
                setattr(module, method, bind_state())
            shared = getattr(module, "shared_experts", None)
            if shared is not None:
                original_order = shared._determine_shared_experts_order
                def bind_order(original_order=original_order, layer=layer):
                    def selected(*a, **kw):
                        result = original_order(*a, **kw)
                        code = {"NO_OVERLAP": 1, "MULTI_STREAM_OVERLAPPED": 2,
                                "MK_INTERNAL_OVERLAPPED": 3}.get(result.name, 0)
                        self.shared_order_codes[self.ubatch_id(), layer].fill_(code)
                        return result
                    return selected
                shared._determine_shared_experts_order = bind_order()
                self.sink.emit("native_shared_binding", layer=layer, module=name,
                    implementation=type(shared).__name__,
                    overlap="native selection preserved; legacy HT/LL+EPLB NO_OVERLAP is expected, not forced by observer")

    def begin(self, context, positions, input_ids):
        require(self.active is None, "overlapping host forward ownership")
        if self.submission_id is None or self.rows is None:
            return False  # initialization/profile work is never a request frame
        self.forward_seen += 1
        first = self.options.get("start_forward", 1)
        if not first <= self.forward_seen < first + self.pending.maximum:
            self.outside_window += 1
            return False
        self.frame_sequence = self.forward_seen
        spans = getattr(context, "ubatch_slices", None)
        slices = [(int(s.token_slice.start), int(s.token_slice.stop)) for s in spans] if spans else [(0, positions.shape[-1])]
        mode = getattr(getattr(context, "cudagraph_runtime_mode", None), "name", "UNKNOWN")
        frame = descriptor(self.submission_id, self.rows, slices, sample_rows=self.options["sample_rows"],
                           sequence=self.frame_sequence, mode=mode)
        self.visits.zero_()
        self.generation.fill_(self.frame_sequence)
        self.route_generations.fill_(-1)
        self.layouts.fill_(-1)
        self.state_indices.fill_(-1)
        self.state_codes.zero_()
        self.state_token_rows.fill_(-1)
        self.state_query_starts.fill_(-1)
        self.state_prefill_indices.fill_(-1)
        self.shared_order_codes.zero_()
        for pair in self.counts.values():
            for tensor in pair:
                tensor.fill_(-1)
        self.active = {"descriptor": frame, "positions": positions, "input_ids": input_ids,
                       "slot_mapping": getattr(context, "slot_mapping", {})}
        context._research_observer = self
        return True

    def execution_path(self, path, graph_identity=None):
        if "CAPTURE" in path and graph_identity is not None:
            self.graph_sequence += 1
            self.graph_generations[graph_identity] = self.graph_sequence
            self.sink.emit("native_graph_lifecycle", kind=path, native_graph_identity=graph_identity,
                graph_generation=self.graph_sequence, observer_instance=self.sink.instance,
                semantics="graph construction, not a request execution")
        generation = self.graph_generations.get(graph_identity) if graph_identity is not None else None
        if self.active is not None:
            self.active["descriptor"]["execution_path"].append({"kind": path, "graph_identity": graph_identity,
                                                               "graph_generation": generation})

    def abort(self):
        if self.active is not None:
            self.sink.emit("native_frame_aborted", descriptor=self.active["descriptor"],
                           reason="native forward raised; no completed observation is fabricated")
        self.active = None

    def dummy_begin(self, context, positions, input_ids, is_profile, is_graph_capturing):
        if not self.collect:
            return
        if self.submission_id is None or is_profile or is_graph_capturing:
            context._research_observer = self
            return
        self.rows = []
        if self.begin(context, positions, input_ids):
            self.active["descriptor"]["kind"] = "DUMMY_RANK_PARTICIPATION"

    @staticmethod
    def tree_bytes(tree):
        if isinstance(tree, dict):
            return sum(NativeCapture.tree_bytes(v) for v in tree.values())
        if isinstance(tree, list):
            return sum(NativeCapture.tree_bytes(v) for v in tree)
        return 0 if tree is None else tree.numel() * tree.element_size()

    def stage_snapshot(self, views):
        """Reserve ALL clone/slot-map bytes before allocation; D2H on own stream."""
        size = self.tree_bytes(views)
        require(self.staging_bytes + self.reserved_snapshot_bytes + size <= self.options["max_buffer_bytes"],
                "observation snapshot including slot maps exceeds declared memory budget")
        self.reserved_snapshot_bytes += size
        def clone(value):
            if isinstance(value, dict): return {k: clone(v) for k, v in value.items()}
            if isinstance(value, list): return [clone(v) for v in value]
            return None if value is None else value.clone()
        gpu = clone(views)
        compute_done = self.torch.cuda.Event(enable_timing=False)
        compute_done.record(self.torch.cuda.current_stream())
        def pinned(value):
            if isinstance(value, dict): return {k: pinned(v) for k, v in value.items()}
            if isinstance(value, list): return [pinned(v) for v in value]
            if value is None: return None
            host = self.torch.empty_like(value, device="cpu", pin_memory=True)
            host.copy_(value, non_blocking=True)
            return host
        with self.torch.cuda.stream(self.copy_stream):
            self.copy_stream.wait_event(compute_done)
            host = pinned(gpu)
            copied = self.torch.cuda.Event(enable_timing=False)
            copied.record(self.copy_stream)
        return {"gpu": gpu, "host": host, "gpu_event": compute_done, "event": copied,
                "snapshot_bytes": size}

    @staticmethod
    def host_values(tree):
        if isinstance(tree, dict): return {str(k): NativeCapture.host_values(v) for k, v in tree.items()}
        if isinstance(tree, list): return [NativeCapture.host_values(v) for v in tree]
        if tree is None: return None
        require(tree.is_cpu, "export must never initiate a blocking GPU-to-CPU copy")
        return tree.tolist()

    def end(self):
        if self.active is None:
            return
        frame, self.active = self.active, None
        meta = frame["descriptor"]
        snapshots = []
        for ub in meta["ubatches"]:
            u = ub["ubatch"]
            count = min(self.options["sample_rows"], ub["token_slice"][1] - ub["token_slice"][0])
            start = ub["token_slice"][0]
            snapshots.append({"logical": self.logical[u].device_buffer[:count],
                "physical": self.physical[u].device_buffer[:count],
                "positions": frame["positions"][..., start:start+count],
                "input_ids": frame["input_ids"][start:start+count] if frame["input_ids"] is not None else None,
                "layers": {layer: {**self.maps[layer][u],
                    "expert_counts": self.counts[layer][u]} for layer in self.layer_ids}})
            maps = frame["slot_mapping"]
            maps = maps[u] if isinstance(maps, list) else maps
            snapshots[-1]["native_slot_mapping"] = {name: (tensor[:count] if isinstance(frame["slot_mapping"], list)
                   else tensor[start:start+count]) for name, tensor in (maps or {}).items()}
        staged = self.stage_snapshot({"snapshots": snapshots, "visits": self.visits,
            "route_generations": self.route_generations, "layouts": self.layouts,
            "gdn_state_indices": self.state_indices, "gdn_path_codes": self.state_codes,
            "gdn_token_rows": self.state_token_rows, "gdn_query_starts": self.state_query_starts,
            "gdn_prefill_indices": self.state_prefill_indices, "shared_order_codes": self.shared_order_codes})
        meta["dp_rank"] = self.worker.parallel_config.data_parallel_rank
        meta["ep_rank"] = getattr(self.worker, "_research_ep_rank", None)
        meta["enqueued_monotonic_ns"] = time.monotonic_ns()
        meta["descriptor_sha256"] = digest({k: v for k, v in meta.items() if k != "descriptor_sha256"})
        self.pending.append({"descriptor": meta, **staged})
        self.sink.emit("native_frame_enqueued", descriptor=meta,
            completion="NOT_YET_OBSERVED; worker/host return is not GPU completion")

    def drain_ready(self):
        exported = []
        for slot in self.pending.ready():
            copied = self.host_values(slot["host"])
            value = {"descriptor": slot["descriptor"], "snapshots": copied["snapshots"],
                     "bound_layer_ids": self.layer_ids,
                     "visits": copied["visits"],
                     "route_generations": copied["route_generations"],
                     "native_layouts": copied["layouts"],
                     "gdn_non_spec_state_indices": copied["gdn_state_indices"],
                     "gdn_path_codes": copied["gdn_path_codes"],
                     "gdn_token_rows": copied["gdn_token_rows"],
                     "gdn_query_starts": copied["gdn_query_starts"],
                     "gdn_prefill_state_indices": copied["gdn_prefill_indices"],
                     "native_shared_order_codes": copied["shared_order_codes"],
                     "expert_implementations": self.expert_kinds,
                     "source": {"run": os.environ.get("MOE_RESEARCH_RUN"), "group": os.environ.get("MOE_RESEARCH_GROUP"),
                                "pod_uid": os.environ.get("MOE_RESEARCH_POD_UID"), "observer_instance": self.sink.instance,
                                "pid": os.getpid(), "config_sha256": os.environ.get("MOE_RESEARCH_CONFIG_SHA256")},
                     "published_monotonic_ns": time.monotonic_ns(),
                     "clock_domain": "worker-process-monotonic; not directly cross-node comparable",
                     "expert_counts_semantics": "native expert input masks/counts, not FLOPs/tiles or automatic real-vs-dummy classification",
                     "completion": "CALLER_COMPUTE_STREAM_PREFIX_AND_OBSERVATION_COPY_COMPLETE",
                     "limitations": "not a global stream barrier, per-kernel duration or proof of scheduler application"}
            # No unvisited buffer contents are presented as zero observations.
            for ub, snap in enumerate(value["snapshots"]):
                for layer, flags in enumerate(value["visits"][ub]):
                    if layer not in self.layer_ids or flags[0] != 1 or flags[1] != 1:
                        for row in snap["logical"]: row[layer] = None
                        for row in snap["physical"]: row[layer] = None
                        if str(layer) in snap["layers"]: snap["layers"][str(layer)] = None
                    elif flags[2] == 0:
                        snap["layers"][str(layer)]["expert_counts"] = None
                    if all(v == -1 for v in value["native_layouts"][ub][layer]):
                        value["native_layouts"][ub][layer] = None
                    if value["gdn_path_codes"][ub][layer] == 0:
                        value["gdn_non_spec_state_indices"][ub][layer] = None
                        value["gdn_prefill_state_indices"][ub][layer] = None
                        value["gdn_token_rows"][ub][layer] = None
                        value["gdn_query_starts"][ub][layer] = None
            path = Path(self.sink.root) / f"native-frame-{self.sink.instance}-{value['descriptor']['frame_sequence']}.json"
            path.write_text(json.dumps(value) + "\n")
            slot["published"] = True
            exported.append(str(path))
        return {"exported": exported, "pending": sum(not s.get("published") for s in self.pending.slots),
                "dropped_frames": self.pending.dropped, "outside_declared_window": self.outside_window,
                "reserved_device_snapshot_bytes": self.reserved_snapshot_bytes,
                "reserved_pinned_host_bytes": self.reserved_snapshot_bytes,
                "synchronization": "query pre-enqueued D2H-copy event; no export-time GPU copy or synchronize"}
