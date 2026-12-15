"""Layered config merging."""

from .core import deep_merge, load_file, merge_layers, parse_env, parse_set

__version__ = "0.1.0"
__all__ = ["deep_merge", "load_file", "merge_layers", "parse_env", "parse_set"]
