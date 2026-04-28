from __future__ import annotations

import os
from dataclasses import dataclass


@dataclass(frozen=True)
class Settings:
    api_base_url: str
    api_key: str
    default_text_model: str = "deepseek-chat"
    default_reasoning_model: str = "deepseek-reasoner"
    default_vision_model: str = "qwen3vl"
    request_timeout: float = 180.0


def load_settings() -> Settings:
    api_base_url = os.getenv("SJTU_API_BASE_URL", "https://models.sjtu.edu.cn/api/v1").rstrip("/")
    api_key = os.getenv("SJTU_API_KEY", "").strip()
    if not api_key:
        raise RuntimeError("SJTU_API_KEY is required to start the SJTU MCP server.")

    timeout_value = os.getenv("SJTU_REQUEST_TIMEOUT", "180")
    return Settings(
        api_base_url=api_base_url,
        api_key=api_key,
        default_text_model=os.getenv("SJTU_DEFAULT_TEXT_MODEL", "deepseek-chat"),
        default_reasoning_model=os.getenv("SJTU_DEFAULT_REASONING_MODEL", "deepseek-reasoner"),
        default_vision_model=os.getenv("SJTU_DEFAULT_VISION_MODEL", "qwen3vl"),
        request_timeout=float(timeout_value),
    )
