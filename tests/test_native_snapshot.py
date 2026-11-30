"""Host-side command-order fixtures; not CUDA Graph or GPU runtime tests."""
import unittest
from contextlib import contextmanager
from types import SimpleNamespace

from h200_research.native_capture import NativeCapture
from h200_research.capture_contract import ReadySlots


class Tensor:
    def __init__(self, size, log, cpu=False):
        self.size, self.log, self.is_cpu = size, log, cpu
    def numel(self): return self.size
    def element_size(self): return 8
    def clone(self): self.log.append("device-clone"); return Tensor(self.size,self.log)
    def copy_(self, value, *, non_blocking):
        self.log.append(("d2h",non_blocking));return self
    def tolist(self): self.log.append("cpu-list");return [7]*self.size
    def cpu(self): raise AssertionError("export must not start a blocking copy")


class Event:
    def __init__(self, log):self.log,self.ready=log,False
    def record(self, stream):self.log.append(("record",stream))
    def query(self):return self.ready
    def synchronize(self):raise AssertionError("no device synchronization")


class CopyStream:
    def __init__(self, log):self.log=log
    def wait_event(self, event):self.log.append("copy-stream-waits-compute-event")


def tape(budget=100):
    log=[]; value=NativeCapture.__new__(NativeCapture)
    value.options={"max_buffer_bytes":budget};value.staging_bytes=20;value.reserved_snapshot_bytes=0
    value.copy_stream=CopyStream(log)
    @contextmanager
    def stream(selected):
        log.append("enter-copy-stream");yield;log.append("exit-copy-stream")
    cuda=SimpleNamespace(Event=lambda **kw:Event(log),current_stream=lambda:"COMPUTE",stream=stream)
    value.torch=SimpleNamespace(cuda=cuda,empty_like=lambda t,**kw:Tensor(t.size,log,cpu=True))
    return value,log


class SnapshotTests(unittest.TestCase):
    def test_slot_map_bytes_are_reserved_before_any_allocation(self):
        value,log=tape(budget=30)
        with self.assertRaisesRegex(ValueError,"including slot maps"):
            value.stage_snapshot({"slot_mapping":Tensor(2,log)})
        self.assertEqual(log,[])
        self.assertEqual(value.reserved_snapshot_bytes,0)

    def test_native_stream_never_waits_for_observation_copy(self):
        value,log=tape()
        slot=value.stage_snapshot({"routes":Tensor(2,log)})
        self.assertEqual(log[:3],["device-clone",("record","COMPUTE"),"enter-copy-stream"])
        self.assertIn("copy-stream-waits-compute-event",log)
        self.assertIn(("d2h",True),log)
        self.assertNotIn("cpu-list",log)
        self.assertIsNot(slot["event"],slot["gpu_event"])

    def test_gpu_completion_alone_cannot_release_host_evidence(self):
        value,log=tape();slot=value.stage_snapshot({"routes":Tensor(2,log)})
        slots=ReadySlots(1);slots.append(slot)
        slot["gpu_event"].ready=True
        self.assertEqual(slots.ready(),[])
        slot["event"].ready=True
        self.assertEqual(len(slots.ready()),1)
        self.assertEqual(NativeCapture.host_values(slot["host"]),{"routes":[7,7]})

    def test_export_rejects_device_tensor_instead_of_copying_it(self):
        with self.assertRaisesRegex(ValueError,"blocking GPU"):
            NativeCapture.host_values(Tensor(1,[]))

    def test_published_clone_is_immutable_when_native_source_is_reused(self):
        value,log=tape();source=Tensor(2,log);slot=value.stage_snapshot({"routes":source})
        source.size=10
        self.assertEqual(slot["gpu"]["routes"].size,2)
        self.assertEqual(value.reserved_snapshot_bytes,16)


if __name__ == "__main__":unittest.main()
