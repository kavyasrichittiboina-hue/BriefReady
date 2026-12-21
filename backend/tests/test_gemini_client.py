"""Offline unit tests for BriefReady's asynchronous GeminiClient."""

from __future__ import annotations

import asyncio
import json
from typing import Any

import httpx
import pytest
from pydantic import BaseModel

from app.config import Settings, get_settings
from app.services.gemini_client import (
    REDACTED_VALUE,
    GeminiAuthenticationError,
    GeminiClient,
    GeminiConfigurationError,
    GeminiInvalidRequestError,
    GeminiMalformedResponseError,
    GeminiNetworkError,
    GeminiRateLimitError,
    GeminiServerError,
    GeminiTimeoutError,
)

TEST_API_KEY = "test-secret-gemini-key-12345"


def _make_client(
    handler: Any,
    *,
    api_key: str | None = TEST_API_KEY,
    model: str = "gemini-helium",
    timeout: float = 5.0,
    max_retries: int = 3,
) -> tuple[GeminiClient, httpx.AsyncClient]:
    """Create a GeminiClient backed by an in-memory httpx.MockTransport."""
    transport = httpx.MockTransport(handler)
    http_client = httpx.AsyncClient(transport=transport)
    client = GeminiClient(
        api_key=api_key,
        model=model,
        timeout=timeout,
        max_retries=max_retries,
        retry_multiplier=0.0,
        retry_min_wait=0.0,
        retry_max_wait=0.0,
        http_client=http_client,
    )
    return client, http_client


def _gemini_text_response(text: str, *, finish_reason: str = "STOP") -> httpx.Response:
    return httpx.Response(
        200,
        json={
            "candidates": [
                {
                    "content": {"parts": [{"text": text}]},
                    "finishReason": finish_reason,
                }
            ]
        },
    )


def test_gemini_config_loads_and_masks_api_key(monkeypatch: pytest.MonkeyPatch) -> None:
    """Settings reads GEMINI_* env vars and masks GEMINI_API_KEY in repr/str."""
    monkeypatch.setenv("GEMINI_API_KEY", TEST_API_KEY)
    monkeypatch.setenv("GEMINI_MODEL", "gemini-helium")
    monkeypatch.setenv("GEMINI_TIMEOUT", "15")
    monkeypatch.setenv("GEMINI_MAX_RETRIES", "2")

    settings = get_settings()
    assert settings.gemini_model == "gemini-helium"
    assert settings.gemini_timeout == 15.0
    assert settings.gemini_max_retries == 2
    assert settings.gemini_api_key is not None
    assert TEST_API_KEY not in repr(settings)
    assert TEST_API_KEY not in str(settings)


def test_missing_api_key_raises_configuration_error() -> None:
    """Missing or blank API key raises GeminiConfigurationError without making HTTP calls."""
    calls = 0

    def handler(_request: httpx.Request) -> httpx.Response:
        nonlocal calls
        calls += 1
        return _gemini_text_response("should not happen")

    client, http_client = _make_client(handler, api_key="")

    async def run() -> None:
        async with http_client:
            with pytest.raises(GeminiConfigurationError):
                await client.generate_content(prompt="Hello")

    asyncio.run(run())
    assert calls == 0


def test_valid_mocked_gemini_response_uses_header_auth_and_system_instruction() -> None:
    """Client sends x-goog-api-key header, keeps key out of URL, and separates instructions."""
    captured: dict[str, Any] = {}

    def handler(request: httpx.Request) -> httpx.Response:
        captured["url"] = str(request.url)
        captured["headers"] = dict(request.headers)
        captured["body"] = json.loads(request.content.decode("utf-8"))
        return _gemini_text_response("BriefReady ready.")

    client, http_client = _make_client(handler)

    async def run() -> Any:
        async with http_client:
            return await client.generate_content(
                system_instruction="You are a precise assistant.",
                prompt="Confirm status.",
                temperature=0.1,
            )

    result = asyncio.run(run())

    assert result.text == "BriefReady ready."
    assert result.model == "gemini-helium"
    assert result.finish_reason == "STOP"
    assert TEST_API_KEY not in captured["url"]
    assert captured["headers"]["x-goog-api-key"] == TEST_API_KEY
    assert captured["body"]["systemInstruction"] == {
        "parts": [{"text": "You are a precise assistant."}]
    }
    assert captured["body"]["contents"] == [
        {"role": "user", "parts": [{"text": "Confirm status."}]}
    ]
    assert captured["body"]["generationConfig"] == {"temperature": 0.1}


def test_structured_json_response_parsing_and_model_validation() -> None:
    """generate_json configures JSON output, parses JSON, and validates via Pydantic model."""
    captured_body: dict[str, Any] = {}

    class SampleOutput(BaseModel):
        status: str
        count: int

    schema = {
        "type": "OBJECT",
        "properties": {
            "status": {"type": "STRING"},
            "count": {"type": "INTEGER"},
        },
        "required": ["status", "count"],
    }

    def handler(request: httpx.Request) -> httpx.Response:
        nonlocal captured_body
        captured_body = json.loads(request.content.decode("utf-8"))
        return _gemini_text_response('{"status": "ok", "count": 2}')

    client, http_client = _make_client(handler)

    async def run() -> Any:
        async with http_client:
            return await client.generate_json(
                system_instruction="Return structured JSON only.",
                prompt="Provide status.",
                response_schema=schema,
                response_model=SampleOutput,
            )

    result = asyncio.run(run())

    assert captured_body["generationConfig"]["responseMimeType"] == "application/json"
    assert captured_body["generationConfig"]["responseSchema"] == schema
    assert result.parsed_json == SampleOutput(status="ok", count=2)


def test_invalid_json_and_missing_candidates_raise_malformed_error() -> None:
    """Malformed JSON text or missing candidates raise GeminiMalformedResponseError."""
    calls = 0

    def invalid_json_handler(_request: httpx.Request) -> httpx.Response:
        nonlocal calls
        calls += 1
        return _gemini_text_response("not valid json {")

    client, http_client = _make_client(invalid_json_handler, max_retries=3)

    async def run_invalid() -> None:
        async with http_client:
            with pytest.raises(GeminiMalformedResponseError):
                await client.generate_json(prompt="Return JSON.")

    asyncio.run(run_invalid())
    assert calls == 1  # malformed response is not retried

    def empty_candidates_handler(_request: httpx.Request) -> httpx.Response:
        return httpx.Response(200, json={"promptFeedback": {"blockReason": "SAFETY"}})

    client2, http_client2 = _make_client(empty_candidates_handler, max_retries=3)

    async def run_empty() -> None:
        async with http_client2:
            with pytest.raises(GeminiMalformedResponseError, match="SAFETY"):
                await client2.generate_content(prompt="Trigger block.")

    asyncio.run(run_empty())


@pytest.mark.parametrize("status_code", [401, 403])
def test_authentication_failure_is_not_retried(status_code: int) -> None:
    """HTTP 401/403 raises GeminiAuthenticationError immediately without retrying."""
    calls = 0

    def handler(_request: httpx.Request) -> httpx.Response:
        nonlocal calls
        calls += 1
        return httpx.Response(
            status_code,
            json={"error": {"message": "API key not valid."}},
        )

    client, http_client = _make_client(handler, max_retries=3)

    async def run() -> None:
        async with http_client:
            with pytest.raises(GeminiAuthenticationError) as exc_info:
                await client.generate_content(prompt="Hello")
            assert exc_info.value.status_code == status_code

    asyncio.run(run())
    assert calls == 1


def test_invalid_request_is_not_retried() -> None:
    """HTTP 400 raises GeminiInvalidRequestError immediately without retrying."""
    calls = 0

    def handler(_request: httpx.Request) -> httpx.Response:
        nonlocal calls
        calls += 1
        return httpx.Response(400, json={"error": {"message": "Invalid payload."}})

    client, http_client = _make_client(handler, max_retries=3)

    async def run() -> None:
        async with http_client:
            with pytest.raises(GeminiInvalidRequestError):
                await client.generate_content(prompt="Hello")

    asyncio.run(run())
    assert calls == 1


def test_rate_limit_retries_then_raises() -> None:
    """HTTP 429 retries up to max_retries and then raises GeminiRateLimitError."""
    calls = 0

    def handler(_request: httpx.Request) -> httpx.Response:
        nonlocal calls
        calls += 1
        return httpx.Response(429, json={"error": {"message": "Quota exceeded."}})

    client, http_client = _make_client(handler, max_retries=3)

    async def run() -> None:
        async with http_client:
            with pytest.raises(GeminiRateLimitError):
                await client.generate_content(prompt="Hello")

    asyncio.run(run())
    assert calls == 3


def test_timeout_retries_then_raises() -> None:
    """Timeouts retry up to max_retries and then raise GeminiTimeoutError."""
    calls = 0

    def handler(request: httpx.Request) -> httpx.Response:
        nonlocal calls
        calls += 1
        raise httpx.ReadTimeout("Timed out", request=request)

    client, http_client = _make_client(handler, timeout=2.0, max_retries=2)

    async def run() -> None:
        async with http_client:
            with pytest.raises(GeminiTimeoutError):
                await client.generate_content(prompt="Hello")

    asyncio.run(run())
    assert calls == 2


def test_transient_server_error_retries_and_recovers() -> None:
    """Transient HTTP 503 retries and succeeds when a later attempt returns 200."""
    calls = 0

    def handler(_request: httpx.Request) -> httpx.Response:
        nonlocal calls
        calls += 1
        if calls == 1:
            return httpx.Response(503, json={"error": {"message": "Unavailable."}})
        return _gemini_text_response("Recovered response.")

    client, http_client = _make_client(handler, max_retries=3)

    async def run() -> Any:
        async with http_client:
            return await client.generate_content(prompt="Hello")

    result = asyncio.run(run())
    assert calls == 2
    assert result.text == "Recovered response."


def test_secret_is_redacted_from_error_messages() -> None:
    """Raw API keys echoed by upstream responses or transport errors are redacted."""

    def http_error_handler(_request: httpx.Request) -> httpx.Response:
        return httpx.Response(
            500,
            json={"error": {"message": f"Rejected key {TEST_API_KEY} on upstream"}},
        )

    client, http_client = _make_client(http_error_handler, max_retries=1)

    async def run_http_error() -> str:
        async with http_client:
            with pytest.raises(GeminiServerError) as exc_info:
                await client.generate_content(prompt="Hello")
            return str(exc_info.value)

    http_msg = asyncio.run(run_http_error())
    assert TEST_API_KEY not in http_msg
    assert REDACTED_VALUE in http_msg

    def network_error_handler(request: httpx.Request) -> httpx.Response:
        raise httpx.ConnectError(f"Connection failed with {TEST_API_KEY}", request=request)

    client2, http_client2 = _make_client(network_error_handler, max_retries=1)

    async def run_network_error() -> str:
        async with http_client2:
            with pytest.raises(GeminiNetworkError) as exc_info:
                await client2.generate_content(prompt="Hello")
            return str(exc_info.value)

    network_msg = asyncio.run(run_network_error())
    assert TEST_API_KEY not in network_msg
    assert REDACTED_VALUE in network_msg


def test_context_manager_closes_owned_http_client() -> None:
    """GeminiClient closes its own internal AsyncClient when exiting async with."""

    async def run() -> bool:
        client = GeminiClient(settings=Settings(gemini_api_key=TEST_API_KEY))
        async with client:
            assert client._http_client.is_closed is False
        return client._http_client.is_closed

    assert asyncio.run(run()) is True
