import pytest
from pydantic import ValidationError
from config_loader import parse_raw_yaml, load_app_config

def test_parse_raw_yaml():
    assert parse_raw_yaml("host: localhost\nport: 8000") == {
        "host": "localhost",
        "port": 8000,
    }

def test_load_app_config_valid():
    cfg = load_app_config("host: localhost\nport: 8000\ndebug: true")
    assert cfg.host == "localhost"
    assert cfg.port == 8000
    assert cfg.debug is True

def test_load_app_config_invalid_port():
    with pytest.raises(ValidationError):
        load_app_config("host: localhost\nport: 70000")

def test_load_app_config_unexpected_key():
    with pytest.raises(ValidationError):
        load_app_config("host: localhost\nport: 8000\nextra: 1")
