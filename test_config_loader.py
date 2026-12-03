from config_loader import parse_raw_yaml


def test_parse_raw_yaml():
    assert parse_raw_yaml("host: localhost\nport: 8000") == {
        "host": "localhost",
        "port": 8000,
    }
