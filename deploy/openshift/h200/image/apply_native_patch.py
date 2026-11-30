#!/usr/bin/env python3
"""Apply a manifest-bound pure-Python vLLM patch without relying on .git."""
from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
import re
from pathlib import Path
from typing import Any

SHA256 = re.compile(r"^[0-9a-f]{64}$")
HUNK = re.compile(r"^@@ -(\d+)(?:,\d+)? \+\d+(?:,\d+)? @@")


def digest_bytes(value: bytes) -> str:
    return hashlib.sha256(value).hexdigest()


def digest(path: Path) -> str:
    return digest_bytes(path.read_bytes())


def load_json(path: Path) -> dict[str, Any]:
    try:
        value = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as error:
        raise ValueError(f"cannot read JSON {path}: {error}") from error
    if not isinstance(value, dict):
        raise ValueError("manifest and runtime lock must be JSON objects")
    return value


def receipts(lock: dict[str, Any], manifest: dict[str, Any], patch: Path) -> dict[str, dict[str, str]]:
    if manifest.get("schema") != "h200-native-observation-patch-v1":
        raise ValueError("unsupported native patch manifest schema")
    if manifest.get("vllm_revision") != lock.get("vllm_revision"):
        raise ValueError("manifest vLLM revision does not match runtime lock")
    if manifest.get("patch_sha256") != digest(patch):
        raise ValueError("native patch hash does not match manifest")
    output: dict[str, dict[str, str]] = {}
    for entry in manifest.get("files", []):
        if not isinstance(entry, dict):
            raise ValueError("invalid patched file receipt")
        path, old, new = entry.get("path"), entry.get("original_sha256"), entry.get("patched_sha256")
        if (not isinstance(path, str) or not path.startswith("vllm/") or ".." in Path(path).parts
                or not isinstance(old, str) or not SHA256.fullmatch(old)
                or not isinstance(new, str) or not SHA256.fullmatch(new) or path in output):
            raise ValueError("invalid or duplicate patched file receipt")
        output[path] = {"original_sha256": old, "patched_sha256": new}
    if not output:
        raise ValueError("manifest requires patched file receipts")
    return output


def parse_patch(patch: Path) -> dict[str, list[tuple[int, list[str]]]]:
    lines = patch.read_text(encoding="utf-8").splitlines(keepends=True)
    files: dict[str, list[tuple[int, list[str]]]] = {}
    current: str | None = None
    index = 0
    while index < len(lines):
        if lines[index].startswith("--- "):
            if index + 1 >= len(lines) or not lines[index + 1].startswith("+++ "):
                raise ValueError("malformed unified diff header")
            old, new = lines[index][4:].strip(), lines[index + 1][4:].strip()
            if not old.startswith("a/") or not new.startswith("b/") or old[2:] != new[2:] or old[2:] in files:
                raise ValueError("patch may only modify unique existing vllm files")
            current = old[2:]
            files[current] = []
            index += 2
            continue
        if lines[index].startswith("@@ "):
            if current is None:
                raise ValueError("hunk without a file header")
            match = HUNK.match(lines[index].rstrip("\n"))
            if not match:
                raise ValueError("malformed hunk header")
            body: list[str] = []
            index += 1
            while index < len(lines) and not lines[index].startswith(("diff --git ", "--- ", "@@ ")):
                item = lines[index]
                if item.startswith("\\") or not item.startswith((" ", "+", "-")):
                    raise ValueError("unsupported patch content")
                body.append(item)
                index += 1
            files[current].append((int(match.group(1)), body))
            continue
        index += 1
    if not files:
        raise ValueError("patch contains no unified file modifications")
    return files


def apply_hunks(original: str, hunks: list[tuple[int, list[str]]]) -> str:
    source, output, cursor = original.splitlines(keepends=True), [], 0
    for start, body in hunks:
        target = start - 1
        if target < cursor or target > len(source):
            raise ValueError("hunks are out of order or outside source")
        output.extend(source[cursor:target]); cursor = target
        for item in body:
            kind, text = item[0], item[1:]
            if kind == "+":
                output.append(text)
                continue
            if cursor >= len(source) or source[cursor] != text:
                raise ValueError("patch context does not match installed file")
            if kind == " ":
                output.append(text)
            cursor += 1
    return "".join(output + source[cursor:])


def default_root() -> Path:
    spec = importlib.util.find_spec("vllm")
    if spec is None or not spec.submodule_search_locations:
        raise ValueError("installed vllm package is not discoverable")
    return Path(next(iter(spec.submodule_search_locations))).parent


def verify_and_apply(lock: dict[str, Any], manifest: dict[str, Any], patch: Path, root: Path | None = None) -> None:
    expected, changes = receipts(lock, manifest, patch), parse_patch(patch)
    if set(expected) != set(changes):
        raise ValueError("patch paths and manifest file receipts must match exactly")
    root, staged = default_root() if root is None else root, {}
    for relative, receipt in expected.items():
        target = root / relative
        if not target.is_file() or digest(target) != receipt["original_sha256"]:
            raise ValueError(f"installed target hash differs from pinned source: {relative}")
        patched = apply_hunks(target.read_text(encoding="utf-8"), changes[relative])
        if digest_bytes(patched.encode()) != receipt["patched_sha256"]:
            raise ValueError(f"patched target hash differs from manifest: {relative}")
        staged[target] = patched
    for target, patched in staged.items():
        target.write_text(patched, encoding="utf-8")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--runtime-lock", type=Path, required=True)
    parser.add_argument("--manifest", type=Path, required=True)
    parser.add_argument("--patch", type=Path, required=True)
    args = parser.parse_args()
    try:
        verify_and_apply(load_json(args.runtime_lock), load_json(args.manifest), args.patch)
    except (OSError, UnicodeError, ValueError) as error:
        parser.error(str(error))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
