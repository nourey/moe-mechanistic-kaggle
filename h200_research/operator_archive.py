"""Offline evidence integrity checks. Never execute archived code."""
import hashlib
import json
import re
import stat
import zipfile
from pathlib import Path, PurePosixPath

from .analysis import summarize
from .contract import read, require, write
from .native_qualification import analyze_bundle
from .workload import validate

MANIFEST = "SHA256_MANIFEST.json"


def sha256(path):
    with Path(path).open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def verify(archive, checksum, output=None):
    archive = Path(archive)
    expected = Path(checksum).read_text().rstrip("\n").split("  ", 1)
    require(len(expected) == 2 and expected[1] == archive.name and
            re.fullmatch(r"[0-9a-f]{64}", expected[0]) and sha256(archive) == expected[0],
            "archive checksum mismatch")
    with zipfile.ZipFile(archive) as bundle:
        names = set()
        for info in bundle.infolist():
            name = info.filename
            mode = info.external_attr >> 16
            require(name and not info.is_dir() and not stat.S_ISLNK(mode) and "\\" not in name
                    and ":" not in name and not name.startswith("/")
                    and all(p not in ("", ".", "..") for p in name.split("/"))
                    and name not in names, "unsafe or duplicate archive member")
            names.add(name)
        rows = json.loads(bundle.read(MANIFEST))
        indexed = {row["path"]: row for row in rows}
        require(len(indexed) == len(rows) and names == set(indexed) | {MANIFEST}
                and MANIFEST not in indexed, "archive population mismatch")
        for name, row in indexed.items():
            with bundle.open(name) as stream:
                require(bundle.getinfo(name).file_size == row["bytes"] and
                        hashlib.file_digest(stream, "sha256").hexdigest() == row["sha256"],
                        "member mismatch: " + name)
        if output is not None:
            root = Path(output)
            require(not root.exists(), "extraction target must be new")
            root.mkdir(parents=True)
            # All paths are checked before extraction. Keep archived Python inert.
            for name in sorted(names):
                target = root.joinpath(*PurePosixPath(name).parts)
                target.parent.mkdir(parents=True, exist_ok=True)
                with bundle.open(name) as src, target.open("xb") as dst:
                    import shutil
                    shutil.copyfileobj(src, dst)
    return {"status": "INTEGRITY_PASS", "files": len(rows), "sha256": expected[0]}


def analyze(root, output):
    root = Path(root)
    result = {"status": "OFFLINE_DESCRIPTIVE_ONLY", "episodes": {}, "gaps": [],
              "operator_state": read(root / "STATE.json")}

    def available_rows(path):
        rows = []
        with path.open() as stream:
            for index, line in enumerate(stream, 1):
                if not line.strip():
                    continue
                try:
                    rows.append(json.loads(line))
                except ValueError as error:
                    result["gaps"].append({"file": str(path.relative_to(root)),
                                           "line": index, "reason": str(error)})
        return rows

    for folder in sorted((root / "attempts").glob("*")):
        native = []
        for path in sorted(folder.glob("collection*/**/*.jsonl")):
            try:
                if path.name.startswith(("scheduler-", "worker-")):
                    native.extend(available_rows(path))
            except (OSError, ValueError) as error:
                result["gaps"].append({"file": str(path.relative_to(root)), "reason": str(error)})
        for episode in sorted(folder.glob("*/trace.json")):
            try:
                trace = validate(read(episode))
                result["episodes"][str(episode.parent.relative_to(root))] = summarize(
                    trace, available_rows(episode.with_name("client.jsonl")), read(root / "slo.json"))
            except (OSError, ValueError, KeyError) as error:
                result["gaps"].append({"file": str(episode.relative_to(root)), "reason": str(error)})
        frames = sorted(folder.glob("collection*/**/native-frame-*.json"))
        if frames:
            try:
                report = analyze_bundle([read(p) for p in frames], native)
                report["collection_scope"] = "cumulative Pod snapshot; frames may predate this phase"
                result.setdefault("native", {})[folder.name] = report
            except (OSError, ValueError, KeyError) as error:
                result["gaps"].append({"attempt": folder.name, "reason": str(error)})
    write(output, result)
    return result
