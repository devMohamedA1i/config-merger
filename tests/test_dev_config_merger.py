import json

from dev_config_merger import merge_layers, parse_env, parse_set
from dev_config_merger.cli import main


def test_layer_precedence(tmp_path):
    config = tmp_path / "app.toml"
    config.write_text("[server]\nport = 9000\n[features]\nbeta = true\n")
    result = merge_layers(
        defaults={"server": {"host": "localhost", "port": 8000}, "debug": False},
        files=[config],
        env={"APP_SERVER__PORT": "1234", "OTHER": "x"},
        sets=["debug=true", "server.host=0.0.0.0"],
    )
    assert result["server"] == {"host": "0.0.0.0", "port": 1234}
    assert result["features"] == {"beta": True}
    assert result["debug"] is True


def test_parse_helpers():
    assert parse_env({"APP_A__B": "3"}, prefix="APP_") == {"a": {"b": 3}}
    assert parse_set("a.b.c=1.5") == {"a": {"b": {"c": 1.5}}}


def test_cli(tmp_path, capsys):
    defaults = tmp_path / "defaults.json"
    defaults.write_text(json.dumps({"level": 1}))
    assert main(["--defaults", str(defaults), "--set", "level=2", "--no-env"]) == 0
    assert '"level": 2' in capsys.readouterr().out
