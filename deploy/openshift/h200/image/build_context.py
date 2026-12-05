#!/usr/bin/env python3
"""Create the minimal offline H200 Docker context without copying repository WIP."""
from __future__ import annotations

import argparse
import hashlib
import json
import platform
import shutil
import sys
from pathlib import Path

from apply_native_patch import load_json, parse_patch, receipts


def copy_file(source: Path, destination: Path) -> None:
    destination.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(source, destination)


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def copy_python_tree(source: Path, destination: Path) -> None:
    """Stage only regular Python source files; reject any symlink rather than follow it."""
    if not source.is_dir():
        raise ValueError(f"plugin package is missing: {source}")
    for path in sorted(source.rglob("*"), key=lambda entry: entry.relative_to(source).as_posix()):
        relative = path.relative_to(source)
        if path.is_symlink():
            raise ValueError(f"plugin package contains forbidden symlink: {relative}")
        if path.is_dir():
            continue
        if not path.is_file():
            raise ValueError(f"plugin package contains unsupported entry: {relative}")
        if path.suffix == ".py":
            copy_file(path, destination / relative)


def context_hashes(root: Path) -> dict[str, str]:
    hashes: dict[str, str] = {}
    for path in sorted(root.rglob("*"), key=lambda entry: entry.relative_to(root).as_posix()):
        relative = path.relative_to(root).as_posix()
        if path.is_symlink():
            raise ValueError(f"sealed context contains forbidden symlink: {relative}")
        if path.is_dir():
            continue
        if not path.is_file():
            raise ValueError(f"sealed context contains unsupported entry: {relative}")
        if relative != "BUILD_CONTEXT_MANIFEST.json":
            hashes[relative] = sha256(path)
    return hashes


def write_context_manifest(output: Path, tool: Path) -> None:
    payload = {
        "schema": "h200-build-context-v1",
        "inputs": context_hashes(output),
        "tool": {
            "path": "deploy/openshift/h200/image/build_context.py",
            "sha256": sha256(tool),
            "python_version": sys.version,
            "kernel_release": platform.release(),
        },
    }
    (output / "BUILD_CONTEXT_MANIFEST.json").write_text(
        json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--runtime-lock", type=Path, required=True)
    parser.add_argument("--native-patch", type=Path, required=True)
    parser.add_argument("--native-manifest", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    try:
        if args.output.exists():
            raise ValueError(f"refusing to overwrite existing output: {args.output}")
        lock, manifest = load_json(args.runtime_lock), load_json(args.native_manifest)
        if set(receipts(lock, manifest, args.native_patch)) != set(parse_patch(args.native_patch)):
            raise ValueError("patch paths and manifest file receipts must match exactly")
        image = Path(__file__).resolve().parent
        repository = image.parents[3]
        args.output.mkdir(parents=True)
        copy_file(image / "Dockerfile", args.output / "Dockerfile")
        copy_file(image / "pyproject.toml", args.output / "deploy/openshift/h200/image/pyproject.toml")
        copy_file(image / "apply_native_patch.py", args.output / "image/apply_native_patch.py")
        copy_file(args.runtime_lock, args.output / "runtime.lock.json")
        copy_file(args.native_patch, args.output / "patches/native-observation.patch")
        copy_file(args.native_manifest, args.output / "patches/manifest.json")
        copy_python_tree(repository / "h200_research", args.output / "h200_research")
        for file in ("__init__.py", "contract.py", "filesystem.py", "strict_connector.py"):
            copy_file(repository / "next_persistence" / file, args.output / "next_persistence" / file)
        write_context_manifest(args.output, image / "build_context.py")
    except (OSError, ValueError) as error:
        parser.error(str(error))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
