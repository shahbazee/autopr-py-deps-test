import yaml
from pydantic import BaseModel, ValidationError, conint


class ServerConfig(BaseModel):
    host: str
    port: conint(gt=0, le=65535)
    debug: bool = False


def parse_raw_yaml(text: str) -> dict:
    data = yaml.safe_load(text)
    return data if isinstance(data, dict) else {}


def load_server_config(yaml_text: str) -> ServerConfig:
    try:
        raw = yaml.safe_load(yaml_text)
    except yaml.YAMLError as exc:
        raise ValueError("Invalid YAML") from exc
    if not isinstance(raw, dict):
        raise ValueError("YAML does not contain a mapping")
    try:
        return ServerConfig(**raw)
    except ValidationError as exc:
        raise ValueError("Invalid server configuration") from exc
