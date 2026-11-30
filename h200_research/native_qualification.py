"""Conservative offline checks of native evidence; never issues physical FULL_PASS."""
from .capture_contract import validate_layer_sample
from .contract import digest, require


def analyze_frame(value):
    meta = value["descriptor"]
    require(meta["descriptor_sha256"] == digest({k:v for k,v in meta.items() if k != "descriptor_sha256"}),
            "native frame descriptor hash mismatch")
    require(value.get("completion") == "CALLER_COMPUTE_STREAM_PREFIX_AND_OBSERVATION_COPY_COMPLETE",
            "observation host-copy completion not established")
    require(value.get("source", {}).get("observer_instance"), "worker observation incarnation missing")
    require(value.get("bound_layer_ids") and len(value["bound_layer_ids"]) == len(set(value["bound_layer_ids"])),
            "missing/ambiguous bound MoE layers")
    require(len(meta["ubatches"]) == len(value["snapshots"]), "missing native microbatch snapshot")
    kinds = [r["kind"] for r in meta["execution_path"]]
    if any("CAPTURE" in k for k in kinds):
        return {"status": "CAPTURE_ONLY_NOT_REQUEST_EXECUTION", "frame_sequence": meta["frame_sequence"]}
    if meta["graph_mode_requested"] == "FULL":
        require(any("REPLAY" in k for k in kinds), "full graph execution path unverified")
        require(all(r.get("graph_generation") is not None for r in meta["execution_path"] if "REPLAY" in r["kind"]),
                "replay lacks observed graph construction generation")
    correspondence, frontier_differences = [], []
    for ub, snap in zip(meta["ubatches"], value["snapshots"]):
        lane = ub["ubatch"]
        for layer in value["bound_layer_ids"]:
            require(value["visits"][lane][layer][:2] == [1,1], "missing/repeated logical or physical device write")
            require(value["route_generations"][lane][layer] == [meta["frame_sequence"]] * 2,
                    "stale cached routing generation")
            native = snap["layers"].get(str(layer))
            require(native is not None, "unverified effective layer map")
            logical, physical = [], []
            for row in ub["sampled_rows"]:
                local = row["ubatch_row"]
                require(local < len(snap["logical"]) and local < len(snap["positions"]), "sampled token row absent")
                logical.append(snap["logical"][local][layer]); physical.append(snap["physical"][local][layer])
                position = snap["positions"][local]
                require(isinstance(position, int) and position >= 0, "unsupported/invalid actual GPU token position")
                if position != row["position_from_native_cpu_frontier"]:
                    frontier_differences.append({"request_id": row["request_id"], "actual_position": position,
                        "cpu_frontier_position": row["position_from_native_cpu_frontier"],
                        "status": "REQUIRES_ASYNC_FRONTIER_RECONCILIATION"})
            result = validate_layer_sample(logical, physical, native["logical_to_physical"],
                                           native["replicas"], native["local_expert_map"])
            correspondence.append({"ubatch": lane, "layer": layer, **result})
    return {"status": "OBSERVED_MAP_CORRESPONDENCE", "submission_id": meta["submission_id"],
            "frame_sequence": meta["frame_sequence"], "kind": meta["kind"],
            "layers": correspondence, "frontier_differences": frontier_differences,
            "full_physical_qualification": "UNVERIFIED: inspect native kernels, dependencies, hybrid continuation and observer controls"}


def analyze_bundle(frames, events):
    reports, failures = [], []
    for index, frame in enumerate(frames):
        try:
            reports.append(analyze_frame(frame))
        except (ValueError, KeyError, TypeError, IndexError) as error:
            failures.append({"frame": index, "reason": str(error)})
    ids = [r.get("submission_id") for r in reports if r.get("submission_id")]
    schedule = {r.get("submission_id") for r in events if r.get("event") == "scheduler_output"}
    applied = {r.get("submission_id") for r in events if r.get("event") == "output_applied"}
    request_ids = {r.get("submission_id") for r in reports if r.get("kind") == "REQUEST_FORWARD"}
    joins = {sid: {"scheduler_output_present": sid in schedule, "application_present": sid in applied} for sid in request_ids}
    for frame in frames:
        meta = frame["descriptor"]
        if meta.get("kind") != "REQUEST_FORWARD":
            continue
        sid = meta["submission_id"]
        plans = [e for e in events if e.get("event") == "scheduler_output" and e.get("submission_id") == sid]
        batches = [e for e in events if e.get("event") == "worker_batch" and e.get("submission_id") == sid]
        if len(plans) > 1 or len(batches) > 1:
            failures.append({"submission_id": sid, "reason": "duplicate authoritative scheduler/batch identity"})
        if len(plans) != 1 or len(batches) != 1:
            continue
        grants = {k:v for k,v in plans[0]["grants"].items() if v}
        ranges = batches[0].get("token_row_ranges") or []
        actual = {r["request_id"]:r["end_row"]-r["start_row"] for r in ranges if r["end_row"]>r["start_row"]}
        if grants != actual or sum(u["actual_rows"] for u in meta["ubatches"]) != sum(grants.values()):
            failures.append({"submission_id": sid, "reason": "grant/InputBatch population mismatch"})
        for ub in meta["ubatches"]:
            for row in ub["sampled_rows"]:
                owners = [r["request_id"] for r in ranges if r["start_row"] <= row["row"] < r["end_row"]]
                if owners != [row["request_id"]]:
                    failures.append({"submission_id": sid, "reason": "wrong native request-to-token owner"})
    return {"schema": "moe-native-evidence-check-v1", "status": "INVALID" if failures else "PARTIAL",
            "frames": reports, "failures": failures, "request_submission_joins": joins,
            "duplicate_submission_frames": len(ids) != len(set(ids)),
            "note": "Identity/event presence is not timing order, GPU critical-path attribution or physical acceptance"}
