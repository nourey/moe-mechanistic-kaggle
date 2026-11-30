import argparse
import asyncio
import json
from pathlib import Path

from .contract import digest, read, require, validate_config, write


def authorization(path, config, scope):
    import datetime
    receipt = read(path)
    require(receipt.get("approved") is True and scope in receipt.get("scopes", []), "explicit reviewed execution authorization required")
    require(receipt.get("run_id") == config["run_id"] and receipt.get("config_sha256") == digest(config), "authorization config/run mismatch")
    expiry = datetime.datetime.fromisoformat(receipt["expires_utc"].replace("Z", "+00:00"))
    require(expiry.tzinfo is not None and expiry > datetime.datetime.now(datetime.timezone.utc), "authorization expired")
    return receipt


def main(argv=None):
    parser = argparse.ArgumentParser(description="H200 physical research; defaults never deploy or launch GPU work")
    sub = parser.add_subparsers(dest="command", required=True)
    for name in ("validate", "render", "commands", "collect"):
        p = sub.add_parser(name); p.add_argument("--config", required=True)
        if name in ("validate", "render"): p.add_argument("--candidate", action="store_true")
        if name != "validate": p.add_argument("--output", required=True)
    p = sub.add_parser("model-prepare"); p.add_argument("--target", required=True)
    p = sub.add_parser("prepare-corpus"); p.add_argument("--source", required=True); p.add_argument("--model-path", required=True); p.add_argument("--output", required=True)
    p = sub.add_parser("runtime-probe"); p.add_argument("--output", required=True)
    p = sub.add_parser("benchmark-render"); p.add_argument("--benchmark-dir", required=True); p.add_argument("--output", required=True)
    p = sub.add_parser("sample-metrics"); p.add_argument("--endpoints", required=True); p.add_argument("--seconds", type=float, required=True); p.add_argument("--interval", type=float, required=True); p.add_argument("--output", required=True)
    p = sub.add_parser("freeze"); p.add_argument("--corpus", required=True); p.add_argument("--mode", choices=("E0-A","E0-B","pilot"), required=True); p.add_argument("--rates", type=float, nargs="+", required=True); p.add_argument("--seconds", type=float, required=True); p.add_argument("--max-requests", type=int, required=True); p.add_argument("--output", required=True)
    p = sub.add_parser("replay"); p.add_argument("--config", required=True); p.add_argument("--trace", required=True); p.add_argument("--authorization", required=True); p.add_argument("--qualification", required=True); p.add_argument("--output", required=True)
    p = sub.add_parser("qualify-pairs"); p.add_argument("--config", required=True); p.add_argument("--authorization", required=True); p.add_argument("--endpoints", required=True); p.add_argument("--corpus", required=True); p.add_argument("--output", required=True)
    p = sub.add_parser("analyze"); p.add_argument("--run", required=True); p.add_argument("--slo", required=True); p.add_argument("--native", nargs="*", default=[])
    p = sub.add_parser("qualification-report"); p.add_argument("--config", required=True); p.add_argument("--pairs", required=True); p.add_argument("--native", nargs="+", required=True); p.add_argument("--runtime", nargs="+", required=True); p.add_argument("--output", required=True)
    p = sub.add_parser("check-native-capture"); p.add_argument("--frames", nargs="+", required=True); p.add_argument("--native", nargs="+", required=True); p.add_argument("--output", required=True)
    p = sub.add_parser("qualify-observation"); p.add_argument("--config", required=True); p.add_argument("--trace", required=True); p.add_argument("--authorization", required=True); p.add_argument("--output", required=True)
    p = sub.add_parser("pack"); p.add_argument("--root", required=True)
    p = sub.add_parser("cleanup-plan"); p.add_argument("--config", required=True); p.add_argument("--objects", required=True); p.add_argument("--output", required=True)
    args = parser.parse_args(argv)
    config = read(args.config) if hasattr(args, "config") else None
    if args.command == "validate":
        result = validate_config(config, deployable=not args.candidate)
    elif args.command == "render":
        from .deployment import write_overlay
        result = write_overlay(config, args.output, candidate=args.candidate)
    elif args.command == "commands":
        from .operations import cluster_commands
        result = cluster_commands(config, args.output)
    elif args.command == "runtime-probe":
        from .runtime import probe
        result = probe(args.output)
    elif args.command == "benchmark-render":
        from .benchmark import render
        result = render(args.benchmark_dir, args.output)
    elif args.command == "sample-metrics":
        from .metrics import sample
        result = asyncio.run(sample(read(args.endpoints), args.output, args.seconds, args.interval))
    elif args.command == "model-prepare":
        from .model import prepare
        result = prepare(args.target)
    elif args.command == "prepare-corpus":
        from .model import prepare_corpus
        result = prepare_corpus(args.source, args.output, args.model_path)
    elif args.command == "freeze":
        from .workload import freeze
        result = freeze(read(args.corpus), args.mode, args.rates, args.seconds, max_requests=args.max_requests)
        write(args.output, result)
    elif args.command == "replay":
        from .replay import replay
        validate_config(config, deployable=True)
        authorization(args.authorization, config, "E0")
        qualified = read(args.qualification)
        require(qualified.get("config_sha256") == digest(config) and qualified.get("status") == "FULL_PASS", "full physical/mechanistic qualification is not accepted; no bypass")
        result = {"client_events": len(asyncio.run(replay(config, read(args.trace), args.output)))}
    elif args.command == "qualify-pairs":
        from .replay import rank_pair_probe
        validate_config(config, deployable=True)
        authorization(args.authorization, config, "qualification")
        endpoints, corpus = read(args.endpoints), read(args.corpus)
        prompt = corpus["rows"][0]["prompt_ids"]
        async def pairs():
            receipts = []
            for group in (("d1",) if config["stage"] == 1 else ("d1","d2")):
                for p_rank in (0,1):
                    for d_rank in (0,1):
                        rid = f"{config['run_id']}-q-p{p_rank}-{group}-{d_rank}"
                        value = {"request_id": rid, "prefill_rank": p_rank, "decode_group": group,
                                 "decode_rank": d_rank, "status": "STARTED"}
                        receipts.append(value)
                        write(args.output, receipts)
                        try:
                            value.update(await rank_pair_probe(endpoints["p"][p_rank], endpoints[group][d_rank], prompt, rid))
                            value["status"] = "HTTP_COMPLETED_NOT_PHYSICALLY_QUALIFIED"
                        except Exception as error:
                            value.update(status="FAILED", error_type=type(error).__name__, reason=str(error))
                            raise
                        finally:
                            write(args.output, receipts)  # failed attempt and successful prefix both retained
            return receipts
        result = asyncio.run(pairs())
    elif args.command == "analyze":
        from .analysis import read_jsonl, summarize
        root = Path(args.run)
        native = [row for path in args.native for row in read_jsonl(path)]
        result = summarize(read(root/"trace.json"), read_jsonl(root/"client.jsonl"), read(args.slo), native)
        write(root/"ANALYSIS.json", result)
    elif args.command == "qualification-report":
        from .analysis import read_jsonl, qualification
        result = qualification(config, read(args.pairs), [r for p in args.native for r in read_jsonl(p)], [read(p) for p in args.runtime])
        write(args.output, result)
    elif args.command == "check-native-capture":
        from .native_qualification import analyze_bundle
        from .analysis import read_jsonl
        result = analyze_bundle([read(p) for p in args.frames], [r for p in args.native for r in read_jsonl(p)])
        write(args.output, result)
    elif args.command == "qualify-observation":
        from .replay import replay
        from .workload import validate
        validate_config(config, deployable=True)
        authorization(args.authorization, config, "native-observation-qualification")
        trace = validate(read(args.trace))
        require(len(trace["arrivals"]) <= 128 and trace["duration_ns"] <= 120 * 10**9,
                "qualification-only request/time bound exceeded; not an E0 discovery bypass")
        result = {"scope": "BOUNDED_OBSERVER_QUALIFICATION_NOT_E0_DISCOVERY",
                  "client_events": len(asyncio.run(replay(config, trace, args.output)))}
    elif args.command == "collect":
        from .operations import collect
        result = collect(config, args.output)
    elif args.command == "pack":
        from .operations import package
        result = {"archive": package(args.root)}
    elif args.command == "cleanup-plan":
        from .operations import cleanup_plan
        result = cleanup_plan(config, read(args.objects)["items"])
        write(args.output, result)
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
