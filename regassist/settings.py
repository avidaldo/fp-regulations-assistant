"""La configuración del modelo de lenguaje, leída del entorno o del archivo .env de la raíz del repositorio.

Pasar del modelo simulado al local o al alojado es cambiar LLM_PROVIDER en .env, no el código.
"""

from pathlib import Path
from typing import Literal

from pydantic import Field, SecretStr, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

ENV_FILE = Path(__file__).parent.parent / ".env"


class Settings(BaseSettings):
    """Cada campo se lee de la variable con su nombre y el prefijo LLM_: `provider`, de LLM_PROVIDER."""

    model_config = SettingsConfigDict(env_prefix="LLM_", env_file=ENV_FILE, env_file_encoding="utf-8",
                                      env_ignore_empty=True, extra="ignore")

    provider: Literal["mock", "local", "hosted"] = "mock"

    local_base_url: str = "http://localhost:11434/v1"
    local_model: str = "qwen3:30b-a3b"

    hosted_base_url: str | None = None
    hosted_model: str | None = None
    hosted_temperature: float | None = Field(default=None, ge=0)  # sin valor, no se envía: algunos modelos la rechazan
    hosted_api_key: SecretStr | None = None  # SecretStr: al imprimirla se ven asteriscos, no la clave

    timeout_seconds: float = Field(default=300, gt=0)

    @model_validator(mode="after")
    def hosted_is_complete(self) -> "Settings":
        """El modelo alojado necesita sus tres valores: si falta alguno, se avisa al arrancar y no a mitad de camino."""
        if self.provider == "hosted":
            missing = [f"LLM_{name.upper()}" for name in ("hosted_base_url", "hosted_model", "hosted_api_key")
                       if getattr(self, name) is None]
            if missing:
                raise ValueError(f"LLM_PROVIDER=hosted necesita también {', '.join(missing)}")
        return self
