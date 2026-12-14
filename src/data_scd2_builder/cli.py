"""CLI for data-scd2-builder."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from . import __version__
from .core import build_scd2, changes_between


def build_parser():
    p = argparse.ArgumentParser(
        prog="data-scd2-builder", description="Build SCD2 history from daily snapshot JSONL."
    )
    p.add_argument(
        "snapshots",
        nargs="?",
        default="-",
        type=Path,
        help="JSONL file with {date, rows} per line, or - (stdin)",
    )
    p.add_argument("--key", default="key")
    p.add_argument("--output", "-o", type=Path)
    p.add_argument("--json", action="store_true")
    p.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    return p


def main(argv=None):
    args = build_parser().parse_args(argv)
    try:
        text = (
            sys.stdin.read()
            if str(args.snapshots) == "-"
            else args.snapshots.read_text(encoding="utf-8")
        )
        snapshots = [json.loads(line) for line in text.splitlines() if line.strip()]
        result = build_scd2(snapshots, key_field=args.key)
        if args.json and not args.output:
            print(json.dumps(result, indent=2))
            print(f"# versions={changes_between(result['history'])}", file=sys.stderr)
            return 0
        out = "".join(json.dumps(r, sort_keys=True) + "\n" for r in result["history"])
        if args.output:
            args.output.write_text(out, encoding="utf-8")
            print(f"wrote {len(result['history'])} history rows")
        else:
            sys.stdout.write(out)
        return 0
    except Exception as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
