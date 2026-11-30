"""CPU-only checks for the H200 sealed native-patch procedure."""
from __future__ import annotations

import hashlib
import importlib.util
import json
import tempfile
import unittest
import sys
from unittest.mock import patch
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location("h200_native_patch", ROOT / "deploy/openshift/h200/image/apply_native_patch.py")
assert SPEC and SPEC.loader
MODULE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MODULE)


class H200BuildTests(unittest.TestCase):
    lock = {"schema": "moe-runtime-build-v1", "vllm_revision": "d" * 40}

    def test_hash_verified_patch_applies_without_git(self) -> None:
        before, after = "one\ntwo\n", "one\nthree\n"
        patch = "--- a/vllm/example.py\n+++ b/vllm/example.py\n@@ -1,2 +1,2 @@\n one\n-two\n+three\n"
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory); target = root / "vllm/example.py"; target.parent.mkdir()
            target.write_text(before); patch_path = root / "native.patch"; patch_path.write_text(patch)
            manifest = {"schema": "h200-native-observation-patch-v1", "vllm_revision": "d" * 40,
                        "patch_sha256": hashlib.sha256(patch.encode()).hexdigest(), "files": [
                            {"path": "vllm/example.py", "original_sha256": hashlib.sha256(before.encode()).hexdigest(),
                             "patched_sha256": hashlib.sha256(after.encode()).hexdigest()}]}
            MODULE.verify_and_apply(self.lock, manifest, patch_path, root)
            self.assertEqual(target.read_text(), after)

    def test_rejects_unpinned_installed_file_before_write(self) -> None:
        patch = "--- a/vllm/example.py\n+++ b/vllm/example.py\n@@ -1 +1 @@\n-old\n+new\n"
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory); target = root / "vllm/example.py"; target.parent.mkdir()
            target.write_text("changed\n"); patch_path = root / "native.patch"; patch_path.write_text(patch)
            manifest = {"schema": "h200-native-observation-patch-v1", "vllm_revision": "d" * 40,
                        "patch_sha256": hashlib.sha256(patch.encode()).hexdigest(), "files": [
                            {"path": "vllm/example.py", "original_sha256": "a" * 64, "patched_sha256": "b" * 64}]}
            with self.assertRaisesRegex(ValueError, "installed target hash"):
                MODULE.verify_and_apply(self.lock, manifest, patch_path, root)
            self.assertEqual(target.read_text(), "changed\n")

    def test_dockerfile_is_network_closed_and_manifest_bound(self) -> None:
        dockerfile = (ROOT / "deploy/openshift/h200/image/Dockerfile").read_text()
        self.assertIn("FROM vllm/vllm-openai@sha256:", dockerfile)
        self.assertIn("patches/manifest.json", dockerfile)
        self.assertNotIn("git clone", dockerfile)

    def test_plugin_staging_rejects_symlinks_and_excludes_cache(self) -> None:
        build_spec = importlib.util.spec_from_file_location(
            "h200_context", ROOT / "deploy/openshift/h200/image/build_context.py")
        assert build_spec and build_spec.loader
        build = importlib.util.module_from_spec(build_spec)
        with patch.dict(sys.modules, {"apply_native_patch": MODULE}):
            build_spec.loader.exec_module(build)
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory); source, output = root / "src", root / "out"
            source.mkdir(); output.mkdir()
            (source / "module.py").write_text("x = 1\n")
            cache = source / "__pycache__"; cache.mkdir(); (cache / "module.pyc").write_bytes(b"cache")
            build.copy_python_tree(source, output)
            self.assertTrue((output / "module.py").is_file())
            self.assertFalse((output / "__pycache__").exists())
            link = source / "escape.py"; link.symlink_to(root / "outside.py")
            with self.assertRaisesRegex(ValueError, "forbidden symlink"):
                build.copy_python_tree(source, root / "rejected")

    def test_context_seal_hashes_every_staged_file_except_itself(self) -> None:
        build_spec = importlib.util.spec_from_file_location(
            "h200_context", ROOT / "deploy/openshift/h200/image/build_context.py")
        assert build_spec and build_spec.loader
        build = importlib.util.module_from_spec(build_spec)
        with patch.dict(sys.modules, {"apply_native_patch": MODULE}):
            build_spec.loader.exec_module(build)
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory); (root / "nested").mkdir(); (root / "input").write_text("a")
            (root / "nested/file.py").write_text("b")
            build.write_context_manifest(root, ROOT / "deploy/openshift/h200/image/build_context.py")
            manifest = json.loads((root / "BUILD_CONTEXT_MANIFEST.json").read_text())
            self.assertEqual(set(manifest["inputs"]), {"input", "nested/file.py"})
            self.assertNotIn("BUILD_CONTEXT_MANIFEST.json", manifest["inputs"])
            self.assertEqual(manifest["tool"]["kernel_release"], __import__("platform").release())

    def test_image_receipt_rejects_a_context_from_a_different_patch(self):
        spec = importlib.util.spec_from_file_location("h200_receipt", ROOT / "deploy/openshift/h200/image/emit_build_receipt.py")
        receipt = importlib.util.module_from_spec(spec)
        with patch.dict(sys.modules, {"apply_native_patch": MODULE}):
            spec.loader.exec_module(receipt)
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            inputs = {}
            for name in ("runtime.lock.json", "patches/manifest.json", "patches/native-observation.patch"):
                target = root / name; target.parent.mkdir(exist_ok=True)
                target.write_text(name)
                inputs[name] = MODULE.digest(target)
            context = root / "BUILD_CONTEXT_MANIFEST.json"
            context.write_text(json.dumps({"schema":"h200-build-context-v1", "inputs":inputs}))
            args = (context, root/"runtime.lock.json", root/"patches/manifest.json", root/"patches/native-observation.patch")
            self.assertEqual(receipt.context_receipt(*args)["build_context_manifest_sha256"], MODULE.digest(context))
            (root / "patches/native-observation.patch").write_text("different patch")
            with self.assertRaisesRegex(ValueError, "input mismatch"):
                receipt.context_receipt(*args)


if __name__ == "__main__":
    unittest.main()
