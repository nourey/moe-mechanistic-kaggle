"""CPU-only negative controls for native capture provenance contracts.

These tests exercise arithmetic and ownership semantics only.  They do not
establish that a vLLM worker, CUDA graph replay, or GPU kernel emits them.
"""
from __future__ import annotations

import unittest

from h200_research.capture_contract import (
    ReadySlots,
    descriptor,
    receive_outcome,
    split_rows,
    token_rows,
    validate_layer_sample,
)


class _QueryOnlyEvent:
    def __init__(self, ready):
        self.ready = ready
        self.query_calls = 0
        self.synchronize_calls = 0

    def query(self):
        self.query_calls += 1
        return self.ready

    def synchronize(self):
        self.synchronize_calls += 1
        raise AssertionError("ready polling must not synchronize GPU work")


class TokenRowContracts(unittest.TestCase):
    def test_rows_keep_request_identity_frontier_and_phase_across_requests(self):
        rows = token_rows(
            ["request-a", "request-b"], [3, 2], [5, 9], [7, 8]
        )

        self.assertEqual(
            [(row["row"], row["request_id"], row["position_from_native_cpu_frontier"],
              row["phase_from_frontier"]) for row in rows],
            [
                (0, "request-a", 5, "prefill"),
                (1, "request-a", 6, "prefill"),
                (2, "request-a", 7, "decode"),
                (3, "request-b", 9, "decode"),
                (4, "request-b", 10, "decode"),
            ],
        )

    def test_duplicate_request_owner_is_rejected_before_rows_are_made(self):
        with self.assertRaisesRegex(ValueError, "duplicate native request owner"):
            token_rows(["same", "same"], [1, 1], [0, 0], [1, 1])

    def test_parallel_native_vectors_must_have_equal_lengths(self):
        with self.assertRaisesRegex(ValueError, "InputBatch lengths disagree"):
            token_rows(["only"], [1], [0, 1], [1])

    def test_negative_native_row_inputs_are_rejected(self):
        with self.assertRaisesRegex(ValueError, "invalid native row"):
            token_rows(["request"], [-1], [0], [1])


class UBatchContracts(unittest.TestCase):
    def setUp(self):
        self.rows = token_rows(
            ["request-a", "request-b"], [3, 2], [5, 9], [7, 8]
        )

    def test_split_inside_request_and_padding_preserves_actual_row_ownership(self):
        ubatches = split_rows(self.rows, [(0, 2), (2, 6)], sample_rows=1)

        self.assertEqual(ubatches[0]["token_slice"], [0, 2])
        self.assertEqual(ubatches[0]["actual_rows"], 2)
        self.assertEqual(ubatches[0]["scheduled_padding_rows"], 0)
        self.assertEqual([row["request_id"] for row in ubatches[0]["sampled_rows"]], ["request-a"])
        self.assertEqual(ubatches[1]["token_slice"], [2, 6])
        self.assertEqual(ubatches[1]["actual_rows"], 3)
        self.assertEqual(ubatches[1]["scheduled_padding_rows"], 1)
        self.assertEqual(
            [(row["request_id"], row["ubatch_row"]) for row in ubatches[1]["sampled_rows"]],
            [("request-a", 0)],
        )
        self.assertEqual(
            [row["row"] for ubatch in ubatches for row in ubatch["sampled_rows"]], [0, 2]
        )
        self.assertEqual(
            [row["row"] for ubatch in ubatches for row in
             [candidate for candidate in self.rows
              if ubatch["token_slice"][0] <= candidate["row"] < ubatch["token_slice"][1]]],
            [0, 1, 2, 3, 4],
        )

    def test_missing_actual_row_between_ubatches_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "misses or duplicates"):
            split_rows(self.rows, [(0, 2), (3, 5)], sample_rows=1)

    def test_overlapping_ubatch_membership_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "misses or duplicates"):
            split_rows(self.rows, [(0, 3), (2, 5)], sample_rows=1)

    def test_invalid_slice_and_unsupported_sampling_bound_are_rejected(self):
        with self.assertRaisesRegex(ValueError, "invalid native ubatch slice"):
            split_rows(self.rows, [(2, 1)], sample_rows=1)
        with self.assertRaisesRegex(ValueError, "unsupported ubatch/sample bound"):
            split_rows(self.rows, [(0, 5)], sample_rows=0)

    def test_descriptor_carries_only_declared_frame_identity_and_stable_digest(self):
        first = descriptor("submission-17", self.rows, [(0, 2), (2, 6)],
                           sample_rows=1, sequence=4, mode="FULL_AND_PIECEWISE")
        second = descriptor("submission-17", self.rows, [(0, 2), (2, 6)],
                            sample_rows=1, sequence=4, mode="FULL_AND_PIECEWISE")

        self.assertEqual(first["descriptor_sha256"], second["descriptor_sha256"])
        self.assertEqual(first["submission_id"], "submission-17")
        self.assertEqual(first["frame_sequence"], 4)
        self.assertEqual(first["ubatches"][1]["scheduled_padding_rows"], 1)
        self.assertIn("verify against captured actual GPU positions", first["positions"])

    def test_descriptor_rejects_missing_transported_submission_identity(self):
        with self.assertRaisesRegex(ValueError, "missing transported native submission identity"):
            descriptor("", self.rows, [(0, 5)], sample_rows=1, sequence=1, mode="NONE")


class PlacementContracts(unittest.TestCase):
    def test_valid_active_replicas_count_only_slots_owned_by_this_rank(self):
        result = validate_layer_sample(
            logical=[[0, 1], [1, 0]],
            physical=[[0, 2], [3, 1]],
            mapping=[[0, 1], [2, 3]],
            replicas=[2, 2],
            local_expert_map=[0, -1, 1, -1],
        )

        self.assertEqual(result["status"], "MAP_CORRESPONDENCE_PASS")
        self.assertEqual(result["assignments"], 4)
        self.assertEqual(result["local_sampled_assignments"], 2)
        self.assertIn("not inferred", result["execution"])

    def test_top_k_shape_mismatch_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "top-k mismatch"):
            validate_layer_sample([[0, 1]], [[0]], [[0], [1]], [1, 1], [0, 1])

    def test_inactive_replica_is_rejected_as_stale_placement(self):
        with self.assertRaisesRegex(ValueError, "wrong/stale"):
            validate_layer_sample([[0]], [[1]], [[0, 1]], [1], [0, 1])

    def test_slot_outside_this_rank_ownership_table_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "outside rank ownership"):
            validate_layer_sample([[0]], [[1]], [[1]], [1], [0])

    def test_local_rank_rows_are_dense_but_independent_of_logical_expert_ids(self):
        valid = validate_layer_sample([[0]], [[1]], [[1]], [1], [-1, 0])
        self.assertEqual(valid["local_sampled_assignments"], 1)

        with self.assertRaises(ValueError):
            validate_layer_sample([[0]], [[0]], [[0]], [1], [1])


class ReadySlotContracts(unittest.TestCase):
    def test_capacity_is_bounded_and_completed_slot_is_not_reused(self):
        slots = ReadySlots(2)
        first_event, second_event = _QueryOnlyEvent(True), _QueryOnlyEvent(False)
        first = {"event": first_event, "published": False, "frame": "one"}
        second = {"event": second_event, "published": False, "frame": "two"}

        self.assertTrue(slots.append(first))
        self.assertTrue(slots.append(second))
        self.assertEqual(slots.ready(), [first])
        self.assertFalse(slots.append({"event": _QueryOnlyEvent(True), "published": False}))
        self.assertEqual(slots.dropped, 1)
        self.assertEqual(slots.slots, [first, second])

    def test_readiness_uses_query_only_and_skips_published_frames(self):
        slots = ReadySlots(3)
        pending, ready, published = _QueryOnlyEvent(False), _QueryOnlyEvent(True), _QueryOnlyEvent(True)
        slots.append({"event": pending, "published": False})
        ready_frame = {"event": ready, "published": False}
        slots.append(ready_frame)
        slots.append({"event": published, "published": True})

        self.assertEqual(slots.ready(), [ready_frame])
        self.assertEqual((pending.query_calls, ready.query_calls, published.query_calls), (1, 1, 0))
        self.assertEqual((pending.synchronize_calls, ready.synchronize_calls, published.synchronize_calls),
                         (0, 0, 0))

    def test_invalid_slot_bound_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "invalid frame bound"):
            ReadySlots(0)


class ReceiveOutcomeContracts(unittest.TestCase):
    def test_failed_receipt_remains_evidence_but_is_not_a_success_candidate(self):
        outcome = receive_outcome(["completed", "failed-after-finish"], ["failed-after-finish"])

        self.assertEqual(outcome["finished_receiving"], ["completed", "failed-after-finish"])
        self.assertEqual(outcome["failed_receiving"], ["failed-after-finish"])
        self.assertEqual(outcome["success_candidates"], ["completed"])
        self.assertIn("scheduler consumption", outcome["semantics"])

    def test_failed_only_and_duplicate_receipts_never_create_success(self):
        outcome = receive_outcome(["failed", "failed"], ["failed", "orphan-failure"])

        self.assertEqual(outcome["finished_receiving"], ["failed"])
        self.assertEqual(outcome["failed_receiving"], ["failed", "orphan-failure"])
        self.assertEqual(outcome["success_candidates"], [])


if __name__ == "__main__":
    unittest.main()
