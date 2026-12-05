"""One-node temporal H200 experiment. Deployment is rendered offline."""
import argparse
import asyncio
import json
from pathlib import Path

from .contract import digest, read, require, write
from .metrics import sample
from .operations import package
from .operator import approval
from .replay import replay
from .temporal_deployment import render_temporal, write_temporal_overlay
from .temporal_evidence import (
    compare_arms, native_events, qualify_state, seal_store, summarize_temporal, verify_release, verify_store,
)
from .temporal_workload import endpoints, prepare_corpus, produce, qualify, route_calendar, temporal_calendar
from .workload import validate


def checkpoint(phase, config, files):
    return {"phase": f"temporal-{phase}", "config_sha256": digest(config),
            "inputs": {key: digest(read(path)) for key, path in sorted(files.items()) if path}}


def parser():
    root = argparse.ArgumentParser(description=__doc__)
    commands = root.add_subparsers(dest="command", required=True)
    for name, opts in {
        "template": ("base", "output"),
        "render": ("config", "phase", "output"),
        "corpus": ("config", "model-path", "dataset-revision", "output"),
        "calendar": ("config", "corpus", "partition", "rates", "output"),
        "produce": ("config", "corpus", "endpoints", "output"),
        "seal-store": ("config", "corpus", "references", "native", "store-path", "output"),
        "handoff": ("config", "store", "release", "output"),
        "verify-store": ("store", "store-path", "output"),
        "qualify": ("config", "corpus", "references", "store", "store-verification", "handoff", "endpoints", "output"),
        "audit-qualification": ("config", "references", "store", "clients", "native", "output"),
        "replay": ("config", "corpus", "references", "store", "store-verification", "handoff", "qualification",
                   "trace", "endpoints", "output"),
        "analyze": ("trace", "references", "store", "client", "native", "slo", "output"),
        "compare": ("control", "treatment", "output"),
        "metrics": ("endpoints", "output"),
        "package": ("evidence",),
    }.items():
        p = commands.add_parser(name)
        for field in opts:
            p.add_argument("--" + field, required=True)
        if name in ("produce", "qualify", "replay"):
            gate = p.add_mutually_exclusive_group(required=True)
            gate.add_argument("--checkpoint", action="store_true")
            gate.add_argument("--authorization")
        if name == "render":
            p.add_argument("--candidate", action="store_true")
            p.add_argument("--handoff")
        if name == "corpus":
            for field, default in (("discovery", 512), ("validation", 64), ("qualification", 4),
                                   ("seed", 1525), ("scan", 8192)):
                p.add_argument("--" + field, type=int, default=default)
        if name in ("calendar", "metrics"):
            p.add_argument("--seconds", type=float, required=True)
        if name == "calendar":
            p.add_argument("--drain", type=float, required=True)
        if name == "replay":
            p.add_argument("--arm", choices=("discovery", "control", "treatment"), required=True)
            p.add_argument("--activate-at-plateau", type=int)
        if name == "metrics":
            p.add_argument("--interval", type=float, required=True)
    return root


def live(args, config):
    files = {key: getattr(args, key, None) for key in
             ("corpus", "references", "store", "store_verification", "handoff", "qualification", "trace", "endpoints")}
    expected = checkpoint(args.command, config, files)
    if args.command == "replay":
        expected.update(arm=args.arm, activate_at_plateau=args.activate_at_plateau)
    if args.checkpoint:
        return expected
    receipt = approval(args.authorization, expected)
    handoff = read(args.handoff) if args.command != "produce" else None
    render_temporal(config, "consumers" if handoff else "producer", handoff=handoff)
    corpus = read(args.corpus)
    rank_map = endpoints(read(args.endpoints), ("p",) if args.command == "produce" else ("d1", "d2"))
    output = Path(args.output)
    require(not output.exists(), "use a fresh output path")
    output.parent.mkdir(parents=True, exist_ok=True)
    if args.command == "produce":
        return asyncio.run(produce(config, corpus, rank_map, output))
    refs, store = read(args.references), read(args.store)
    require(store["status"] == "VERIFIED_EXACT_PROMPT_END" and store["config_sha256"] == digest(config)
            and store["reference_sha256"] == digest(refs) and store["corpus_sha256"] == digest(corpus)
            and handoff["store_sha256"] == digest(store),
            "unverified or mismatched producer state")
    verification = read(args.store_verification)
    require(verification["status"] == "SEALED_FILES_MATCH" and verification["store_sha256"] == digest(store)
            and verification["verified_files"] > 0, "verify sealed files on the consumer mount before traffic")
    if args.command == "qualify":
        return asyncio.run(qualify(config, corpus, refs, rank_map, output))
    reviewed = read(args.qualification)
    require(reviewed["status"] == "STATE_PASS" and reviewed["store_sha256"] == digest(store)
            and reviewed["config_sha256"] == digest(config) and bool(receipt.get("physical_mechanism_evidence")),
            "physical state qualification and reviewed EP/kernel/observer evidence required")
    trace = validate(read(args.trace))
    require(trace["mode"] == "temporal", "use a frozen temporal calendar")
    plateau = args.activate_at_plateau
    require((args.arm == "discovery" and plateau is None) or
            (args.arm != "discovery" and type(plateau) is int and 0 < plateau < len(trace["periods"])),
            "matched arms require a reviewed intervention plateau")
    cutoff = trace["periods"][plateau]["start_offset_ns"] if plateau is not None else None
    bindings = route_calendar(trace, corpus, refs, rank_map, activate_after=cutoff, control=args.arm == "control")
    records = asyncio.run(replay(config, trace, output, dispatch=lambda offer, _: bindings[offer["request_id"]]))
    normal = sum(row["event"] == "terminal" and row["status"] == "NORMAL" for row in records)
    write(output / "TEMPORAL_RUN.json", {"arm": args.arm, "activation_offset_ns": cutoff, "normal": normal,
          "planned_bindings": {ident: binding for ident, (_, _, binding) in bindings.items()},
          "checkpoint": expected})
    require(normal == len(bindings), "client outcomes incomplete; preserve this attempt")
    return {"evidence": str(output)}


def main(argv=None):
    p = parser()
    args = p.parse_args(argv)
    name = args.command
    try:
        config = read(args.config) if hasattr(args, "config") else None
        if name == "template":
            value = read(args.base)
            value["temporal"] = {"state_claim": None, "store_id": None, "cpu_tier_bytes_per_rank": None}
        elif name == "render":
            value = write_temporal_overlay(config, args.phase, args.output, candidate=args.candidate,
                                           handoff=read(args.handoff) if args.handoff else None)
        elif name == "corpus":
            value = prepare_corpus(args, config)
        elif name == "calendar":
            value = temporal_calendar(read(args.corpus), args.partition, [float(x) for x in args.rates.split(",")],
                                      args.seconds, drain=args.drain, max_requests=config["safety"]["max_requests"])
        elif name in ("produce", "qualify", "replay"):
            value = live(args, config)
        elif name == "seal-store":
            value = seal_store(config, read(args.corpus), read(args.references), native_events(args.native), args.store_path)
        elif name == "handoff":
            value = verify_release(config, read(args.store), read(args.release))
        elif name == "verify-store":
            value = verify_store(read(args.store), args.store_path)
        elif name == "audit-qualification":
            logs = {g: native_events(Path(args.native) / g) for g in ("d1", "d2")}
            value = qualify_state(config, read(args.store), read(args.references), read(args.clients), logs)
        elif name == "analyze":
            from .analysis import read_jsonl
            client = Path(args.client)
            trace = validate(read(args.trace))
            receipt = read(client / "CLIENT_RECEIPT.json")
            require(receipt["trace_sha256"] == trace["sha256"], "client calendar provenance mismatch")
            logs = {g: native_events(Path(args.native) / g) for g in ("d1", "d2")}
            value = summarize_temporal(trace, read_jsonl(client / "client.jsonl"), logs, read(args.store),
                                       read(args.references), read(args.slo), receipt["start_monotonic_ns"])
            value.update(trace_sha256=trace["sha256"], run=read(client / "TEMPORAL_RUN.json"))
        elif name == "metrics":
            value = asyncio.run(sample(endpoints(read(args.endpoints), ("d1", "d2")),
                                       args.output, args.seconds, args.interval))
        elif name == "compare":
            value = compare_arms(read(args.control), read(args.treatment))
        else:
            value = {"archive": str(package(Path(args.evidence)))}
        if name not in ("render", "produce", "qualify", "replay", "metrics", "package"):
            require(not Path(args.output).exists(), "use a fresh output path")
            write(args.output, value)
        if name in ("produce", "qualify", "replay") and args.checkpoint:
            print(json.dumps(value, indent=2))
        elif name == "package":
            print(value["archive"])
        else:
            print(getattr(args, "output", "OK"), value.get("status", "OK") if isinstance(value, dict) else "OK")
        return 1 if name == "analyze" and not value["decode_only_valid"] else 0
    except (OSError, ValueError, KeyError, TypeError) as error:
        p.exit(1, f"{name}: {error}\n")


if __name__ == "__main__":
    raise SystemExit(main())
