import yaml
from pydantic import BaseModel, Field, model_validator
from pydantic import ConfigDict

def parse_raw_yaml(text: str) -> dict:
    data = yaml.safe_load(text)
    return data if isinstance(data, dict) else {}

class AppConfig(BaseModel):
    model_config = ConfigDict(extra="forbid")
    host: str = Field(..., min_length=1)
    port: int = Field(..., ge=1, le=65535)
    debug: bool = False

    @model_validator(mode='after')
    def check_host_not_empty(self):
        if not self.host:
            raise ValueError("host must be non-empty")
        return self

def load_app_config(text: str) -> AppConfig:
    raw = parse_raw_yaml(text)
    return AppConfig(**raw)
