"""Explicit CPU-only preparation of the pinned model volume, never automatic."""
import hashlib
from pathlib import Path

from .contract import MODEL, MODEL_REVISION, read, require, write


def prepare(target):
    from huggingface_hub import snapshot_download
    target = Path(target)
    require(not (target / "MODEL_MANIFEST.json").exists(), "model manifest exists; do not overwrite evidence")
    snapshot_download(repo_id=MODEL, revision=MODEL_REVISION, local_dir=str(target),
                      allow_patterns=["*.safetensors", "*.json", "tokenizer.*", "*.jinja"])
    rows = []
    for path in sorted(target.iterdir()):
        if not path.is_file() or path.name.startswith("."):
            continue
        h = hashlib.sha256()
        with path.open("rb") as handle:
            for block in iter(lambda: handle.read(8 * 1024 * 1024), b""):
                h.update(block)
        rows.append({"name": path.name, "bytes": path.stat().st_size, "sha256": h.hexdigest()})
    config = read(target / "config.json")
    require(config.get("quantization_config", {}).get("quant_method") == "fp8", "wrong model quantization")
    manifest = {"repo": MODEL, "revision": MODEL_REVISION, "files": rows,
                "source": "HF snapshot_download at immutable revision; file bytes hashed locally"}
    write(target / "MODEL_MANIFEST.json", manifest)
    return manifest


def prepare_corpus(source, target, model_path):
    from transformers import AutoTokenizer
    import json
    path = Path(model_path)
    manifest = read(path / "MODEL_MANIFEST.json")
    require(manifest["repo"] == MODEL and manifest["revision"] == MODEL_REVISION, "tokenizer provenance mismatch")
    tokenizer = AutoTokenizer.from_pretrained(str(path), local_files_only=True)
    rows = []
    for line in Path(source).read_text().splitlines():
        if not line.strip():
            continue
        row = json.loads(line)
        tokens = tokenizer.encode(row["prompt"], add_special_tokens=False)
        prefix_length = 0
        if row.get("shared_prefix"):
            prefix = tokenizer.encode(row["shared_prefix"], add_special_tokens=False)
            desired_prefix = row["shared_prefix_tokens"]
            require(prefix and desired_prefix > 0, "empty shared prefix")
            prefix = (prefix * ((desired_prefix + len(prefix) - 1) // len(prefix)))[:desired_prefix]
            tokens = prefix + tokens
            prefix_length = len(prefix)
        desired = row.get("target_prompt_tokens")
        if desired:
            require(len(tokens) > 0, "empty tokenized prompt")
            tokens = (tokens * ((desired + len(tokens) - 1) // len(tokens)))[:desired]
        rows.append({"id": row["id"], "family": row["family"], "prompt_ids": tokens,
                     "max_tokens": row["max_tokens"], "mode": row["mode"],
                     "prefix_group": row.get("prefix_group"), "shared_prefix_tokens": prefix_length,
                     "synthetic": True})
    result = {"schema": "moe-corpus-v1", "model": MODEL, "tokenizer_revision": MODEL_REVISION,
              "source_sha256": hashlib.sha256(Path(source).read_bytes()).hexdigest(), "rows": rows,
              "claim": "defined synthetic serving corpus, not production representative"}
    write(target, result)
    return result
