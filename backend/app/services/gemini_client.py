"""Reusable asynchronous Google Gemini REST API client for BriefReady.

Uses HTTPX directly against the official Gemini `generateContent` endpoint with
header-based authentication (`x-goog-api-key`), structured JSON output support,
bounded Tenacity retries for transient errors only, and secret redaction.
"""

from __future__ import annotations

import json
import logging
from typing import Any, Self, TypeVar

import httpx
from pydantic import BaseModel, SecretStr
from tenacity import (
    AsyncRetrying,
    retry_if_exception_type,
    stop_after_attempt,
    wait_exponential,
)

from app.config import Settings, get_settings

logger = logging.getLogger("briefready.gemini")

GEMINI_API_BASE_URL = "https://generativelanguage.googleapis.com/v1beta/models"
REDACTED_VALUE = "[REDACTED]"
TModel = TypeVar("TModel", bound=BaseModel)


def redact_secret(text: str, secret: str | None) -> str:
    """Replace any occurrence of the raw API key inside error text."""
    if not text:
        return ""
    if secret:
        return text.replace(secret, REDACTED_VALUE)
    return text


# ---------------------------------------------------------------------------
# Application-level Gemini exception hierarchy
# ---------------------------------------------------------------------------


class GeminiError(Exception):
    """Base safe exception raised by the Gemini integration layer."""

    code: str = "gemini_error"
    retryable: bool = False

    def __init__(
        self,
        message: str,
        *,
        status_code: int | None = None,
        secret_to_redact: str | None = None,
    ) -> None:
        safe_message = redact_secret(message, secret_to_redact)
        super().__init__(safe_message)
        self.message = safe_message
        self.status_code = status_code


class GeminiConfigurationError(GeminiError):
    """Raised when required Gemini configuration (e.g. API key) is missing or invalid."""

    code = "gemini_configuration_error"
    retryable = False


class GeminiAuthenticationError(GeminiError):
    """Raised on HTTP 401/403 authentication or authorization failures."""

    code = "gemini_authentication_error"
    retryable = False


class GeminiInvalidRequestError(GeminiError):
    """Raised on non-retryable 4xx request errors (e.g. invalid model or payload)."""

    code = "gemini_invalid_request"
    retryable = False


class GeminiRateLimitError(GeminiError):
    """Raised on HTTP 429 rate-limit responses."""

    code = "gemini_rate_limited"
    retryable = True


class GeminiServerError(GeminiError):
    """Raised on HTTP 5xx Gemini API server errors."""

    code = "gemini_server_error"
    retryable = True


class GeminiNetworkError(GeminiError):
    """Raised on network or transport-level failures reaching Gemini."""

    code = "gemini_network_error"
    retryable = True


class GeminiTimeoutError(GeminiError):
    """Raised when a Gemini API request exceeds the configured timeout."""

    code = "gemini_timeout"
    retryable = True


class GeminiMalformedResponseError(GeminiError):
    """Raised when Gemini returns missing, blocked, non-JSON, or invalid content."""

    code = "gemini_malformed_response"
    retryable = False


RETRYABLE_GEMINI_ERRORS = (
    GeminiRateLimitError,
    GeminiServerError,
    GeminiNetworkError,
    GeminiTimeoutError,
)


# ---------------------------------------------------------------------------
# Response contract
# ---------------------------------------------------------------------------


class GeminiResponse(BaseModel):
    """Parsed response returned by GeminiClient."""

    text: str
    model: str
    finish_reason: str | None = None
    parsed_json: Any | None = None


# ---------------------------------------------------------------------------
# Asynchronous client
# ---------------------------------------------------------------------------


class GeminiClient:
    """Async HTTPX client for the Google Gemini `generateContent` REST API."""

    def __init__(
        self,
        *,
        api_key: SecretStr | str | None = None,
        model: str | None = None,
        timeout: float | None = None,
        max_retries: int | None = None,
        retry_multiplier: float = 0.5,
        retry_min_wait: float = 0.5,
        retry_max_wait: float = 8.0,
        http_client: httpx.AsyncClient | None = None,
        settings: Settings | None = None,
    ) -> None:
        app_settings = settings or get_settings()

        resolved_key: SecretStr | None
        if api_key is None:
            resolved_key = app_settings.gemini_api_key
        elif isinstance(api_key, SecretStr):
            resolved_key = api_key
        else:
            cleaned = api_key.strip()
            resolved_key = SecretStr(cleaned) if cleaned else None

        self._api_key = resolved_key
        self._model = (model if model is not None else app_settings.gemini_model).strip()
        self._timeout = float(timeout if timeout is not None else app_settings.gemini_timeout)
        self._max_retries = int(
            max_retries if max_retries is not None else app_settings.gemini_max_retries
        )
        self._retry_multiplier = retry_multiplier
        self._retry_min_wait = retry_min_wait
        self._retry_max_wait = retry_max_wait

        if not self._model:
            raise GeminiConfigurationError("Gemini model identifier must not be empty.")
        if self._timeout <= 0:
            raise GeminiConfigurationError("Gemini timeout must be greater than zero.")
        if self._max_retries < 1:
            raise GeminiConfigurationError("Gemini max_retries must be at least 1.")

        self._owns_client = http_client is None
        self._http_client = http_client or httpx.AsyncClient(
            timeout=httpx.Timeout(self._timeout)
        )

    @property
    def model(self) -> str:
        """Configured Gemini model identifier."""
        return self._model

    @property
    def endpoint_url(self) -> str:
        """Official Gemini REST generateContent URL (contains no API key)."""
        return f"{GEMINI_API_BASE_URL}/{self._model}:generateContent"

    async def __aenter__(self) -> Self:
        return self

    async def __aexit__(self, exc_type: Any, exc: Any, tb: Any) -> None:
        await self.aclose()

    async def aclose(self) -> None:
        """Close the underlying HTTPX client if owned by this GeminiClient."""
        if self._owns_client and not self._http_client.is_closed:
            await self._http_client.aclose()

    def _require_api_key(self) -> str:
        if self._api_key is None:
            raise GeminiConfigurationError(
                "GEMINI_API_KEY is not configured. Set it in the backend environment."
            )
        value = self._api_key.get_secret_value().strip()
        if not value:
            raise GeminiConfigurationError(
                "GEMINI_API_KEY is empty. Set a valid key in the backend environment."
            )
        return value

    def _build_payload(
        self,
        *,
        prompt: str,
        system_instruction: str | None = None,
        response_mime_type: str | None = None,
        response_schema: dict[str, Any] | None = None,
        temperature: float | None = None,
    ) -> dict[str, Any]:
        if not prompt or not prompt.strip():
            raise GeminiInvalidRequestError("Prompt must not be empty.")

        payload: dict[str, Any] = {
            "contents": [
                {
                    "role": "user",
                    "parts": [{"text": prompt}],
                }
            ]
        }

        if system_instruction and system_instruction.strip():
            payload["systemInstruction"] = {
                "parts": [{"text": system_instruction}],
            }

        generation_config: dict[str, Any] = {}
        if response_mime_type is not None:
            generation_config["responseMimeType"] = response_mime_type
        if response_schema is not None:
            generation_config["responseSchema"] = response_schema
        if temperature is not None:
            generation_config["temperature"] = temperature

        if generation_config:
            payload["generationConfig"] = generation_config

        return payload

    def _extract_error_detail(self, response: httpx.Response, raw_key: str) -> str:
        """Extract a concise, secret-redacted message from a failed Gemini HTTP response."""
        detail = ""
        try:
            data = response.json()
            if isinstance(data, dict):
                error_obj = data.get("error")
                if isinstance(error_obj, dict) and isinstance(error_obj.get("message"), str):
                    detail = error_obj["message"]
        except ValueError:
            detail = ""

        return redact_secret(detail.strip(), raw_key)

    def _raise_for_status(self, response: httpx.Response, raw_key: str) -> None:
        status = response.status_code
        if 200 <= status < 300:
            return

        detail = self._extract_error_detail(response, raw_key)
        suffix = f" ({detail})" if detail else ""

        if status in (401, 403):
            raise GeminiAuthenticationError(
                f"Gemini API authentication failed with HTTP {status}{suffix}.",
                status_code=status,
                secret_to_redact=raw_key,
            )
        if status == 429:
            raise GeminiRateLimitError(
                f"Gemini API rate limit exceeded with HTTP 429{suffix}.",
                status_code=status,
                secret_to_redact=raw_key,
            )
        if 500 <= status <= 599:
            raise GeminiServerError(
                f"Gemini API server error with HTTP {status}{suffix}.",
                status_code=status,
                secret_to_redact=raw_key,
            )
        raise GeminiInvalidRequestError(
            f"Gemini API request rejected with HTTP {status}{suffix}.",
            status_code=status,
            secret_to_redact=raw_key,
        )

    def _parse_response(self, response: httpx.Response, raw_key: str) -> GeminiResponse:
        try:
            data = response.json()
        except ValueError as exc:
            raise GeminiMalformedResponseError(
                "Gemini API returned a non-JSON response envelope.",
                status_code=response.status_code,
                secret_to_redact=raw_key,
            ) from exc

        if not isinstance(data, dict):
            raise GeminiMalformedResponseError(
                "Gemini API returned an unexpected response structure.",
                status_code=response.status_code,
                secret_to_redact=raw_key,
            )

        candidates = data.get("candidates")
        if not isinstance(candidates, list) or not candidates:
            block_reason = None
            prompt_feedback = data.get("promptFeedback")
            if isinstance(prompt_feedback, dict):
                block_reason = prompt_feedback.get("blockReason")
            reason_msg = f" (blockReason: {block_reason})" if block_reason else ""
            raise GeminiMalformedResponseError(
                f"Gemini API response contained no candidates{reason_msg}.",
                status_code=response.status_code,
                secret_to_redact=raw_key,
            )

        first_candidate = candidates[0]
        if not isinstance(first_candidate, dict):
            raise GeminiMalformedResponseError(
                "Gemini API candidate entry was malformed.",
                status_code=response.status_code,
                secret_to_redact=raw_key,
            )

        finish_reason = first_candidate.get("finishReason")
        content = first_candidate.get("content")
        parts = content.get("parts") if isinstance(content, dict) else None
        if not isinstance(parts, list) or not parts:
            raise GeminiMalformedResponseError(
                "Gemini API response candidate contained no content parts.",
                status_code=response.status_code,
                secret_to_redact=raw_key,
            )

        text_chunks = [
            part["text"]
            for part in parts
            if isinstance(part, dict) and isinstance(part.get("text"), str)
        ]
        combined_text = "".join(text_chunks).strip()
        if not combined_text:
            raise GeminiMalformedResponseError(
                "Gemini API response contained empty text content.",
                status_code=response.status_code,
                secret_to_redact=raw_key,
            )

        return GeminiResponse(
            text=combined_text,
            model=self._model,
            finish_reason=finish_reason if isinstance(finish_reason, str) else None,
        )

    async def _send_once(self, payload: dict[str, Any], raw_key: str) -> GeminiResponse:
        headers = {
            "Content-Type": "application/json",
            "x-goog-api-key": raw_key,
        }
        try:
            response = await self._http_client.post(
                self.endpoint_url,
                headers=headers,
                json=payload,
                timeout=self._timeout,
            )
        except httpx.TimeoutException as exc:
            raise GeminiTimeoutError(
                f"Gemini API request timed out after {self._timeout}s.",
                secret_to_redact=raw_key,
            ) from exc
        except httpx.RequestError as exc:
            safe_exc = redact_secret(str(exc), raw_key)
            raise GeminiNetworkError(
                f"Network error while contacting Gemini API: {safe_exc}",
                secret_to_redact=raw_key,
            ) from exc

        self._raise_for_status(response, raw_key)
        return self._parse_response(response, raw_key)

    async def generate_content(
        self,
        *,
        prompt: str,
        system_instruction: str | None = None,
        response_mime_type: str | None = None,
        response_schema: dict[str, Any] | None = None,
        temperature: float | None = None,
    ) -> GeminiResponse:
        """Send a prompt to Gemini with bounded retries for transient errors."""
        raw_key = self._require_api_key()
        payload = self._build_payload(
            prompt=prompt,
            system_instruction=system_instruction,
            response_mime_type=response_mime_type,
            response_schema=response_schema,
            temperature=temperature,
        )

        async for attempt in AsyncRetrying(
            stop=stop_after_attempt(self._max_retries),
            wait=wait_exponential(
                multiplier=self._retry_multiplier,
                min=self._retry_min_wait,
                max=self._retry_max_wait,
            ),
            retry=retry_if_exception_type(RETRYABLE_GEMINI_ERRORS),
            reraise=True,
        ):
            with attempt:
                attempt_number = attempt.retry_state.attempt_number
                logger.debug(
                    "Sending Gemini request model=%s attempt=%d/%d",
                    self._model,
                    attempt_number,
                    self._max_retries,
                )
                return await self._send_once(payload, raw_key)

        raise GeminiError("Gemini request failed without producing a response.")  # pragma: no cover

    async def generate_json(
        self,
        *,
        prompt: str,
        system_instruction: str | None = None,
        response_schema: dict[str, Any] | None = None,
        response_model: type[TModel] | None = None,
        temperature: float | None = None,
    ) -> GeminiResponse:
        """Request and validate a structured JSON response from Gemini."""
        response = await self.generate_content(
            prompt=prompt,
            system_instruction=system_instruction,
            response_mime_type="application/json",
            response_schema=response_schema,
            temperature=temperature,
        )

        try:
            parsed = json.loads(response.text)
        except json.JSONDecodeError as exc:
            raise GeminiMalformedResponseError(
                "Gemini API returned invalid JSON content.",
                secret_to_redact=self._api_key.get_secret_value() if self._api_key else None,
            ) from exc

        if response_model is not None:
            try:
                parsed = response_model.model_validate(parsed)
            except Exception as exc:
                raise GeminiMalformedResponseError(
                    "Gemini API JSON did not match the expected response schema.",
                    secret_to_redact=self._api_key.get_secret_value() if self._api_key else None,
                ) from exc

        return response.model_copy(update={"parsed_json": parsed})
