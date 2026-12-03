from config_loader import parse_raw_yaml, load_server_config, ServerConfig
import pytest


def test_parse_raw_yaml():
    assert parse_raw_yaml("host: localhost\nport: 8000") == {
        "host": "localhost",
        "port": 8000,
    }


def test_load_server_config_valid():
    yaml_text = "host: 127.0.0.1\nport: 8080\ndebug: true"
    cfg = load_server_config(yaml_text)
    assert isinstance(cfg, ServerConfig)
    assert cfg.host == "127.0.0.1"
    assert cfg.port == 8080
    assert cfg.debug is True


def test_load_server_config_invalid_port():
    yaml_text = "host: localhost\nport: 70000"
    with pytest.raises(ValueError):
        load_server_config(yaml_text)


def test_load_server_config_missing_host():
    yaml_text = "port: 8000"
    with pytest.raises(ValueError):
        load_server_config(yaml_text)
