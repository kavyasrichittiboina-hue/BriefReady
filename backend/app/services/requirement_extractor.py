"""AI Requirement Extraction service for BriefReady (Phase 4).

Extracts atomic, structured requirements from an original client project request
using the existing reusable `GeminiClient`, without inventing unsupported details
or fabricating supporting quotations. Full Evidence Intelligence Engine verification
and requirement classification are implemented in later phases.
"""

from __future__ import annotations

import logging
from typing import Any

from pydantic import BaseModel, Field

from app.prompts.templates import (
    REQUIREMENT_EXTRACTION_RESPONSE_SCHEMA,
    REQUIREMENT_EXTRACTION_SYSTEM_INSTRUCTION,
    build_requirement_extraction_prompt,
)
from app.schemas.request import ProjectRequest
from app.schemas.requirement import (
    ExtractedRequirement,
    RequirementCategory,
    RequirementExtractionResult,
)
from app.services.gemini_client import GeminiClient, GeminiError

logger = logging.getLogger("briefready.extractor")

MISMATCHED_QUOTE_NOTE = (
    "Model-provided evidence quote did not match the original request verbatim and was discarded."
)
MISSING_QUOTE_NOTE = "No exact supporting quotation was provided for this requirement."
EMPTY_REQUEST_NOTE = "No project request text was provided."
NO_REQUIREMENTS_NOTE = (
    "The provided request did not contain enough concrete information to extract requirements."
)


class RequirementExtractionError(Exception):
    """Safe application-level error raised for unexpected extraction failures."""

    code: str = "requirement_extraction_error"

    def __init__(self, message: str) -> None:
        super().__init__(message)
        self.message = message


class _RawExtractedRequirement(BaseModel):
    """Permissive deserialization model for a single Gemini-returned requirement."""

    id: str = ""
    description: str = ""
    category: str = RequirementCategory.FUNCTIONAL.value
    evidence_quote: str | None = None
    notes: str | None = None


class _RawExtractionPayload(BaseModel):
    """Permissive deserialization model for the structured Gemini extraction payload."""

    requirements: list[_RawExtractedRequirement] = Field(default_factory=list)
    insufficient_input: bool = False
    extraction_note: str | None = None


def _normalize_category(raw_category: str) -> RequirementCategory:
    """Map raw category text safely into RequirementCategory."""
    cleaned = raw_category.strip().lower()
    try:
        return RequirementCategory(cleaned)
    except ValueError:
        return RequirementCategory.OTHER


def _append_note(existing: str | None, addition: str) -> str:
    """Combine factual notes without duplication."""
    if not existing or not existing.strip():
        return addition
    cleaned = existing.strip()
    if addition in cleaned:
        return cleaned
    return f"{cleaned} {addition}"


def _sanitize_evidence_quote(
    raw_quote: str | None,
    original_request: str,
    existing_note: str | None,
) -> tuple[str | None, str | None]:
    """Ensure evidence quotes are either verbatim substrings of the request or None."""
    if raw_quote is None or not raw_quote.strip():
        return None, _append_note(existing_note, MISSING_QUOTE_NOTE)

    if raw_quote in original_request:
        return raw_quote, existing_note.strip() if existing_note and existing_note.strip() else None

    return None, _append_note(existing_note, MISMATCHED_QUOTE_NOTE)


def _assign_unique_id(raw_id: str, index: int, used_ids: set[str]) -> str:
    """Preserve valid unique IDs or assign a canonical sequential REQ-NNN ID."""
    candidate = raw_id.strip()
    if candidate and candidate not in used_ids:
        used_ids.add(candidate)
        return candidate

    counter = index
    while True:
        generated = f"REQ-{counter:03d}"
        if generated not in used_ids:
            used_ids.add(generated)
            return generated
        counter += 1


class RequirementExtractor:
    """Extracts atomic structured requirements via the reusable GeminiClient."""

    def __init__(
        self,
        gemini_client: GeminiClient | None = None,
        *,
        temperature: float = 0.1,
    ) -> None:
        self._gemini_client = gemini_client
        self._temperature = temperature

    async def _invoke_gemini(self, original_request: str) -> _RawExtractionPayload:
        prompt = build_requirement_extraction_prompt(original_request)
        call_kwargs: dict[str, Any] = {
            "prompt": prompt,
            "system_instruction": REQUIREMENT_EXTRACTION_SYSTEM_INSTRUCTION,
            "response_schema": REQUIREMENT_EXTRACTION_RESPONSE_SCHEMA,
            "response_model": _RawExtractionPayload,
            "temperature": self._temperature,
        }

        if self._gemini_client is not None:
            response = await self._gemini_client.generate_json(**call_kwargs)
        else:
            async with GeminiClient() as client:
                response = await client.generate_json(**call_kwargs)

        parsed = response.parsed_json
        if not isinstance(parsed, _RawExtractionPayload):
            raise RequirementExtractionError(
                "Requirement extraction received an unexpected response payload."
            )
        return parsed

    def _normalize_payload(
        self,
        raw_payload: _RawExtractionPayload,
        original_request: str,
    ) -> RequirementExtractionResult:
        used_ids: set[str] = set()
        requirements: list[ExtractedRequirement] = []

        for idx, raw_item in enumerate(raw_payload.requirements, start=1):
            description = raw_item.description.strip()
            if not description:
                continue

            req_id = _assign_unique_id(raw_item.id, idx, used_ids)
            category = _normalize_category(raw_item.category)
            evidence_quote, notes = _sanitize_evidence_quote(
                raw_item.evidence_quote,
                original_request,
                raw_item.notes,
            )

            requirements.append(
                ExtractedRequirement(
                    id=req_id,
                    description=description,
                    category=category,
                    evidence_quote=evidence_quote,
                    notes=notes,
                )
            )

        insufficient = raw_payload.insufficient_input or len(requirements) == 0
        extraction_note = (
            raw_payload.extraction_note.strip()
            if raw_payload.extraction_note and raw_payload.extraction_note.strip()
            else None
        )
        if insufficient and extraction_note is None:
            extraction_note = NO_REQUIREMENTS_NOTE

        return RequirementExtractionResult(
            original_request=original_request,
            requirements=requirements,
            insufficient_input=insufficient,
            extraction_note=extraction_note,
        )

    async def extract(self, request: ProjectRequest | str) -> RequirementExtractionResult:
        """Extract structured requirements from an original client project request.

        Args:
            request: A `ProjectRequest` instance or raw request string.

        Returns:
            A validated `RequirementExtractionResult` preserving `original_request` verbatim.

        Raises:
            ValueError: If `request` is neither a `ProjectRequest` nor a `str`,
                or fails `ProjectRequest` validation.
            GeminiError: For safe, secret-redacted Gemini configuration/API failures.
            RequirementExtractionError: For unexpected non-Gemini extraction failures.
        """
        if isinstance(request, ProjectRequest):
            validated = request
        elif isinstance(request, str):
            validated = ProjectRequest(raw_text=request)
        else:
            raise ValueError("Project request must be a ProjectRequest or string.")

        original_request = validated.raw_text
        if not original_request.strip():
            return RequirementExtractionResult(
                original_request=original_request,
                requirements=[],
                insufficient_input=True,
                extraction_note=EMPTY_REQUEST_NOTE,
            )

        try:
            raw_payload = await self._invoke_gemini(original_request)
            return self._normalize_payload(raw_payload, original_request)
        except GeminiError:
            raise
        except Exception as exc:
            logger.exception("Unexpected failure during requirement extraction")
            raise RequirementExtractionError(
                "An unexpected error occurred during requirement extraction."
            ) from exc
