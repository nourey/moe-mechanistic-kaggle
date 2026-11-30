"""CPU contracts for bounded native observations; no runtime or GPU imports."""
from copy import deepcopy

from .contract import digest, require


def token_rows(request_ids, counts, frontiers, prompt_lengths):
    require(len(request_ids) == len(set(request_ids)), "duplicate native request owner")
    require(len(request_ids) == len(counts) == len(frontiers) == len(prompt_lengths), "native InputBatch lengths disagree")
    rows = []
    for rid, count, frontier, prompt in zip(request_ids, counts, frontiers, prompt_lengths):
        require(isinstance(rid, str) and rid and count >= 0 and frontier >= 0 and prompt >= 0, "invalid native row")
        for offset in range(int(count)):
            position = int(frontier) + offset
            rows.append({"row": len(rows), "request_id": rid, "position_from_native_cpu_frontier": position,
                         "prompt_tokens": int(prompt),
                         "phase_from_frontier": "prefill" if position < prompt else "decode"})
    return rows


def split_rows(rows, slices, *, sample_rows):
    require(sample_rows > 0 and len(slices) in (1, 2), "unsupported ubatch/sample bound")
    seen, result = [], []
    for ubatch, span in enumerate(slices):
        start, stop = span
        require(isinstance(start, int) and isinstance(stop, int) and 0 <= start <= stop, "invalid native ubatch slice")
        valid = [deepcopy(r) for r in rows if start <= r["row"] < stop]
        seen += [r["row"] for r in valid]
        for row in valid:
            row["ubatch_row"] = row["row"] - start
        result.append({"ubatch": ubatch, "token_slice": [start, stop], "actual_rows": len(valid),
                       "scheduled_padding_rows": stop - start - len(valid),
                       "sampled_rows": [r for r in valid if r["ubatch_row"] < sample_rows],
                       "sampling": "first declared rows per ubatch; not selected by latency/routing"})
    require(sorted(seen) == list(range(len(rows))) and len(seen) == len(set(seen)),
            "ubatch membership misses or duplicates real token rows")
    return result


def descriptor(submission_id, rows, slices, *, sample_rows, sequence, mode):
    require(isinstance(submission_id, str) and submission_id, "missing transported native submission identity")
    value = {"schema": "moe-native-frame-v1", "submission_id": submission_id, "frame_sequence": sequence,
             "graph_mode_requested": mode, "ubatches": split_rows(rows, slices, sample_rows=sample_rows),
             "positions": "CPU arithmetic provenance; verify against captured actual GPU positions",
             "kind": "REQUEST_FORWARD", "execution_path": []}
    value["descriptor_sha256"] = digest(value)
    return value


def validate_layer_sample(logical, physical, mapping, replicas, local_expert_map):
    """Map correspondence, not a claim that a GEMM or remote dependency executed."""
    require(len(logical) == len(physical), "logical/physical token count mismatch")
    owned = [v for v in local_expert_map if v >= 0]
    require(all(v >= -1 for v in local_expert_map) and sorted(owned) == list(range(len(owned))),
            "ambiguous/noncontiguous native local weight-row ownership")
    local_assignments = 0
    for lrow, prow in zip(logical, physical):
        require(len(lrow) == len(prow), "top-k mismatch")
        for expert, slot in zip(lrow, prow):
            require(0 <= expert < len(mapping), "logical expert outside native map")
            require(0 <= slot < len(local_expert_map), "physical slot outside rank ownership map")
            require(0 < replicas[expert] <= len(mapping[expert]), "invalid native replica count")
            require(slot in mapping[expert][:replicas[expert]], "wrong/stale effective expert placement")
            local_assignments += local_expert_map[slot] >= 0
    return {"status": "MAP_CORRESPONDENCE_PASS", "assignments": sum(map(len, logical)),
            "local_sampled_assignments": local_assignments,
            "execution": "requires native expert/count/dependency evidence; not inferred from routing"}


class ReadySlots:
    """Bounded, never-reused ownership for pending GPU snapshots."""
    def __init__(self, maximum):
        require(maximum > 0, "invalid frame bound")
        self.maximum = maximum
        self.slots = []
        self.dropped = 0

    def append(self, value):
        if len(self.slots) >= self.maximum:
            self.dropped += 1
            return False
        self.slots.append(value)
        return True

    def ready(self):
        # query only: never synchronize or overwrite a pending frame.
        return [s for s in self.slots if not s.get("published") and s["event"].query()]


def receive_outcome(finished, failed):
    finished, failed = set(finished or ()), set(failed or ())
    return {"finished_receiving": sorted(finished), "failed_receiving": sorted(failed),
            "success_candidates": sorted(finished - failed),
            "semantics": "completion publication; subsequent scheduler consumption/continuation required"}
