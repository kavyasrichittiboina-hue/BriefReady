"""Pydantic models for deterministic structured project briefs."""

from __future__ import annotations

from enum import Enum

from pydantic import BaseModel, Field

from app.schemas.findings import ClarificationQuestion, VagueWordingFinding


class ReadinessLevel(str, Enum):
    READY = "ready"
    PARTIALLY_READY = "partially_ready"
    NOT_READY = "not_ready"


class BriefSourceTrace(BaseModel):
    requirement_id: str | None = None
    source_phrase: str | None = None
    start_offset: int | None = Field(default=None, ge=0)
    end_offset: int | None = Field(default=None, gt=0)


class BriefRequirement(BaseModel):
    id: str
    description: str
    category: str
    source_phrase: str
    start_offset: int | None = Field(default=None, ge=0)
    end_offset: int | None = Field(default=None, gt=0)


class BriefUnclearRequirement(BaseModel):
    id: str
    description: str
    classification_reason: str
    source_phrase: str | None = None
    start_offset: int | None = Field(default=None, ge=0)
    end_offset: int | None = Field(default=None, gt=0)


class BriefMissingInformation(BaseModel):
    id: str
    category: str
    description: str
    reason: str
    clarification_question: str | None = None
    related_requirement_id: str | None = None


class BriefVagueWording(BaseModel):
    id: str
    source_phrase: str
    category: str
    explanation: str
    clarification_question: str
    start_offset: int | None = Field(default=None, ge=0)
    end_offset: int | None = Field(default=None, gt=0)


class ReadinessSummary(BaseModel):
    level: ReadinessLevel
    understood_summary: str
    unresolved_summary: str
    assessment: str
    confirmed_requirement_count: int = Field(default=0, ge=0)
    unclear_requirement_count: int = Field(default=0, ge=0)
    missing_information_count: int = Field(default=0, ge=0)
    high_priority_question_count: int = Field(default=0, ge=0)


class ProjectBrief(BaseModel):
    project_title: str
    project_summary: str
    original_request: str
    objectives: list[str] = Field(default_factory=list)
    target_users: list[str] = Field(default_factory=list)
    target_users_status: str = "Not specified"
    confirmed_requirements: list[BriefRequirement] = Field(default_factory=list)
    unclear_requirements: list[BriefUnclearRequirement] = Field(default_factory=list)
    missing_information: list[BriefMissingInformation] = Field(default_factory=list)
    vague_wording: list[BriefVagueWording] = Field(default_factory=list)
    clarification_questions: list[ClarificationQuestion] = Field(default_factory=list)
    deliverables: list[BriefRequirement] = Field(default_factory=list)
    assumptions: list[str] = Field(default_factory=list)
    constraints: list[str] = Field(default_factory=list)
    readiness: ReadinessSummary


StructuredProjectBrief = ProjectBrief
BriefGenerationResult = ProjectBrief