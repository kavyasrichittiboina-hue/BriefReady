"""Offline unit tests for BriefReady's Phase 4 RequirementExtractor."""

from __future__ import annotations

import asyncio
import json
from typing import Any

import httpx
import pytest
from pydantic import ValidationError

from app.prompts.templates import (
    REQUIREMENT_EXTRACTION_RESPONSE_SCHEMA,
    REQUIREMENT_EXTRACTION_SYSTEM_INSTRUCTION,
)
from app.schemas.request import MAX_PROJECT_REQUEST_LENGTH, ProjectRequest
from app.schemas.requirement import RequirementCategory
from app.services.gemini_client import (
    REDACTED_VALUE,
    GeminiAuthenticationError,
    GeminiClient,
    GeminiMalformedResponseError,
    GeminiRateLimitError,
    GeminiServerError,
)
from app.services.requirement_extractor import (
    EMPTY_REQUEST_NOTE,
    MISMATCHED_QUOTE_NOTE,
    MISSING_QUOTE_NOTE,
    RequirementExtractor,
)

TEST_API_KEY = "test-extractor-secret-98765"


def _make_mock_gemini_client(
    handler: Any,
    *,
    max_retries: int = 1,
) -> tuple[GeminiClient, httpx.AsyncClient]:
    transport = httpx.MockTransport(handler)
    http_client = httpx.AsyncClient(transport=transport)
    gemini_client = GeminiClient(
        api_key=TEST_API_KEY,
        model="gemini-helium",
        timeout=5.0,
        max_retries=max_retries,
        retry_multiplier=0.0,
        retry_min_wait=0.0,
        retry_max_wait=0.0,
        http_client=http_client,
    )
    return gemini_client, http_client


def _gemini_json_response(payload: dict[str, Any] | str) -> httpx.Response:
    text = payload if isinstance(payload, str) else json.dumps(payload)
    return httpx.Response(
        200,
        json={
            "candidates": [
                {
                    "content": {"parts": [{"text": text}]},
                    "finishReason": "STOP",
                }
            ]
        },
    )


def test_extract_clear_project_request_preserves_original_and_prompt_guards() -> None:
    """Clear request yields structured requirement, verbatim text, and guarded prompt."""
    original = "  Build a web portal where customers can download PDF invoices.  "
    captured_body: dict[str, Any] = {}

    def handler(request: httpx.Request) -> httpx.Response:
        nonlocal captured_body
        captured_body = json.loads(request.content.decode("utf-8"))
        return _gemini_json_response(
            {
                "requirements": [
                    {
                        "id": "REQ-001",
                        "description": "Allow customers to download invoices as PDF files via a web portal.",
                        "category": "functional",
                        "evidence_quote": "customers can download PDF invoices",
                        "notes": None,
                    }
                ],
                "insufficient_input": False,
                "extraction_note": None,
            }
        )

    gemini_client, http_client = _make_mock_gemini_client(handler)
    extractor = RequirementExtractor(gemini_client=gemini_client)

    async def run() -> Any:
        async with http_client:
            return await extractor.extract(ProjectRequest(raw_text=original))

    result = asyncio.run(run())

    assert result.original_request == original
    assert result.insufficient_input is False
    assert len(result.requirements) == 1
    req = result.requirements[0]
    assert req.id == "REQ-001"
    assert req.category == RequirementCategory.FUNCTIONAL
    assert req.evidence_quote == "customers can download PDF invoices"
    assert req.notes is None

    # Verify prompt structure and schema sent to GeminiClient
    assert (
        captured_body["systemInstruction"]["parts"][0]["text"]
        == REQUIREMENT_EXTRACTION_SYSTEM_INSTRUCTION
    )
    assert captured_body["generationConfig"]["responseMimeType"] == "application/json"
    assert (
        captured_body["generationConfig"]["responseSchema"]
        == REQUIREMENT_EXTRACTION_RESPONSE_SCHEMA
    )
    user_prompt = captured_body["contents"][0]["parts"][0]["text"]
    assert "<client_request>" in user_prompt
    assert original in user_prompt


def test_extract_multiple_requirements_normalizes_duplicate_ids_and_categories() -> None:
    """Multiple items keep unique IDs and unknown categories fall back to 'other'."""
    original = (
        "We need user login with SSO, sub-2-second page loads, "
        "and deployment on Render within a fixed Q1 window."
    )

    def handler(_request: httpx.Request) -> httpx.Response:
        return _gemini_json_response(
            {
                "requirements": [
                    {
                        "id": "REQ-001",
                        "description": "Support user login using SSO.",
                        "category": "functional",
                        "evidence_quote": "user login with SSO",
                    },
                    {
                        "id": "REQ-001",  # duplicate ID
                        "description": "Maintain page load times under 2 seconds.",
                        "category": "non_functional",
                        "evidence_quote": "sub-2-second page loads",
                    },
                    {
                        "id": "  ",  # blank ID
                        "description": "Deploy the application on Render within Q1.",
                        "category": "custom_unknown",
                        "evidence_quote": "deployment on Render within a fixed Q1 window",
                    },
                    {
                        "id": "REQ-004",
                        "description": "   ",  # blank description skipped
                        "category": "other",
                        "evidence_quote": None,
                    },
                ],
                "insufficient_input": False,
            }
        )

    gemini_client, http_client = _make_mock_gemini_client(handler)
    extractor = RequirementExtractor(gemini_client=gemini_client)

    async def run() -> Any:
        async with http_client:
            return await extractor.extract(original)

    result = asyncio.run(run())

    assert len(result.requirements) == 3
    ids = [r.id for r in result.requirements]
    assert len(set(ids)) == 3
    assert result.requirements[0].id == "REQ-001"
    assert result.requirements[1].id == "REQ-002"
    assert result.requirements[2].id == "REQ-003"
    assert result.requirements[2].category == RequirementCategory.OTHER


def test_extract_vague_request_preserves_uncertainty_without_inventing_details() -> None:
    """Vague request returning insufficient_input keeps honest empty/vague result."""
    original = "Make it modern, fast, and easy to use."

    def handler(_request: httpx.Request) -> httpx.Response:
        return _gemini_json_response(
            {
                "requirements": [],
                "insufficient_input": True,
                "extraction_note": "Request uses only subjective qualities without concrete deliverables.",
            }
        )

    gemini_client, http_client = _make_mock_gemini_client(handler)
    extractor = RequirementExtractor(gemini_client=gemini_client)

    async def run() -> Any:
        async with http_client:
            return await extractor.extract(original)

    result = asyncio.run(run())

    assert result.original_request == original
    assert result.requirements == []
    assert result.insufficient_input is True
    assert result.extraction_note is not None


@pytest.mark.parametrize("empty_input", ["", "   ", "\n\t  "])
def test_empty_or_whitespace_input_skips_gemini_safely(empty_input: str) -> None:
    """Empty/whitespace requests return insufficient_input=True with zero API calls."""
    calls = 0

    def handler(_request: httpx.Request) -> httpx.Response:
        nonlocal calls
        calls += 1
        return _gemini_json_response({"requirements": [], "insufficient_input": True})

    gemini_client, http_client = _make_mock_gemini_client(handler)
    extractor = RequirementExtractor(gemini_client=gemini_client)

    async def run() -> Any:
        async with http_client:
            return await extractor.extract(empty_input)

    result = asyncio.run(run())

    assert calls == 0
    assert result.original_request == empty_input
    assert result.requirements == []
    assert result.insufficient_input is True
    assert result.extraction_note == EMPTY_REQUEST_NOTE


def test_invalid_type_and_oversized_input_are_rejected() -> None:
    """Non-string inputs raise ValueError and oversized strings raise ValidationError."""
    extractor = RequirementExtractor()

    async def run_bad_type() -> None:
        await extractor.extract(12345)  # type: ignore[arg-type]

    with pytest.raises(ValueError, match="ProjectRequest or string"):
        asyncio.run(run_bad_type())

    oversized = "a" * (MAX_PROJECT_REQUEST_LENGTH + 1)

    async def run_oversized() -> None:
        await extractor.extract(oversized)

    with pytest.raises(ValidationError):
        asyncio.run(run_oversized())


def test_missing_and_mismatched_evidence_quotes_are_handled_honestly() -> None:
    """Null quotes stay null and hallucinated non-verbatim quotes are discarded."""
    original = "The dashboard should show monthly revenue charts."

    def handler(_request: httpx.Request) -> httpx.Response:
        return _gemini_json_response(
            {
                "requirements": [
                    {
                        "id": "REQ-001",
                        "description": "Display monthly revenue charts on the dashboard.",
                        "category": "functional",
                        "evidence_quote": "monthly revenue charts",
                        "notes": None,
                    },
                    {
                        "id": "REQ-002",
                        "description": "Support exporting charts to CSV.",
                        "category": "functional",
                        "evidence_quote": "exporting charts to CSV format",  # fabricated
                        "notes": None,
                    },
                    {
                        "id": "REQ-003",
                        "description": "Provide role-based dashboard access.",
                        "category": "non_functional",
                        "evidence_quote": None,  # missing
                        "notes": None,
                    },
                ],
                "insufficient_input": False,
            }
        )

    gemini_client, http_client = _make_mock_gemini_client(handler)
    extractor = RequirementExtractor(gemini_client=gemini_client)

    async def run() -> Any:
        async with http_client:
            return await extractor.extract(original)

    result = asyncio.run(run())

    valid_req, mismatched_req, missing_req = result.requirements
    assert valid_req.evidence_quote == "monthly revenue charts"
    assert valid_req.notes is None

    assert mismatched_req.evidence_quote is None
    assert mismatched_req.notes is not None
    assert MISMATCHED_QUOTE_NOTE in mismatched_req.notes

    assert missing_req.evidence_quote is None
    assert missing_req.notes is not None
    assert MISSING_QUOTE_NOTE in missing_req.notes


def test_malformed_gemini_output_raises_error() -> None:
    """Non-JSON or schema-incompatible Gemini responses raise GeminiMalformedResponseError."""

    def bad_json_handler(_request: httpx.Request) -> httpx.Response:
        return _gemini_json_response("{broken json")

    gemini_client, http_client = _make_mock_gemini_client(bad_json_handler)
    extractor = RequirementExtractor(gemini_client=gemini_client)

    async def run_bad_json() -> None:
        async with http_client:
            with pytest.raises(GeminiMalformedResponseError):
                await extractor.extract("Build an inventory tracker.")

    asyncio.run(run_bad_json())

    def wrong_schema_handler(_request: httpx.Request) -> httpx.Response:
        return _gemini_json_response({"requirements": "not-a-list", "insufficient_input": False})

    gemini_client2, http_client2 = _make_mock_gemini_client(wrong_schema_handler)
    extractor2 = RequirementExtractor(gemini_client=gemini_client2)

    async def run_wrong_schema() -> None:
        async with http_client2:
            with pytest.raises(GeminiMalformedResponseError):
                await extractor2.extract("Build an inventory tracker.")

    asyncio.run(run_wrong_schema())


def test_gemini_api_errors_propagate_safely_without_leaking_key() -> None:
    """Auth, rate-limit, and server errors surface cleanly with API keys redacted."""

    def auth_handler(_request: httpx.Request) -> httpx.Response:
        return httpx.Response(
            401,
            json={"error": {"message": f"Invalid key {TEST_API_KEY}"}},
        )

    client1, http1 = _make_mock_gemini_client(auth_handler)

    async def run_auth() -> str:
        async with http1:
            with pytest.raises(GeminiAuthenticationError) as exc_info:
                await RequirementExtractor(gemini_client=client1).extract("Build a booking app.")
            return str(exc_info.value)

    auth_msg = asyncio.run(run_auth())
    assert TEST_API_KEY not in auth_msg
    assert REDACTED_VALUE in auth_msg

    def rate_handler(_request: httpx.Request) -> httpx.Response:
        return httpx.Response(429, json={"error": {"message": "Rate limit exceeded."}})

    client2, http2 = _make_mock_gemini_client(rate_handler, max_retries=1)

    async def run_rate() -> None:
        async with http2:
            with pytest.raises(GeminiRateLimitError):
                await RequirementExtractor(gemini_client=client2).extract("Build a booking app.")

    asyncio.run(run_rate())

    def server_handler(_request: httpx.Request) -> httpx.Response:
        return httpx.Response(
            500,
            json={"error": {"message": f"Server fault for {TEST_API_KEY}"}},
        )

    client3, http3 = _make_mock_gemini_client(server_handler, max_retries=1)

    async def run_server() -> str:
        async with http3:
            with pytest.raises(GeminiServerError) as exc_info:
                await RequirementExtractor(gemini_client=client3).extract("Build a booking app.")
            return str(exc_info.value)

    server_msg = asyncio.run(run_server())
    assert TEST_API_KEY not in server_msg
    assert REDACTED_VALUE in server_msg
