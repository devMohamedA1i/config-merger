# dev-config-merger

Layered config loader merging defaults, TOML/YAML/JSON files, prefixed environment variables, and dotted CLI overrides with deep-merge semantics. A Python package for developer tooling, ASTs, code generators, and linters that runs locally, with a test suite designed to pass completely offline.

## Problem

Configuration arrives in layers that must compose predictably. This merger applies defaults < files (in order) < env (`APP_SECTION__KEY`) < `--set` overrides, deep-merging mappings and replacing scalars/lists.

## Quickstart

1. Install:

```bash
python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
```

2. Merge a config stack:

```bash
dev-config-merger --defaults defaults.json --config app.toml --set server.port=8080
```

3. Emit merged JSON:

```bash
dev-config-merger --config app.yaml --no-env --output merged.json
```

## Architecture

Env values coerce to bool/int/float when they look like them. Lists are replaced wholesale (never concatenated) so overrides stay unsurprising. YAML support comes from PyYAML; TOML uses the stdlib `tomllib`.

## Usage

```python
from dev_config_merger import merge_layers

config = merge_layers(defaults, files=["app.toml"], sets=["debug=true"])
print(config)
```

CLI flags: `--defaults PATH`, repeated `--config PATH`, repeated `--set k=v`, `--env-prefix`, `--no-env`, and `--output/-o`.

## License

Apache-2.0. See [LICENSE](LICENSE).
