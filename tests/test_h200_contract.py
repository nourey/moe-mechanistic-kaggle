"""CPU-only contract tests for the proposed H200 OpenShift overlay.

These tests intentionally exercise the public configuration/rendering and local
observation interfaces.  They do not establish image availability, SCC approval,
cluster scheduling, or H200/model behavior.
"""
from __future__ import annotations

import copy
import json
import tempfile
import unittest
from pathlib import Path

from h200_research.contract import MODEL, read, serving_args, validate_config
from h200_research.deployment import render
from h200_research.observations import Sink, mechanism_coverage, primitive


ROOT = Path(__file__).resolve().parents[1]
EXAMPLE = ROOT / "deploy/openshift/h200/config.example.json"
PINNED_IMAGE = "registry.example/research@sha256:" + "a" * 64


def complete_config(stage=1):
    """Produce a structurally deployable copy without claiming it is qualified."""
    config = read(EXAMPLE)
    config["namespace"] = "moe-test"
    config["stage"] = stage
    config["images"] = {
        "research": PINNED_IMAGE,
        "sidecar": PINNED_IMAGE,
        "epp": PINNED_IMAGE,
        "benchmark": PINNED_IMAGE,
    }
    config["nodes"] = {"primary": "h200-node-a", "secondary": "h200-node-b"}
    config["storage"].update({
        "model_claim": "next-fp8-models",
        "access_mode": "ReadWriteMany",
        "model_manifest_sha256": "b" * 64,
    })
    config["resources"] = {
        "cpu": "24",
        "memory": "192Gi",
        "shm": "32Gi",
        "ephemeral_storage": "100Gi",
    }
    config["site"].update({
        "service_account": "moe-research",
        "scc_name": "restricted-research",
        "gateway_class": "openshift-default",
        "gateway_endpoint": "https://gateway.example.invalid",
        "profiling_policy": "reviewed",
        "transport_qualification": "pending-physical-check",
        "observation_secret": "test-observation-secret",
    })
    config["build"].update({
        "ucx_build_id": "ucx-build-receipt",
        "image_build_receipt_sha256": "c" * 64,
        "native_patch_sha256": "d" * 64,
    })
    return config


def stateful_sets(objects):
    return [obj for obj in objects if obj["kind"] == "StatefulSet"]


def stateful_set(objects, group):
    return next(obj for obj in stateful_sets(objects)
                if obj["metadata"]["labels"]["research.llm-d.ai/group"] == group)


def vllm_container(statefulset):
    containers = statefulset["spec"]["template"]["spec"]["containers"]
    return next(container for container in containers if container["name"] == "vllm")


class H200ConfigurationContractTests(unittest.TestCase):
    def test_native_patch_pin_must_be_an_exact_digest(self):
        config = complete_config()
        config["build"]["native_patch_sha256"] = "reviewed-later"
        with self.assertRaisesRegex(ValueError, "invalid native patch hash"):
            validate_config(config, deployable=True)

    def test_stage1_reserves_four_full_gpus_on_one_explicit_node(self):
        config = complete_config(stage=1)
        objects, check = render(config)

        self.assertEqual(check["groups"], ["p", "d1"])
        self.assertEqual(check["requested_gpus"], 4)
        self.assertEqual(check["nodes_required"], 1)
        self.assertEqual(check["node_granular_reservation_gpus"], 4)
        workloads = stateful_sets(objects)
        self.assertEqual(len(workloads), 2)
        self.assertEqual(
            {w["spec"]["template"]["spec"]["nodeSelector"]["kubernetes.io/hostname"]
             for w in workloads},
            {"h200-node-a"},
        )
        for workload in workloads:
            resources = vllm_container(workload)["resources"]
            self.assertEqual(resources["requests"]["nvidia.com/gpu"], 2)
            self.assertEqual(resources["limits"]["nvidia.com/gpu"], 2)

    def test_stage2_places_d2_on_other_node_and_records_eight_gpu_reservation(self):
        config = complete_config(stage=2)
        objects, check = render(config)

        self.assertEqual(check["groups"], ["p", "d1", "d2"])
        self.assertEqual(check["requested_gpus"], 6)
        self.assertEqual(check["nodes_required"], 2)
        self.assertEqual(check["node_granular_reservation_gpus"], 8)
        self.assertEqual(
            stateful_set(objects, "d2")["spec"]["template"]["spec"]["nodeSelector"],
            {"kubernetes.io/hostname": "h200-node-b"},
        )
        self.assertEqual(
            stateful_set(objects, "d1")["spec"]["template"]["spec"]["nodeSelector"],
            {"kubernetes.io/hostname": "h200-node-a"},
        )

        config["nodes"]["secondary"] = config["nodes"]["primary"]
        with self.assertRaisesRegex(ValueError, "second node"):
            validate_config(config, deployable=True)

    def test_contract_rejects_mig_model_precision_and_source_pin_drift(self):
        cases = (
            ("MIG", lambda c: c["gpu"].update({"mig": True}), "without MIG"),
            ("precision", lambda c: c["model"].update({"precision": "bf16"}), "model/precision"),
            ("sources", lambda c: c["sources"].update({"vllm": "0" * 40}), "source pin"),
        )
        for name, mutate, message in cases:
            with self.subTest(name=name):
                config = complete_config()
                mutate(config)
                with self.assertRaisesRegex(ValueError, message):
                    validate_config(config, deployable=True)

    def test_final_render_fails_closed_but_candidate_gates_every_serving_pod(self):
        unresolved = read(EXAMPLE)
        with self.assertRaisesRegex(ValueError, "unresolved inputs"):
            render(unresolved)

        objects, check = render(unresolved, candidate=True)
        self.assertEqual(check["status"], "NON_DEPLOYABLE")
        workloads = stateful_sets(objects)
        self.assertEqual(len(workloads), 2)
        for workload in workloads:
            self.assertEqual(workload["spec"]["template"]["spec"]["schedulingGates"], [{
                "name": "research.llm-d.ai/unresolved-inputs"
            }])

    def test_group_runtime_keeps_dp2_ep2_and_rendezvous_in_one_namespace(self):
        config = complete_config(stage=2)
        objects, _ = render(config)
        workloads = stateful_sets(objects)
        self.assertEqual({workload["metadata"]["namespace"] for workload in workloads},
                         {config["namespace"]})

        for workload in workloads:
            args = vllm_container(workload)["args"]
            self.assertIn("--data-parallel-size", args)
            self.assertEqual(args[args.index("--data-parallel-size") + 1], "2")
            self.assertEqual(args[args.index("--data-parallel-size-local") + 1], "2")
            self.assertIn("--data-parallel-multi-port-external-lb", args)
            self.assertIn("--data-parallel-supervisor-port", args)
            self.assertEqual(args[args.index("--data-parallel-address") + 1], "127.0.0.1")
            self.assertEqual(args[args.index("--data-parallel-rpc-port") + 1], "5555")
            self.assertIn("--enable-expert-parallel", args)
            resources = vllm_container(workload)["resources"]
            self.assertEqual(resources["limits"]["nvidia.com/gpu"], 2)

    def test_natural_runtime_features_are_retained_without_eager_or_native_aux_flags(self):
        config = complete_config()
        primary = serving_args(config, "p")
        decode = serving_args(config, "d1")

        for args in (primary, decode):
            self.assertIn("--enable-prefix-caching", args)
            self.assertIn("--enable-chunked-prefill", args)
            self.assertIn("--async-scheduling", args)
            self.assertIn("--enable-eplb", args)
            self.assertNotIn("--enforce-eager", args)
            self.assertNotIn("--native-aux", args)
        self.assertNotIn("--enable-dbo", primary)
        self.assertIn("--enable-dbo", decode)

        for field in ("prefix_caching", "chunked_prefill", "async_scheduling", "eplb", "dbo_decode"):
            drifted = complete_config()
            drifted["runtime"][field] = False
            with self.subTest(field=field):
                with self.assertRaises(ValueError):
                    validate_config(drifted, deployable=True)

    def test_rendered_pods_are_restricted_without_fixed_uid_or_privilege(self):
        objects, _ = render(complete_config(stage=2))
        for workload in stateful_sets(objects):
            pod = workload["spec"]["template"]["spec"]
            self.assertFalse(pod["hostNetwork"])
            self.assertFalse(pod["hostPID"])
            self.assertFalse(pod["hostIPC"])
            self.assertTrue(vllm_container(workload)["volumeMounts"][0]["readOnly"])
            for container in pod["containers"]:
                security = container["securityContext"]
                self.assertTrue(security["runAsNonRoot"])
                self.assertFalse(security["allowPrivilegeEscalation"])
                self.assertNotIn("privileged", security)
                # OpenShift assigns the namespace-permitted arbitrary UID/GID.
                self.assertNotIn("runAsUser", security)
                self.assertNotIn("runAsGroup", security)
                self.assertEqual(security["capabilities"]["drop"], ["ALL"])

    def test_rendered_epp_gateway_pool_and_route_limit_e0_to_p_d1_and_v1(self):
        config = complete_config(stage=2)
        objects, _ = render(config)
        by_kind = {}
        for obj in objects:
            by_kind.setdefault(obj["kind"], []).append(obj)

        pool, = by_kind["InferencePool"]
        self.assertEqual(pool["spec"]["selector"]["matchLabels"], {
            "research.llm-d.ai/run": config["run_id"],
            "research.llm-d.ai/e0-discovery": "true",
        })
        self.assertEqual(pool["spec"]["targetPorts"], [{"number": 8000}, {"number": 8001}])
        self.assertEqual(pool["spec"]["endpointPickerRef"], {
            "name": config["run_id"] + "-epp", "kind": "Service", "port": {"number": 9002},
            "failureMode": "FailClose",
        })
        self.assertEqual(
            stateful_set(objects, "d2")["spec"]["template"]["metadata"]["labels"]
            ["research.llm-d.ai/e0-discovery"], "false")

        epp_service, = [service for service in by_kind["Service"]
                        if service["metadata"]["name"] == config["run_id"] + "-epp"]
        self.assertEqual(epp_service["spec"]["ports"], [{
            "name": "ext-proc", "port": 9002, "targetPort": 9002,
            "appProtocol": "kubernetes.io/h2c",
        }])
        self.assertFalse(any(service["spec"].get("type") in ("LoadBalancer", "NodePort")
                             for service in by_kind["Service"]))
        gateway, = by_kind["Gateway"]
        self.assertEqual(gateway["spec"]["listeners"], [{"name": "http", "protocol": "HTTP", "port": 80}])
        route, = by_kind["HTTPRoute"]
        self.assertEqual(route["spec"]["rules"][0]["matches"], [
            {"path": {"type": "PathPrefix", "value": "/v1"}},
        ])
        self.assertEqual(route["spec"]["rules"][0]["backendRefs"], [{
            "group": "inference.networking.k8s.io", "kind": "InferencePool", "name": config["run_id"],
        }])


class _PoisonedValue:
    def __init__(self):
        self.calls = []

    def item(self):
        self.calls.append("item")
        raise AssertionError("Tensor.item must not be called by the observer")

    def cpu(self):
        self.calls.append("cpu")
        raise AssertionError("Tensor.cpu must not be called by the observer")

    def __repr__(self):
        self.calls.append("repr")
        raise AssertionError("repr must not be called by the observer")


class ObservationSafetyTests(unittest.TestCase):
    def test_snapshot_is_nonclosing_and_never_claims_writer_quiescence(self):
        with tempfile.TemporaryDirectory() as temporary:
            sink = Sink("snapshot-contract", root=temporary, limit=3)
            sink.emit("before_snapshot", request_id="one")
            snapshot = sink.snapshot()
            self.assertFalse(snapshot["closed"])
            self.assertEqual(snapshot["events"], 1)
            self.assertIsInstance(snapshot["pending_writer_records"], int)
            self.assertNotIn("quiescent", snapshot)

            sink.emit("after_snapshot", request_id="two")
            receipt = sink.close()
            rows = [json.loads(line) for line in Path(receipt["file"]).read_text().splitlines()]
        self.assertTrue(receipt["closed"])
        self.assertEqual(receipt["events"], 2)
        self.assertEqual(receipt["dropped"], 0)
        self.assertEqual([row["event"] for row in rows],
                         ["before_snapshot", "after_snapshot", "observer_closed"])

    def test_sink_preserves_non_primitives_without_item_cpu_or_repr(self):
        poisoned = _PoisonedValue()
        self.assertEqual(primitive(poisoned)["status"], "UNKNOWN")
        self.assertEqual(poisoned.calls, [])

        with tempfile.TemporaryDirectory() as temporary:
            sink = Sink("primitive-contract", root=temporary, limit=2)
            sink.emit("native_acceptance", payload=poisoned)
            receipt = sink.close()
            self.assertEqual(receipt["dropped"], 0)
            rows = [json.loads(line) for line in Path(receipt["file"]).read_text().splitlines()]
            self.assertEqual(rows[0]["payload"]["status"], "UNKNOWN")
            self.assertEqual(poisoned.calls, [])

    def test_dropped_observations_remain_explicitly_non_successful(self):
        with tempfile.TemporaryDirectory() as temporary:
            sink = Sink("drop-contract", root=temporary, limit=1)
            sink.emit("native_acceptance", request_id="one")
            sink.emit("native_acceptance", request_id="two")
            receipt = sink.close()
            self.assertEqual(receipt["events"], 1)
            self.assertGreater(receipt["dropped"], 0)
            rows = [json.loads(line) for line in Path(receipt["file"]).read_text().splitlines()]
            closed = next(row for row in rows if row["event"] == "observer_closed")
            self.assertGreater(closed["dropped"], 0)

    def test_absent_mechanisms_remain_unverified(self):
        coverage = mechanism_coverage([{"event": "native_acceptance"}])
        self.assertEqual(coverage["actual_owner"]["status"], "OBSERVED")
        self.assertEqual(coverage["expert_execution"]["status"], "UNVERIFIED")
        self.assertEqual(coverage["expert_execution"]["reason"], "no qualified correlated producer")


if __name__ == "__main__":
    unittest.main()
