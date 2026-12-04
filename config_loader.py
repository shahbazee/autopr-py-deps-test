import yaml
from pydantic import BaseModel, ConfigDict, model_validator, ValidationError

def parse_raw_yaml(text: str) -> dict:
    data = yaml.safe_load(text)
    return data if isinstance(data, dict) else {}

class AppConfig(BaseModel):
    model_config = ConfigDict(extra='forbid')
    host: str
    port: int
    debug: bool = False

    @model_validator(mode='after')
    def _validate(self):
        if not self.host:
            raise ValueError('host must be non-empty')
        if not (1 <= self.port <= 65535):
            raise ValueError('port must be between 1 and 65535')
        return self

def load_app_config(text: str) -> AppConfig:
    data = parse_raw_yaml(text)
    return AppConfig(**data)
