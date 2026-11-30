#!/usr/bin/env python3
"""Write a hash receipt for an already-produced image and SBOM; never builds or scans."""
from __future__ import annotations

import argparse
import json
import re
from pathlib import Path

from apply_native_patch import digest, load_json, receipts

IMAGE_DIGEST = re.compile(r"^sha256:[0-9a-f]{64}$")


def context_receipt(path, lock, manifest, patch):
    context = load_json(path)
    if context.get("schema") != "h200-build-context-v1":
        raise ValueError("unknown build context manifest")
    for name, source in (("runtime.lock.json", lock), ("patches/manifest.json", manifest),
                         ("patches/native-observation.patch", patch)):
        if context.get("inputs", {}).get(name) != digest(source):
            raise ValueError("build context input mismatch: " + name)
    return {"build_context_manifest_sha256": digest(path), "build_context_inputs": context["inputs"]}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--runtime-lock", type=Path, required=True)
    parser.add_argument("--manifest", type=Path, required=True)
    parser.add_argument("--patch", type=Path, required=True)
    parser.add_argument("--image-digest", required=True, help="derived immutable sha256: digest")
    parser.add_argument("--sbom", type=Path, required=True, help="existing SBOM produced by the approved tool")
    parser.add_argument("--context-manifest", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    try:
        if not IMAGE_DIGEST.fullmatch(args.image_digest):
            raise ValueError("image digest must be sha256:<64 lowercase hex characters>")
        if args.output.exists():
            raise ValueError(f"refusing to overwrite receipt: {args.output}")
        lock, manifest = load_json(args.runtime_lock), load_json(args.manifest)
        receipts(lock, manifest, args.patch)
        if not args.sbom.is_file():
            raise ValueError(f"SBOM does not exist: {args.sbom}")
        payload = {
            "schema": "h200-image-receipt-v1",
            "image_digest": args.image_digest,
            "runtime_lock_sha256": digest(args.runtime_lock),
            "native_patch_sha256": digest(args.patch),
            "native_manifest_sha256": digest(args.manifest),
            "sbom_sha256": digest(args.sbom),
            "native_source_receipts": manifest["files"],
            **context_receipt(args.context_manifest, args.runtime_lock, args.manifest, args.patch),
        }
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    except (OSError, ValueError) as error:
        parser.error(str(error))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
