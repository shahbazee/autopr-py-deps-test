import pytest
from config_loader import parse_raw_yaml


def test_parse_raw_yaml_valid():
    assert parse_raw_yaml("host: localhost\nport: 8000") == {
        "host": "localhost",
        "port": 8000,
    }


def test_parse_raw_yaml_empty():
    assert parse_raw_yaml("") == {}
    assert parse_raw_yaml("   \n  ") == {}


def test_parse_raw_yaml_none():
    assert parse_raw_yaml(None) == {}


def test_parse_raw_yaml_non_dict():
    # YAML that loads to a list should result in empty dict
    assert parse_raw_yaml("- item1\n- item2") == {}


def test_parse_raw_yaml_invalid():
    with pytest.raises(ValueError):
        parse_raw_yaml("host: localhost: bad")
