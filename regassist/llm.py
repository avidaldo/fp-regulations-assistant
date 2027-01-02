import time
from dataclasses import dataclass

import openai
import json

from regassist.settings import Settings


@dataclass
class ChatReply:
    content: str
    finish_reason: str
    input_tokens: int
    output_tokens: int
    seconds: float
    model: str


class OpenAICompatibleModel:

    def __init__(self, settings: Settings):
        self.name = settings.model
        self.temperature = settings.temperature
        self.reasoning_effort = settings.reasoning_effort

        self.client = openai.OpenAI(
            base_url=settings.base_url,
            api_key=settings.api_key.get_secret_value(),
            timeout=settings.timeout_seconds
        )

    def complete(
        self,
        messages: list[dict],
        max_tokens: int = 300,
        schema: dict | None = None
    ) -> ChatReply:

        options = {
            "temperature": self.temperature,
            "max_tokens": max_tokens
        }

        if self.reasoning_effort:
            options["reasoning_effort"] = self.reasoning_effort

        # Solicitud de una respuesta estructurada
        if schema is not None:
            options["response_format"] = {
                "type": "json_schema",
                "json_schema": {
                    "name": "structured_reply",
                    "strict": True,
                    "schema": schema
                }
            }

        start = time.perf_counter()

        response = self.client.chat.completions.create(
            model=self.name,
            messages=messages,
            **options
        )

        choice = response.choices[0]

        return ChatReply(
            content=choice.message.content or "",
            finish_reason=choice.finish_reason,
            input_tokens=response.usage.prompt_tokens if response.usage else 0,
            output_tokens=response.usage.completion_tokens if response.usage else 0,
            seconds=time.perf_counter() - start,
            model=response.model
        )


class MockModel:

    name = "mock"

    def __init__(
        self,
        content: str | None = None,
        finish_reason: str = "stop",
        error: Exception | None = None
    ):
        self.content = content
        self.finish_reason = finish_reason
        self.error = error

    def complete(
        self,
        messages: list[dict],
        max_tokens: int = 300,
        schema: dict | None = None
    ) -> ChatReply:

        if self.error is not None:
            raise self.error

        if self.content is not None:
            content = self.content

        elif schema is not None:
            content = json.dumps({
                "category": "sittings",
                "language": "es",
                "question": "¿Cuántas convocatorias tengo por módulo?",
                "mentioned_norms": [],
                "prompt_injection": False
            }, ensure_ascii=False)

        else:
            content = "OK"

        return ChatReply(
            content=content,
            finish_reason=self.finish_reason,
            input_tokens=0,
            output_tokens=0,
            seconds=0.0,
            model=self.name
        )
    
def make_model(settings: Settings):

    if settings.model == "mock":
        return MockModel()

    return OpenAICompatibleModel(settings)