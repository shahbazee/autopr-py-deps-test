import yaml


def parse_raw_yaml(text: str | None) -> dict:
    """Parse YAML string into a dict.

    Returns an empty dict for empty, whitespace‑only, or ``None`` input.
    Raises ``ValueError`` if the YAML is malformed.
    """
    if not text or not str(text).strip():
        return {}
    try:
        data = yaml.safe_load(text)
    except yaml.YAMLError as exc:
        raise ValueError("Invalid YAML") from exc
    return data if isinstance(data, dict) else {}
