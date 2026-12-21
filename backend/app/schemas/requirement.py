"""Pydantic schemas for extracted and evidence-validated project requirements."""

from __future__ import annotations

from enum import Enum
from typing import Literal

from pydantic import BaseModel, Field

from app.utils.text_matching import EvidenceSpan


class RequirementCategory(str, Enum):
    """High-level category for an extracted project requirement."""

    FUNCTIONAL = "functional"
    NON_FUNCTIONAL = "non_functional"
    TECHNICAL = "technical"
    BUSINESS = "business"
    CONSTRAINT = "constraint"
    OTHER = "other"


class RequirementClassification(str, Enum):
    """Evidence-backed classification assigned by the Evidence Intelligence Engine."""

    CONFIRMED = "CONFIRMED"
    UNCLEAR = "UNCLEAR"


class EvidenceIssueCode(str, Enum):
    """Structured diagnostic codes explaining why a requirement is not confirmed."""

    MISSING_EVIDENCE = "missing_evidence"
    WHITESPACE_ONLY_EVIDENCE = "whitespace_only_evidence"
    QUOTE_NOT_FOUND = "quote_not_found"
    UNSUPPORTED_DETAILS = "unsupported_details"
    AMBIGUOUS_OR_INCOMPLETE = "ambiguous_or_incomplete"
    INSUFFICIENT_EVIDENCE = "insufficient_evidence"
    DUPLICATE_REQUIREMENT_ID = "duplicate_requirement_id"


class ExtractedRequirement(BaseModel):
    """A single atomic requirement extracted from an original client request."""

    id: str = Field(
        ...,
        min_length=1,
        description="Unique requirement identifier (e.g. REQ-001).",
    )
    description: str = Field(
        ...,
        min_length=1,
        description="Atomic, faithful description of the requirement.",
    )
    category: RequirementCategory = Field(
        default=RequirementCategory.FUNCTIONAL,
        description="High-level requirement category.",
    )
    evidence_quote: str | None = Field(
        default=None,
        description=(
            "Exact verbatim quotation from the original request supporting this "
            "requirement, or null if no verbatim quotation is available."
        ),
    )
    notes: str | None = Field(
        default=None,
        description="Optional factual extraction note (e.g. missing or mismatched quote).",
    )


class RequirementExtractionResult(BaseModel):
    """Structured result returned by RequirementExtractor."""

    original_request: str = Field(
        ...,
        description="Exact original client project request, preserved verbatim.",
    )
    requirements: list[ExtractedRequirement] = Field(
        default_factory=list,
        description="Atomic requirements extracted from the original request.",
    )
    insufficient_input: bool = Field(
        default=False,
        description="True when the request lacks enough substance to extract requirements.",
    )
    extraction_note: str | None = Field(
        default=None,
        description="Optional factual note describing extraction limits or empty input.",
    )


class EvidenceIssue(BaseModel):
    """Diagnostic record describing an evidence, grounding, or metadata issue."""

    code: EvidenceIssueCode
    message: str
    detail: str | None = None


class EvidenceVerification(BaseModel):
    """Deterministic verification outcome and source offsets for a requirement quote."""

    is_exact_match: bool
    match_status: Literal["matched", "empty", "whitespace_only", "not_found"]
    source_quote: str | None = Field(
        default=None,
        description="Verified verbatim substring from the original request, or null if invalid.",
    )
    start_offset: int | None = Field(
        default=None,
        ge=0,
        description="Primary 0-based inclusive start offset in original_request.",
    )
    end_offset: int | None = Field(
        default=None,
        gt=0,
        description="Primary 0-based exclusive end offset in original_request.",
    )
    occurrence_count: int = Field(default=0, ge=0)
    all_occurrences: list[EvidenceSpan] = Field(default_factory=list)
    reason: str


class MissingDecision(BaseModel):
    """A project decision explicitly marked as missing (kept separate from requirements)."""

    id: str = Field(..., min_length=1, description="Unique missing-decision identifier.")
    description: str = Field(..., min_length=1, description="Decision that has not been specified.")
    reason: str = Field(..., min_length=1, description="Why this decision is considered missing.")
    related_requirement_id: str | None = Field(
        default=None,
        description="Optional ID of a related requirement affected by the missing decision.",
    )
    category: str = Field(default="other")
    clarification_question: str | None = Field(default=None)
    source_phrase: str | None = Field(default=None)
    start_offset: int | None = Field(default=None, ge=0)
    end_offset: int | None = Field(default=None, gt=0)


class ValidatedRequirement(BaseModel):
    """An extracted requirement enriched with deterministic evidence validation."""

    id: str
    original_id: str | None = Field(
        default=None,
        description="Original ID if renamed to resolve a duplicate ID collision.",
    )
    description: str
    category: RequirementCategory
    classification: RequirementClassification
    classification_reason: str
    evidence: EvidenceVerification
    issues: list[EvidenceIssue] = Field(default_factory=list)
    unsupported_assumptions: list[str] = Field(default_factory=list)
    notes: str | None = None


class EvidenceValidationResult(BaseModel):
    """Complete deterministic Evidence Intelligence Engine output."""

    original_request: str = Field(
        ...,
        description="Unchanged original client project request.",
    )
    validated_requirements: list[ValidatedRequirement] = Field(default_factory=list)
    missing_decisions: list[MissingDecision] = Field(default_factory=list)
    confirmed_count: int = Field(default=0, ge=0)
    unclear_count: int = Field(default=0, ge=0)
    invalid_evidence_count: int = Field(default=0, ge=0)
    duplicate_id_warnings: list[str] = Field(default_factory=list)
