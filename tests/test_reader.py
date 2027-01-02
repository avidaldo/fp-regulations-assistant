import json

import httpx
import openai
import pytest

from regassist.llm import MockModel
from regassist.reader import safe_read_message


MESSAGE = "¿Cuántas convocatorias tengo por módulo?"


def test_valid_response():

    result = safe_read_message(MESSAGE, MockModel())

    assert result.error is None
    assert result.reading is not None
    assert result.reading.category == "sittings"
    assert result.reading.language == "es"
    assert result.reading.question == MESSAGE
    assert result.reading.mentioned_norms == []
    assert result.reading.prompt_injection is False
    assert result.text == MESSAGE


def test_invalid_response():

    model = MockModel(content="Texto incorrecto")
    result = safe_read_message(MESSAGE, model)

    assert result.reading is None
    assert result.error == "La respuesta no cumple el esquema"
    assert result.text == MESSAGE


def test_empty_response():

    model = MockModel(content="")
    result = safe_read_message(MESSAGE, model)

    assert result.reading is None
    assert result.error == "Respuesta vacía"
    assert result.text == MESSAGE


def test_incomplete_response():

    model = MockModel(finish_reason="length")
    result = safe_read_message(MESSAGE, model)

    assert result.reading is None
    assert result.error == "Respuesta incompleta"
    assert result.text == MESSAGE


def test_invalid_category():

    content = json.dumps({
        "category": "inventada",
        "language": "es",
        "question": MESSAGE,
        "mentioned_norms": [],
        "prompt_injection": False
    })

    result = safe_read_message(MESSAGE, MockModel(content=content))

    assert result.reading is None
    assert result.error == "La respuesta no cumple el esquema"
    assert result.text == MESSAGE


def test_connection_error():

    error = openai.APIConnectionError(
        request=httpx.Request("POST", "http://localhost:11434")
    )

    model = MockModel(error=error)
    result = safe_read_message(MESSAGE, model)

    assert result.reading is None
    assert result.error == "Error de la API: APIConnectionError"
    assert result.text == MESSAGE