from pathlib import Path

from pydantic import Field, SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):

    model_config = SettingsConfigDict(
        env_prefix="LLM_",
        env_file=Path(__file__).resolve().parents[1] / ".env",
        extra="ignore"
    )

    base_url: str = "http://localhost:11434/v1"
    model: str = "qwen3.5:2b"
    api_key: SecretStr
    temperature: float = 0.0
    reasoning_effort: str | None = "none"
    timeout_seconds: float = Field(default=300, gt=0)