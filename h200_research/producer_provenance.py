"""Verify the exact installed producer bytes before loading the model."""
import hashlib
import importlib.util
from pathlib import Path

from .contract import VLLM_REVISION, read, require


def verify_installed(manifest_path, expected_patch, root=None):
    manifest = read(manifest_path)
    require(manifest.get("schema") == "h200-native-observation-patch-v1", "wrong native producer manifest")
    require(manifest.get("vllm_revision") == VLLM_REVISION and expected_patch
            and manifest.get("patch_sha256") == expected_patch, "installed/configured producer identity mismatch")
    if root is None:
        spec = importlib.util.find_spec("vllm")
        require(spec is not None and spec.submodule_search_locations, "installed vLLM location unavailable")
        root = Path(next(iter(spec.submodule_search_locations))).parent
    files = {}
    for entry in manifest["files"]:
        relative = Path(entry["path"])
        require(relative.parts[0] == "vllm" and not relative.is_absolute() and ".." not in relative.parts
                and str(relative) not in files, "invalid producer file identity")
        path = Path(root) / relative
        require(not path.is_symlink() and path.is_file(), "producer source unavailable")
        actual = hashlib.sha256(path.read_bytes()).hexdigest()
        require(actual == entry["patched_sha256"], "installed native producer hash mismatch: " + str(relative))
        files[str(relative)] = actual
    require(files, "empty native producer manifest")
    return {"status": "INSTALLED_SOURCE_HASHES_VERIFIED", "patch_sha256": expected_patch,
            "vllm_revision": VLLM_REVISION, "files": files, "physical_execution": "UNVERIFIED"}
