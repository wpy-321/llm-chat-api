from __future__ import annotations
from functools import lru_cache
from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    # app
    app_env: str = "development"
    app_debug: bool = True
    log_level: str = "INFO"

    # llm
    # ---- OpenAI ----
    openai_api_key: str = "sk-Qy6uB6ZwM62XJ9fmD3E1C0C4D1D24dCfB14e4aA0B9706d9b"
    openai_base_url: str = "https://aihubmix.com/v1"

    default_system_prompt: str = "You are a helpful AI assistant."

    model_config = {
        "env_file": ".env",
        "env_file_encoding": "utf-8",
        "extra": "ignore",
    }


@lru_cache
def getSettings()->Settings:
    return Settings()