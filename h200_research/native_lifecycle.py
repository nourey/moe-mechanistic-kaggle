"""Fixed native observation callbacks; no routing, readiness or control policy."""
import functools
import time
from copy import deepcopy

from .capture_contract import receive_outcome
from .observations import primitive, request_state


def wrap_callbacks(result, owner, emit, current_ubatch):
    """Preserve native tuple/callable API and the ORIGINAL operation ownership."""
    owner = deepcopy(owner)
    def wrap(fn, index):
        if not callable(fn):
            return fn
        @functools.wraps(fn)
        def called(*args, **kwargs):
            emit("native_dependency_callback", owner=deepcopy(owner), callback=index,
                 executing_ubatch=current_ubatch(), boundary="HOST_CALLBACK_ENTER_NOT_GPU_DONE")
            value = fn(*args, **kwargs)
            emit("native_dependency_callback", owner=deepcopy(owner), callback=index,
                 executing_ubatch=current_ubatch(), boundary="HOST_CALLBACK_RETURN_NOT_GPU_DONE")
            return value
        return called
    if isinstance(result, tuple):
        return tuple(wrap(fn, i) for i, fn in enumerate(result))
    return wrap(result, 0)


class NativeLifecycle:
    def __init__(self, worker, tape=None):
        self.worker, self.tape = worker, tape
        self.sink = worker._research_sink
        self.operations = 0
        self.handle_generations = {}
        self.handle_states = {}
        self.transfer_sequence = 0
        self.maximum_handles = max(1, getattr(self.sink, "limit", 200000))
        self.handle_observation_gaps = 0
        self.pending_maps = []
        self.map_sequence = 0
        self.errors = []

    def record(self, event, **fields):
        # A detached observation error must never be classified as a NIXL error.
        try:
            self.sink.emit(event, dp_rank=getattr(getattr(self.worker, "parallel_config", None), "data_parallel_rank", None),
                           ep_rank=getattr(self.worker, "_research_ep_rank", None), **fields)
        except Exception as error:
            if len(self.errors) < 16:
                self.errors.append(type(error).__name__)

    def owner(self, layer):
        from vllm.v1.worker.ubatching import dbo_current_ubatch_id
        self.operations += 1
        return {"submission_id": getattr(self.worker, "_research_submission_id", None),
                "layer": layer, "ubatch": dbo_current_ubatch_id(), "operation": self.operations,
                "observer_instance": self.sink.instance}

    def wrap_prepare_finalize(self, instance, layer):
        from vllm.v1.worker.ubatching import dbo_current_ubatch_id
        for name in ("prepare_async", "finalize_async"):
            original = getattr(instance, name, None)
            if original is None:
                continue
            def install(original=original, name=name):
                @functools.wraps(original)
                def observed(*args, **kwargs):
                    if self.tape is None or self.tape.active is None:
                        return original(*args, **kwargs)
                    owner = self.owner(layer)
                    import torch
                    graph_capture = torch.cuda.is_current_stream_capturing()
                    owner["graph_capture"] = graph_capture
                    self.record("native_dependency_submission", owner=owner, method=name,
                        implementation=type(instance).__name__, graph_capture=graph_capture,
                        scope="capture-time only during graphs; replay dependencies need device/profiler qualification")
                    result = original(*args, **kwargs)
                    return wrap_callbacks(result, owner, self.record, dbo_current_ubatch_id)
                return observed
            setattr(instance, name, install())

    def eplb_copy_ready(self, layer, physical_map):
        self.record("eplb_copy_ready", layer=layer,
            physical_to_logical=physical_map.tolist() if physical_map.is_cpu else None,
            semantics="native async copy stream already synchronized; NOT effective weight/map adoption")

    def eplb_copy_plan(self, layer, physical_map):
        if self.map_sequence < 16:
            self.record("eplb_copy_plan", eplb_layer_index=layer,
                proposed_physical_to_logical=physical_map.tolist() if physical_map.is_cpu else None,
                semantics="native CPU proposal before weight transfer; not effective mapping")

    def eplb_commit_enqueued(self, state, layer, boundary):
        self.map_sequence += 1
        if self.tape is None or len(self.pending_maps) >= 16:
            self.record("coverage_gap", mechanism="eplb_completion", reason="bounded device receipt unavailable/full")
            return
        try:
            native_map = state.physical_to_logical_map
            staged = self.tape.stage_snapshot({"map": native_map if layer is None else native_map[layer]})
            self.pending_maps.append({"sequence": self.map_sequence, "layer": layer, "boundary": boundary,
                                      **staged, "published": False})
            self.record("eplb_commit_enqueued", layer=layer, map_sequence=self.map_sequence, boundary=boundary,
                        completion="NOT_YET_OBSERVED")
        except Exception as error:
            if len(self.errors) < 16:
                self.errors.append(type(error).__name__)
            self.record("coverage_gap", mechanism="eplb_completion", reason=type(error).__name__)

    def mamba_copy_plan(self, request_id, submission_id, groups, previous, current, bias, blocks, fused):
        self.record("gdn_state_copy_plan", request_id=request_id, submission_id=submission_id,
            cache_groups=list(groups), previous_column=previous, current_column=current,
            accepted_token_bias=bias, request_block_ids=primitive(blocks), fused_precopy=bool(fused),
            semantics="native plan before accepted-token reset; not completed copy or GDN kernel consumption")

    def nixl_read_posted(self, request_id, remote_request_id, remote_engine, handle, mixed, region_groups, memory_kind=None):
        if handle not in self.handle_generations and len(self.handle_generations) >= self.maximum_handles:
            self.handle_observation_gaps += 1
            return
        self.transfer_sequence += 1
        generation = self.transfer_sequence
        self.handle_generations[handle] = generation
        self.record("nixl_read_posted", request_id=request_id, remote_request_id=remote_request_id,
            remote_engine=remote_engine, handle=handle, handle_generation=generation,
            engine=getattr(self, "nixl_engine", None), mixed_memory=bool(mixed), region_groups=primitive(region_groups),
            local_descriptor_memory=memory_kind,
            semantics="native READ transfer call returned; completion/bytes not inferred")

    def nixl_handle_state(self, request_id, handle, state, telemetry=None):
        key = (request_id, handle)
        generation_state = (self.handle_generations.get(handle), state)
        if self.handle_states.get(key) == generation_state:
            return
        if key not in self.handle_states and len(self.handle_states) >= self.maximum_handles:
            self.handle_observation_gaps += 1
            return
        self.handle_states[key] = generation_state
        observed = None if telemetry is None else {key: primitive(getattr(telemetry, attr, None)) for key, attr in
             (("bytes", "totalBytes"), ("descriptors", "descCount"), ("transfer_microseconds", "xferDuration"),
              ("post_microseconds", "postDuration"))}
        self.record("nixl_handle_state", request_id=request_id, handle=handle,
            handle_generation=self.handle_generations.get(handle), state=state,
            telemetry=observed, engine=getattr(self, "nixl_engine", None),
            semantics="native outcome before handle release; equal numeric IDs across engines never join")

    def nixl_handle_released(self, request_id, handle):
        self.record("nixl_handle_released", request_id=request_id, handle=handle,
                    handle_generation=self.handle_generations.get(handle), engine=getattr(self, "nixl_engine", None))
        self.handle_generations.pop(handle, None)
        self.handle_states.pop((request_id, handle), None)

    def install_nixl(self):
        from vllm.distributed.kv_transfer.kv_transfer_state import has_kv_transfer_group, get_kv_transfer_group
        if not has_kv_transfer_group():
            return
        connector = get_kv_transfer_group()
        native = getattr(connector, "connector_worker", None)
        if native is None or getattr(native, "_research_observer", None) is self:
            return
        native._research_observer = self
        self.nixl_engine = str(native.engine_id)
        original = native.get_transfer_results
        def observed(*args, **kwargs):
            result = original(*args, **kwargs)
            if result.finished_recving or result.failed_recving or result.finished_sending:
                self.record("nixl_completion_publication", engine=self.nixl_engine,
                    **receive_outcome(result.finished_recving, result.failed_recving),
                    finished_sending=sorted(result.finished_sending or ()))
            return result
        native.get_transfer_results = observed
        failure = native._log_failure
        def failed(*a, **kw):
            self.record("nixl_native_failure", arguments=primitive(a), fields=primitive(kw), engine=self.nixl_engine)
            return failure(*a, **kw)
        native._log_failure = failed

    def install_eplb(self):
        eplb = getattr(self.worker.model_runner, "eplb_state", None)
        states = getattr(eplb, "model_states", {}) if eplb is not None else {}
        for state in states.values():
            state._research_observer = self

    def drain_ready(self):
        for row in self.pending_maps:
            if not row["published"] and row["event"].query():
                self.record("eplb_commit_completed", map_sequence=row["sequence"], layer=row["layer"],
                    boundary=row["boundary"], physical_to_logical=row["host"]["map"].tolist(),
                    observed_monotonic_ns=time.monotonic_ns(),
                    semantics="device event query completed; execution snapshots remain mapping authority for each forward")
                row["published"] = True
        return {"pending_maps": sum(not r["published"] for r in self.pending_maps), "observer_errors": self.errors,
                "handle_observation_gaps": self.handle_observation_gaps,
                "active_observed_handles": len(self.handle_generations)}


def install_scheduler_transfers(scheduler):
    sink = scheduler._research_sink
    original = scheduler._update_from_kv_xfer_finished
    def publication(value):
        result = original(value)
        sink.emit("scheduler_kv_publication_consumed",
            finished_receiving=sorted(value.finished_recving or ()),
            finished_sending=sorted(value.finished_sending or ()),
            failed_receiving=sorted(getattr(value, "failed_recving", ()) or ()),
            semantics="native scheduler consumed connector publication; not necessarily runnable or successful")
        return result
    scheduler._update_from_kv_xfer_finished = publication
    waiting = scheduler._update_waiting_for_remote_kv
    def consumed(request):
        failed = request.request_id in scheduler.failed_recving_kv_req_ids
        before = request_state(request, scheduler.kv_cache_manager)
        result = waiting(request)
        sink.emit("scheduler_remote_kv_ready_consumed", request_id=request.request_id, failed=failed,
                  before=before, after=request_state(request, scheduler.kv_cache_manager),
                  semantics="native receive consumed; match later grant/execution/application independently")
        return result
    scheduler._update_waiting_for_remote_kv = consumed
