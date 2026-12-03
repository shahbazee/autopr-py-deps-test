import yaml
from pydantic import BaseModel, Field, ValidationError

def parse_raw_yaml(text: str) -> dict:
    data = yaml.safe_load(text)
    return data if isinstance(data, dict) else {}

class ServerConfig(BaseModel):
    host: str
    port: int = Field(..., ge=1, le=65535)
    debug: bool = False

def load_server_config(yaml_text: str) -> ServerConfig:
    try:
        data = yaml.safe_load(yaml_text)
    except yaml.YAMLError as exc:
        raise ValueError("Invalid YAML") from exc
    if not isinstance(data, dict):
        raise ValueError("YAML does not contain a mapping")
    try:
        return ServerConfig(**data)
    except ValidationError as exc:
        raise ValueError("Invalid server configuration") from exc
