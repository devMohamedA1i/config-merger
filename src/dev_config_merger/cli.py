"""CLI for dev-config-merger."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from . import __version__
from .core import merge_layers


def build_parser():
    p = argparse.ArgumentParser(
        prog="dev-config-merger", description="Merge layered config files, env vars, and overrides."
    )
    p.add_argument("--defaults", type=Path, default=None)
    p.add_argument(
        "--config",
        action="append",
        type=Path,
        default=[],
        help="TOML/YAML/JSON file (repeatable, later wins)",
    )
    p.add_argument(
        "--set", action="append", default=[], help="dotted.key=value override (repeatable)"
    )
    p.add_argument("--env-prefix", default="APP_")
    p.add_argument("--no-env", action="store_true", help="ignore environment variables")
    p.add_argument("--output", "-o", type=Path)
    p.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    return p


def main(argv=None):
    args = build_parser().parse_args(argv)
    try:
        defaults = json.loads(args.defaults.read_text(encoding="utf-8")) if args.defaults else {}
        env = {} if args.no_env else None
        result = merge_layers(
            defaults=defaults, files=args.config, env=env, sets=args.set, env_prefix=args.env_prefix
        )
        text = json.dumps(result, indent=2, sort_keys=True)
        if args.output:
            args.output.write_text(text, encoding="utf-8")
            print(f"wrote merged config to {args.output}")
        else:
            print(text)
        return 0
    except Exception as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
