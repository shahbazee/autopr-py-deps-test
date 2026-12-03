import os
import re
from typing import Any, Mapping

import yaml
from pydantic import BaseModel, ConfigDict, model_validator


def parse_raw_yaml(text: str) -> dict:
    data = yaml.safe_load(text)
    return data if isinstance(data, dict) else {}


def _deep_merge(base: dict, override: dict) -> dict:
    """Recursively merge *override* into *base*.
    Lists are replaced, dicts are merged, and None values raise ValueError.
    """
    for key, o_val in override.items():
        if o_val is None:
            raise ValueError(f"Override for '{key}' is None")
        if key not in base:
            base[key] = o_val
            continue
        b_val = base[key]
        if isinstance(b_val, dict) and isinstance(o_val, dict):
            base[key] = _deep_merge(b_val, o_val)
        else:
            base[key] = o_val
    return base


_ENV_PATTERN = re.compile(r"\$\{([^}]+)\}")
_ESCAPED_PATTERN = re.compile(r"\$\$\{([^}]+)\}")


def _interpolate_string(s: str, env: Mapping[str, str]) -> str:
    # Preserve escaped placeholders
    escaped_map: dict[str, str] = {}
    def esc_repl(m: re.Match) -> str:
        var = m.group(1)
        token = f"__ESCAPED_{len(escaped_map)}__"
        escaped_map[token] = f"${{{var}}}"
        return token
    s = _ESCAPED_PATTERN.sub(esc_repl, s)

    def repl(m: re.Match) -> str:
        expr = m.group(1)
        if ":-" in expr:
            var, default = expr.split(":-", 1)
            return env.get(var, default)
        if expr in env:
            return env[expr]
        raise ValueError(expr)
    s = _ENV_PATTERN.sub(repl, s)

    for token, value in escaped_map.items():
        s = s.replace(token, value)
    return s


def interpolate_env(data: Any, env: Mapping[str, str] | None = None) -> Any:
    """Recursively interpolate environment variables in *data*.
    Supports ${VAR}, ${VAR:-default}, and escaped $${VAR}.
    """
    if env is None:
        env = os.environ
    if isinstance(data, dict):
        return {k: interpolate_env(v, env) for k, v in data.items()}
    if isinstance(data, list):
        return [interpolate_env(item, env) for item in data]
    if isinstance(data, str):
        return _interpolate_string(data, env)
    return data


class AppRuntimeConfig(BaseModel):
    ssl_enabled: bool = False
    ssl_cert: str | None = None
    ssl_key: str | None = None
    database: dict | None = None

    model_config = ConfigDict(extra="forbid")

    @model_validator(mode="after")
    def _check_ssl(self) -> "AppRuntimeConfig":
        if self.ssl_enabled and (not self.ssl_cert or not self.ssl_key):
            raise ValueError("ssl_cert and ssl_key must be set when ssl_enabled is True")
        return self


def load_layered_config(base_yaml: str, override_yaml: str | None = None, env: Mapping[str, str] | None = None) -> AppRuntimeConfig:
    """Load a base YAML config, optionally overlay an override, interpolate env vars, and validate.
    Returns an :class:`AppRuntimeConfig` instance.
    """
    base_cfg = parse_raw_yaml(base_yaml)
    if override_yaml is not None:
        override_cfg = parse_raw_yaml(override_yaml)
        merged = _deep_merge(base_cfg, override_cfg)
    else:
        merged = base_cfg
    interpolated = interpolate_env(merged, env)
    return AppRuntimeConfig(**interpolated)

