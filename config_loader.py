import yaml


def parse_raw_yaml(text: str | None) -> dict:
    if not text or not str(text).strip():
        return {}
    try:
        data = yaml.safe_load(text)
    except yaml.YAMLError as e:
        raise ValueError(str(e))
    return data if isinstance(data, dict) else {}
