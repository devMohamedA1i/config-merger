"""Layered configuration merging: defaults < files < env < CLI sets."""

from __future__ import annotations

import copy
import json
import os
import tomllib
from pathlib import Path


def deep_merge(base, override):
    result = copy.deepcopy(base)
    for key, value in (override or {}).items():
        if isinstance(value, dict) and isinstance(result.get(key), dict):
            result[key] = deep_merge(result[key], value)
        else:
            result[key] = copy.deepcopy(value)
    return result


def load_file(path):
    target = Path(path)
    suffix = target.suffix.lower()
    text = target.read_text(encoding="utf-8")
    if suffix == ".toml":
        return tomllib.loads(text)
    if suffix in {".yaml", ".yml"}:
        import yaml

        data = yaml.safe_load(text)
        return data or {}
    if suffix == ".json":
        return json.loads(text)
    raise ValueError(f"unsupported config format: {path}")


def coerce(raw):
    lowered = str(raw).lower()
    if lowered == "true":
        return True
    if lowered == "false":
        return False
    try:
        return int(raw)
    except (TypeError, ValueError):
        pass
    try:
        return float(raw)
    except (TypeError, ValueError):
        return raw


def parse_env(env=None, prefix="APP_"):
    source = os.environ if env is None else env
    out = {}
    for key, value in source.items():
        if not key.startswith(prefix):
            continue
        path = key[len(prefix) :].lower().split("__")
        cursor = out
        for part in path[:-1]:
            cursor = cursor.setdefault(part, {})
        cursor[path[-1]] = coerce(value)
    return out


def parse_set(spec):
    key, sep, raw = str(spec).partition("=")
    if not sep:
        raise ValueError(f"invalid --set (expected key=value): {spec}")
    path = key.split(".")
    root = {}
    cursor = root
    for part in path[:-1]:
        cursor = cursor.setdefault(part, {})
    cursor[path[-1]] = coerce(raw)
    return root


def merge_layers(defaults=None, files=(), env=None, sets=(), env_prefix="APP_"):
    result = copy.deepcopy(defaults or {})
    for path in files or ():
        result = deep_merge(result, load_file(path))
    result = deep_merge(result, parse_env(env, prefix=env_prefix))
    for spec in sets or ():
        result = deep_merge(result, parse_set(spec))
    return result
