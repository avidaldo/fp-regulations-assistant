"""Tests de la configuración y del cliente del modelo, sin modelo, sin red y sin leer el .env de quien los ejecuta."""

import json
import os

import httpx
import openai
import pytest
from pydantic import ValidationError

from regassist.llm import (MockModel, ModelMisconfigured, ModelUnavailable, OpenAICompatibleModel, RequestRejected,
                           make_model)
from regassist.settings import Settings

MESSAGES = [{"role": "user", "content": "hola"}]
HOSTED = {"hosted_base_url": "https://example.test/v1", "hosted_model": "un-modelo", "hosted_api_key": "clave-secreta"}


@pytest.fixture(autouse=True)
def clean_environment(monkeypatch):
    for name in list(os.environ):
        if name.upper().startswith("LLM_"):
            monkeypatch.delenv(name)


def settings(**values) -> Settings:
    return Settings(_env_file=None, **values)


def model_answering(handler) -> OpenAICompatibleModel:
    """El cliente real, con la red sustituida por una función que recibe la petición y devuelve la respuesta."""
    model = OpenAICompatibleModel("https://example.test/v1", "un-modelo")
    model.client = openai.OpenAI(base_url="https://example.test/v1", api_key="x", max_retries=0,
                                 http_client=httpx.Client(transport=httpx.MockTransport(handler)))
    return model


def test_without_settings_the_model_is_the_mock():
    model = make_model(settings())
    assert isinstance(model, MockModel)
    assert model.complete(MESSAGES) == model.complete(MESSAGES)


def test_the_settings_choose_the_model():
    local = make_model(settings(provider="local", local_model="modelo-local"))
    hosted = make_model(settings(provider="hosted", **HOSTED))
    assert (local.name, str(local.client.base_url)) == ("modelo-local", "http://localhost:11434/v1/")
    assert (hosted.name, str(hosted.client.base_url)) == ("un-modelo", "https://example.test/v1/")
    assert hosted.client.api_key == "clave-secreta"


def test_the_settings_are_read_from_a_file(tmp_path):
    env_file = tmp_path / ".env"
    env_file.write_text("LLM_PROVIDER=local\nLLM_LOCAL_MODEL=otro\nLLM_HOSTED_MODEL=\n", encoding="utf-8")
    from_file = Settings(_env_file=env_file)
    assert (from_file.provider, from_file.local_model, from_file.hosted_model) == ("local", "otro", None)


def test_an_unknown_provider_is_rejected():
    with pytest.raises(ValidationError):
        settings(provider="locla")


def test_a_hosted_model_without_key_is_rejected():
    with pytest.raises(ValidationError, match="LLM_HOSTED_API_KEY"):
        settings(provider="hosted", **{**HOSTED, "hosted_api_key": None})


def test_the_key_is_not_printed():
    assert "clave-secreta" not in repr(settings(provider="hosted", **HOSTED))


def test_a_reply_is_read():
    def handler(request: httpx.Request) -> httpx.Response:
        sent = json.loads(request.content)
        assert (sent["model"], sent["messages"]) == ("un-modelo", MESSAGES)
        return httpx.Response(200, json={
            "id": "1", "object": "chat.completion", "created": 0, "model": "un-modelo",
            "choices": [{"index": 0, "finish_reason": "stop", "message": {"role": "assistant", "content": "buenas"}}],
            "usage": {"prompt_tokens": 3, "completion_tokens": 2, "total_tokens": 5}})

    reply = model_answering(handler).complete(MESSAGES)
    assert (reply.content, reply.finish_reason, reply.input_tokens, reply.output_tokens) == ("buenas", "stop", 3, 2)


def test_a_server_that_is_down_is_a_model_unavailable():
    def refuse(request: httpx.Request) -> httpx.Response:
        raise httpx.ConnectError("conexión rechazada")

    with pytest.raises(ModelUnavailable):
        model_answering(refuse).complete(MESSAGES)


@pytest.mark.parametrize("status", [429, 500, 503])
def test_an_overloaded_server_is_a_model_unavailable(status):
    with pytest.raises(ModelUnavailable):
        model_answering(lambda request: httpx.Response(status, json={})).complete(MESSAGES)


@pytest.mark.parametrize("status", [401, 403, 404])
def test_a_wrong_key_or_model_is_a_configuration_error(status):
    with pytest.raises(ModelMisconfigured):
        model_answering(lambda request: httpx.Response(status, json={})).complete(MESSAGES)


@pytest.mark.parametrize("body", [
    {"error": {"message": "Invalid Auth key."}},
    [{"error": {"message": "Invalid Auth key."}}],  # el formato de Google
])
def test_a_rejected_request_says_why(body):
    with pytest.raises(RequestRejected, match="400: Invalid Auth key."):
        model_answering(lambda request: httpx.Response(400, json=body)).complete(MESSAGES)


def test_a_rejected_request_without_a_reason_is_still_rejected():
    with pytest.raises(RequestRejected):
        model_answering(lambda request: httpx.Response(400, text="no es JSON")).complete(MESSAGES)


def test_a_reply_without_choices_is_rejected():
    empty = {"id": "1", "object": "chat.completion", "created": 0, "model": "un-modelo", "choices": []}
    with pytest.raises(RequestRejected):
        model_answering(lambda request: httpx.Response(200, json=empty)).complete(MESSAGES)


@pytest.mark.parametrize("temperature", [None, 0])
def test_the_temperature_is_sent_only_when_it_has_a_value(temperature):
    sent = {}

    def handler(request: httpx.Request) -> httpx.Response:
        sent.update(json.loads(request.content))
        return httpx.Response(200, json={
            "id": "1", "object": "chat.completion", "created": 0, "model": "un-modelo",
            "choices": [{"index": 0, "finish_reason": "stop", "message": {"role": "assistant", "content": "buenas"}}]})

    model = model_answering(handler)
    model.temperature = temperature
    model.complete(MESSAGES)
    assert ("temperature" in sent) == (temperature is not None)


def test_the_hosted_model_sends_no_temperature_by_default():
    assert make_model(settings(provider="hosted", **HOSTED)).temperature is None
    assert make_model(settings(provider="local")).temperature == 0
