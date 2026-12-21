"""Pydantic response models for the complete BriefReady analysis API."""

from __future__ import annotations

from pydantic import BaseModel

from app.schemas.brief import ProjectBrief, ReadinessLevel
from app.schemas.findings import (
    ClarificationQuestion,
    MissingInformationFinding,
    VagueWordingFinding,
)
from app.schemas.requirement import (
    EvidenceValidationResult,
    ExtractedRequirement,
    RequirementExtractionResult,
    ValidatedRequirement,
)


class AnalysisResponse(BaseModel):
    """Complete Phase 4-8 analysis result returned by the API."""

    original_request: str
    extraction: RequirementExtractionResult
    extracted_requirements: list[ExtractedRequirement]
    evidence_validation: EvidenceValidationResult
    confirmed_requirements: list[ValidatedRequirement]
    unclear_requirements: list[ValidatedRequirement]
    vague_wording: list[VagueWordingFinding]
    missing_information: list[MissingInformationFinding]
    clarification_questions: list[ClarificationQuestion]
    project_brief: ProjectBrief
    readiness_status: ReadinessLevel
