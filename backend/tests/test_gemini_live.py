"""Opt-in real-Gemini integration smoke test.

This test is skipped unless GEMINI_API_KEY is configured. It never logs or
returns the secret and makes only one extraction call when enabled.
"""

from __future__ import annotations

import asyncio

import pytest

from app.config import get_settings
from app.services.gemini_client import GeminiError
from app.services.requirement_extractor import RequirementExtractor


_settings = get_settings()
_has_key = _settings.gemini_api_key is not None


@pytest.mark.skipif(
    not _has_key,
    reason="GEMINI_API_KEY is not configured; real Gemini verification skipped.",
)
def test_real_gemini_requirement_extraction_smoke() -> None:
    text = "Build a responsive web portal for customers. Customers can export PDF invoices."

    async def run_smoke() -> None:
        extractor = RequirementExtractor()
        try:
            result = await extractor.extract(text)
        except GeminiError as exc:
            secret = (
                _settings.gemini_api_key.get_secret_value()
                if _settings.gemini_api_key is not None
                else None
            )
            message = str(exc)
            if secret:
                assert secret not in message
            raise

        assert result.original_request == text
        assert isinstance(result.requirements, list)
        assert result.insufficient_input is False or result.requirements == []
        for requirement in result.requirements:
            assert requirement.id
            assert requirement.description.strip()
            if requirement.evidence_quote is not None:
                assert requirement.evidence_quote in text

    asyncio.run(run_smoke())
