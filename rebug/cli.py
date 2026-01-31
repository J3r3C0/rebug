from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from .adapters import load_events_json
from .replay import ReplayConfig, replay_events
from .fingerprint import fingerprint_state, diff_states


EXIT_OK = 0
EXIT_ERR = 1
EXIT_DRIFT = 2


def _print_json(obj: object) -> None:
    print(json.dumps(obj, indent=2, sort_keys=True, ensure_ascii=False))


def cmd_run(args: argparse.Namespace) -> int:
    events = load_events_json(Path(args.path))
    cfg = ReplayConfig(
        emit_cycle_hashes=args.emit_cycle_hashes,
        max_events=args.max_events,
        engine=args.engine,
        engine_url=args.engine_url,
    )
    result = replay_events(events, cfg)

    out = {
        "events": len(events),
        "cycles": result.cycles,
        "state_hash": fingerprint_state(result.state),
    }
    if args.emit_cycle_hashes:
        out["cycle_hashes"] = result.cycle_hashes

    _print_json(out)
    return EXIT_OK


def cmd_compare(args: argparse.Namespace) -> int:
    events_a = load_events_json(Path(args.path_a))
    events_b = load_events_json(Path(args.path_b))

    cfg = ReplayConfig(
        emit_cycle_hashes=True,
        max_events=args.max_events,
        engine=args.engine,
        engine_url=args.engine_url,
    )
    res_a = replay_events(events_a, cfg)
    res_b = replay_events(events_b, cfg)

    # First divergence by cycle hash
    drift_cycle = None
    for i, (ha, hb) in enumerate(zip(res_a.cycle_hashes, res_b.cycle_hashes), start=1):
        if ha != hb:
            drift_cycle = i
            break

    if drift_cycle is None and len(res_a.cycle_hashes) != len(res_b.cycle_hashes):
        drift_cycle = min(len(res_a.cycle_hashes), len(res_b.cycle_hashes)) + 1

    if drift_cycle is None:
        print("MATCH")
        return EXIT_OK

    # Minimal diff: compare final states (v0.1). Later: diff at drift_cycle snapshot.
    diffs = diff_states(res_a.state, res_b.state, max_items=5)

    out = {
        "result": "DRIFT",
        "drift_cycle": drift_cycle,
        "state_hash_a": fingerprint_state(res_a.state),
        "state_hash_b": fingerprint_state(res_b.state),
        "diff": diffs,
    }
    _print_json(out)
    return EXIT_DRIFT


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        prog="rebug",
        description="Replay production bugs deterministically from event logs.",
    )
    sub = p.add_subparsers(dest="cmd", required=True)

    p_run = sub.add_parser("run", help="Replay a single event log")
    p_run.add_argument("path", help="Path to events.json")
    p_run.add_argument(
        "--engine",
        default="simple",
        help="Engine backend: simple | sheratan-http (default: simple)",
    )
    p_run.add_argument(
        "--engine-url",
        default=None,
        help="Base URL for remote engines (e.g. http://localhost:8001)",
    )
    p_run.add_argument("--emit-cycle-hashes", action="store_true", help="Include per-cycle hashes")
    p_run.add_argument("--max-events", type=int, default=None, help="Only process the first N events")
    p_run.set_defaults(func=cmd_run)

    p_cmp = sub.add_parser("compare", help="Compare two event logs")
    p_cmp.add_argument("path_a", help="Path to first events.json")
    p_cmp.add_argument("path_b", help="Path to second events.json")
    p_cmp.add_argument(
        "--engine",
        default="simple",
        help="Engine backend: simple | sheratan-http (default: simple)",
    )
    p_cmp.add_argument(
        "--engine-url",
        default=None,
        help="Base URL for remote engines (e.g. http://localhost:8001)",
    )
    p_cmp.add_argument("--max-events", type=int, default=None, help="Only process the first N events")
    p_cmp.set_defaults(func=cmd_compare)

    return p


def main(argv: list[str] | None = None) -> None:
    parser = build_parser()
    args = parser.parse_args(argv)
    try:
        code = args.func(args)
    except Exception as e:  # v0.1: keep it simple; later add structured errors
        print(f"ERROR: {e}", file=sys.stderr)
        sys.exit(EXIT_ERR)
    sys.exit(code)
