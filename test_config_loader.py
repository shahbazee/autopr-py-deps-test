import pytest
from pydantic import ValidationError
from config_loader import load_app_config

def test_load_app_config_valid():
    cfg = load_app_config("host: localhost\nport: 8080\ndebug: true")
    assert cfg.host == "localhost"
    assert cfg.port == 8080
    assert cfg.debug is True

def test_load_app_config_port_out_of_range():
    with pytest.raises(ValidationError):
        load_app_config("host: localhost\nport: 70000")

def test_load_app_config_unexpected_key():
    with pytest.raises(ValidationError):
        load_app_config("host: localhost\nport: 8000\nextra: value")
