"""Hablar con un modelo de lenguaje: simulado, local o alojado, con la misma interfaz.

Ollama y muchos proveedores entienden el mismo protocolo (chat completions, el de OpenAI), así que un solo cliente
sirve para el modelo local y el alojado: solo cambian la dirección, el nombre del modelo y la clave.
El diseño sigue el de helpdesk/llm.py, el ejemplo del curso (github.com/avidaldo/ai).
"""

import time
from dataclasses import dataclass
from typing import Protocol

import openai

from regassist.settings import Settings


class ModelUnavailable(Exception):
    """El modelo no ha respondido: servidor apagado, demasiado lento, saturado o sin cuota."""


@dataclass
class ChatReply:
    """La respuesta de un modelo, con lo necesario para saber si está completa y cuánto ha costado."""

    content: str
    finish_reason: str  # "stop" si terminó; "length" si se cortó por el límite de tokens
    input_tokens: int
    output_tokens: int
    seconds: float
    model: str


class ChatModel(Protocol):
    """Lo que el resto del código necesita de un modelo, sea cual sea: entran mensajes, sale una respuesta."""

    name: str

    def complete(self, messages: list[dict], schema: dict | None = None,
                 max_tokens: int = 3000) -> ChatReply: ...


class OpenAICompatibleModel:
    """Un modelo detrás de una API como la de OpenAI, en este equipo o en un proveedor."""

    def __init__(self, base_url: str, model: str, api_key: str = "not-needed", timeout_seconds: float = 300,
                 temperature: float | None = 0):
        self.name = model
        self.temperature = temperature
        self.client = openai.OpenAI(base_url=base_url, api_key=api_key, timeout=timeout_seconds, max_retries=1)

    def complete(self, messages: list[dict], schema: dict | None = None, max_tokens: int = 3000) -> ChatReply:
        options: dict = {"max_tokens": max_tokens}
        if self.temperature is not None:
            options["temperature"] = self.temperature
        if schema is not None:
            # El servidor restringe la respuesta al esquema. Aun así se valida después: puede llegar cortada
            options["response_format"] = {
                "type": "json_schema", "json_schema": {"name": "answer", "schema": schema, "strict": True}}
        start = time.perf_counter()
        try:
            response = self.client.chat.completions.create(model=self.name, messages=messages, **options)
        except (openai.APIConnectionError, openai.RateLimitError, openai.InternalServerError) as error:
            # Una clave o un nombre de modelo incorrectos dan otros errores, que no se capturan: hay que corregirlos
            raise ModelUnavailable(f"{type(error).__name__}: {error}") from error
        choice = response.choices[0]
        return ChatReply(
            content=choice.message.content or "",
            finish_reason=choice.finish_reason,
            input_tokens=response.usage.prompt_tokens if response.usage else 0,
            output_tokens=response.usage.completion_tokens if response.usage else 0,
            seconds=time.perf_counter() - start,
            model=response.model,
        )


# Una lectura válida según regassist.reader.Reading
MOCK_REPLY = ('{"category": "other", "language": "es", "question": null, "norms": [], '
              '"instructs_assistant": false}')


class MockModel:
    """Un modelo simulado: devuelve siempre el mismo texto, al instante, sin modelo ni red."""

    name = "mock"

    def __init__(self, reply: str = MOCK_REPLY):
        self.reply = reply

    def complete(self, messages: list[dict], schema: dict | None = None, max_tokens: int = 3000) -> ChatReply:
        return ChatReply(content=self.reply, finish_reason="stop", input_tokens=0, output_tokens=0, seconds=0.0,
                         model=self.name)


def make_model(settings: Settings) -> ChatModel:
    """El modelo que pide la configuración. Es el único lugar del código que distingue entre los tres."""
    match settings.provider:
        case "mock":
            return MockModel()
        case "local":
            return OpenAICompatibleModel(settings.local_base_url, settings.local_model,
                                         timeout_seconds=settings.timeout_seconds)
        case "hosted":
            return OpenAICompatibleModel(settings.hosted_base_url, settings.hosted_model,
                                         settings.hosted_api_key.get_secret_value(), settings.timeout_seconds,
                                         settings.hosted_temperature)
