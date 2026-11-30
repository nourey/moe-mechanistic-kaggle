"""Execute narrowly extracted pinned producer functions with CPU backend fakes."""
import ast
import collections
import dataclasses
import hashlib
import importlib.util
import json
import os
import pickle
import subprocess
import sys
import tempfile
import types
import unittest
from pathlib import Path
from types import SimpleNamespace

from h200_research.contract import VLLM_REVISION
from h200_research.native_lifecycle import NativeLifecycle
from h200_research.producer_provenance import verify_installed

ROOT=Path(__file__).resolve().parents[1]
IMAGE=ROOT/"deploy/openshift/h200/image"
SPEC=importlib.util.spec_from_file_location("native_source_applier",IMAGE/"apply_native_patch.py")
APPLIER=importlib.util.module_from_spec(SPEC);SPEC.loader.exec_module(APPLIER)

def function(text,name,namespace=None):
    tree=ast.parse(text)
    node=next(n for n in ast.walk(tree) if isinstance(n,ast.FunctionDef) and n.name==name)
    node.decorator_list=[]
    module=ast.Module(body=[ast.ImportFrom(module="__future__",names=[ast.alias(name="annotations")],level=0),node],type_ignores=[])
    namespace=namespace or {}
    exec(compile(ast.fix_missing_locations(module),"<pinned-native-function>","exec"),namespace)
    return namespace[name]

class Sink:
    instance="cpu-source-fixture"
    limit=100
    def __init__(self):self.events=[]
    def emit(self,event,**kw):self.events.append({"event":event,**kw})

class Array(list):
    def __getitem__(self,key):
        if isinstance(key,Array):
            if key and isinstance(key[0],bool):return Array(v for v,flag in zip(self,key) if flag)
            return Array(list.__getitem__(self,i) for i in key)
        return super().__getitem__(key)
    def __invert__(self):return Array(not x for x in self)
    def any(self):return any(self)

class NativeSourceTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        source=os.environ.get("VLLM_SOURCE_DIR")
        if not source:raise unittest.SkipTest("set VLLM_SOURCE_DIR to the pinned read-only source checkout")
        cls.manifest=json.loads((IMAGE/"patches/manifest.json").read_text())
        cls.temp=tempfile.TemporaryDirectory()
        cls.stage=Path(cls.temp.name)
        cls.original={}
        for row in cls.manifest["files"]:
            raw=subprocess.check_output(["git","show",VLLM_REVISION+":"+row["path"]],cwd=source)
            cls.original[row["path"]]=raw.decode()
            path=cls.stage/row["path"];path.parent.mkdir(parents=True,exist_ok=True);path.write_bytes(raw)
        APPLIER.verify_and_apply(json.loads((IMAGE.parent/"runtime.lock.json").read_text()),
                                  cls.manifest,IMAGE/"patches/native-observation.patch",cls.stage)
    @classmethod
    def tearDownClass(cls):
        if hasattr(cls,"temp"):cls.temp.cleanup()
    def text(self,path):return (self.stage/path).read_text()

    def test_actual_eleven_pinned_files_apply_and_compile(self):
        self.assertEqual(len(self.manifest["files"]),11)
        for row in self.manifest["files"]:
            path=self.stage/row["path"]
            self.assertEqual(hashlib.sha256(path.read_bytes()).hexdigest(),row["patched_sha256"])
            compile(path.read_text(),row["path"],"exec")

    def test_installed_source_proof_rejects_wrong_patch_and_accepts_exact_bytes(self):
        expected=self.manifest["patch_sha256"]
        receipt=verify_installed(IMAGE/"patches/manifest.json",expected,root=self.stage)
        self.assertEqual(receipt["physical_execution"],"UNVERIFIED")
        with self.assertRaisesRegex(ValueError,"identity mismatch"):
            verify_installed(IMAGE/"patches/manifest.json","0"*64,root=self.stage)

    def test_transported_optional_scheduler_field_defaults_and_pickle_roundtrip(self):
        tree=ast.parse(self.text("vllm/v1/core/sched/output.py"))
        node=next(n for n in tree.body if isinstance(n,ast.ClassDef) and n.name=="SchedulerOutput")
        module=types.ModuleType("_pinned_scheduler_cpu_fixture")
        module.__dict__["dataclass"]=dataclasses.dataclass
        sys.modules[module.__name__]=module
        code=ast.Module(body=[ast.ImportFrom(module="__future__",names=[ast.alias(name="annotations")],level=0),node],type_ignores=[])
        exec(compile(ast.fix_missing_locations(code),"<native-output>","exec"),module.__dict__)
        cls=module.SchedulerOutput
        values={f.name:None for f in dataclasses.fields(cls) if f.default is dataclasses.MISSING and f.default_factory is dataclasses.MISSING}
        value=cls(**values)
        self.assertIsNone(value.research_observation_id)
        value.research_observation_id="core-instance:17"
        self.assertEqual(pickle.loads(pickle.dumps(value)).research_observation_id,"core-instance:17")

    def test_partial_handle_completion_never_becomes_request_completion(self):
        fn=function(self.text("vllm/distributed/kv_transfer/kv_connector/v1/nixl/base_worker.py"),"_pop_done_transfers")
        sink=Sink();observer=NativeLifecycle(SimpleNamespace(_research_sink=sink))
        observer.nixl_engine="native-engine-fixture"
        for h in (1,2):observer.nixl_read_posted("r","remote-r","remote-engine",h,False,[0])
        calls=[]
        wrapper=SimpleNamespace(check_xfer_state=lambda h:"DONE" if h==1 else "PROC",
            get_xfer_telemetry=lambda h:SimpleNamespace(totalBytes=16,descCount=1,xferDuration=2,postDuration=1),
            release_xfer_handle=lambda h:calls.append(("release",h)))
        native=SimpleNamespace(nixl_wrapper=wrapper,xfer_stats=SimpleNamespace(record_transfer=lambda r:None),
            _research_observer=observer,_log_failure=lambda **kw:None,_handle_failed_transfer=lambda *a:False)
        transfers={"r":[1,2]}
        self.assertEqual(fn(native,transfers),(set(),set()))
        self.assertEqual(transfers,{"r":[2]})
        self.assertEqual(calls,[("release",1)])
        self.assertNotIn(1,observer.handle_generations)
        self.assertIn(2,observer.handle_generations)
        states=[e for e in sink.events if e["event"]=="nixl_handle_state"]
        self.assertEqual(states[1]["telemetry"]["bytes"],16)

    def test_mixed_host_device_branch_retains_remote_identity_per_handle(self):
        fn=function(self.text("vllm/distributed/kv_transfer/kv_connector/v1/nixl/pull_worker.py"),
                    "_read_blocks_mixed",{"np":SimpleNamespace(asarray=lambda a:a)})
        observer=NativeLifecycle(SimpleNamespace(_research_sink=Sink()))
        made=[];sent=[]
        def make(kind,local,*args):
            made.append(local);return len(made)
        native=SimpleNamespace(_desc_is_dram_by_block_size={16:Array([True,False])},
            _desc_pos_by_block_size={16:Array([0,1])},_pending_recv_notifs={},
            _recving_transfers=collections.defaultdict(list),region_group_ids=[0,1],
            nixl_wrapper=SimpleNamespace(make_prepped_xfer=make,transfer=sent.append),
            _try_release_xfer_handle=lambda *a:True,_research_observer=observer)
        fn(native,"local-r",16,200,100,300,Array([0,1]),Array([8,9]),"agent",b"opaque",
           research_remote_request_id="remote-r",research_remote_engine="remote-engine")
        self.assertEqual(made,[100,200]);self.assertEqual(sent,[1,2])
        self.assertEqual(native._recving_transfers["local-r"],[1,2])
        rows=[e for e in observer.sink.events if e["event"]=="nixl_read_posted"]
        self.assertEqual([e["remote_request_id"] for e in rows],["remote-r","remote-r"])
        self.assertEqual([e["local_descriptor_memory"] for e in rows],["HOST_DESCRIPTOR","DEVICE_DESCRIPTOR"])

    def test_mamba_copy_observer_sees_bias_before_native_reset(self):
        calls=[]
        fn=function(self.text("vllm/v1/worker/mamba_utils.py"),"preprocess_mamba",{
            "_resolve_fused_precopy":lambda _:None,"cleanup_mamba_state_idx":lambda *a:None,
            "cdiv":lambda a,b:(a+b-1)//b,"collect_mamba_copy_meta":lambda *a:calls.append("copy-plan"),
            "do_mamba_copy_block":lambda *a:calls.append("copy-enqueue")})
        accepted=[4]
        class Observer:
            def mamba_copy_plan(self,*args):
                calls.append(("observed",args,accepted[0]))
        batch=SimpleNamespace(req_ids=["r"],num_accepted_tokens_cpu=accepted,_research_observer=Observer())
        buffers=SimpleNamespace(mamba_group_ids=[1],mamba_spec=SimpleNamespace(num_speculative_blocks=0,block_size=16),offset=0)
        request=SimpleNamespace(num_computed_tokens=17,block_ids=[[1,2],[3,4]])
        fn(SimpleNamespace(num_scheduled_tokens={"r":1},research_observation_id="core:3"),None,
           SimpleNamespace(enable_prefix_caching=True),{"r":0},batch,{"r":request},{},None,buffers)
        self.assertEqual(calls[1][0],"observed")
        self.assertEqual(calls[1][1][5],3)
        self.assertEqual(calls[1][2],4)
        self.assertEqual(accepted,[1])
        self.assertEqual(calls[-1],"copy-enqueue")

    def test_public_compatibility_guards_and_native_optimization_configuration_untouched(self):
        paths={x["path"] for x in self.manifest["files"]}
        self.assertNotIn("vllm/config/vllm.py",paths)
        patch=(IMAGE/"patches/native-observation.patch").read_text()
        self.assertNotIn("enable_return_routed_experts",patch)
        self.assertNotIn("enforce_eager",patch)
        self.assertNotIn("disable_eplb",patch)

if __name__=="__main__":unittest.main()
