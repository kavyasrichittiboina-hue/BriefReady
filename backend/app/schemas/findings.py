"""Pydantic schemas for Phase 6 vague wording and missing-information findings."""

from __future__ import annotations

from enum import Enum

from pydantic import BaseModel, Field, model_validator


class VagueFindingCategory(str, Enum):
    QUALITY = "quality"
    USABILITY = "usability"
    PERFORMANCE = "performance"
    SECURITY = "security"
    SCALABILITY = "scalability"
    DESIGN = "design"
    EXPERIENCE = "experience"
    UNCLEAR_REQUIREMENT = "unclear_requirement"


class VagueWordingFinding(BaseModel):
    id: str = Field(..., min_length=1)
    category: VagueFindingCategory
    source_phrase: str = Field(..., min_length=1)
    description: str = Field(..., min_length=1)
    reason: str = Field(..., min_length=1)
    clarification_question: str = Field(..., min_length=1)
    start_offset: int | None = Field(default=None, ge=0)
    end_offset: int | None = Field(default=None, gt=0)

    @model_validator(mode="after")
    def validate_source_offsets(self) -> "VagueWordingFinding":
        if (self.start_offset is None) != (self.end_offset is None):
            raise ValueError("start_offset and end_offset must be provided together.")
        if (
            self.start_offset is not None
            and self.end_offset is not None
            and self.end_offset <= self.start_offset
        ):
            raise ValueError("end_offset must be greater than start_offset.")
        return self


class MissingInformationCategory(str, Enum):
    TARGET_USERS = "target_users"
    PROJECT_SCOPE = "project_scope"
    REQUIRED_FEATURES = "required_features"
    AUTHENTICATION = "authentication"
    PAYMENT_GATEWAY = "payment_gateway"
    INTEGRATIONS = "integrations"
    PERFORMANCE = "performance"
    SECURITY = "security"
    PLATFORM = "platform"
    DATA_STORAGE = "data_storage"
    DELIVERY_TIMELINE = "delivery_timeline"
    BUDGET = "budget"
    ACCEPTANCE_CRITERIA = "acceptance_criteria"
    OTHER = "other"


class MissingInformationFinding(BaseModel):
    id: str = Field(..., min_length=1)
    category: MissingInformationCategory
    description: str = Field(..., min_length=1)
    reason: str = Field(..., min_length=1)
    clarification_question: str = Field(..., min_length=1)
    related_requirement_id: str | None = None
    source_phrase: str | None = None
    start_offset: int | None = Field(default=None, ge=0)
    end_offset: int | None = Field(default=None, gt=0)

    @model_validator(mode="after")
    def validate_source_offsets(self) -> "MissingInformationFinding":
        if (self.start_offset is None) != (self.end_offset is None):
            raise ValueError("start_offset and end_offset must be provided together.")
        if (
            self.start_offset is not None
            and self.end_offset is not None
            and self.end_offset <= self.start_offset
        ):
            raise ValueError("end_offset must be greater than start_offset.")
        if (self.start_offset is not None or self.end_offset is not None) and not self.source_phrase:
            raise ValueError("A source phrase is required when source offsets are provided.")
        if (self.start_offset is None or self.end_offset is None) and self.source_phrase:
            raise ValueError("A source phrase requires valid source offsets.")
        return self


class GapDetectionResult(BaseModel):
    original_request: str
    vague_findings: list[VagueWordingFinding] = Field(default_factory=list)
    missing_decisions: list[MissingInformationFinding] = Field(default_factory=list)

    @property
    def vague_wording_findings(self) -> list[VagueWordingFinding]:
        return self.vague_findings

    @property
    def missing_information_findings(self) -> list[MissingInformationFinding]:
        return self.missing_decisions

    @property
    def gaps(self) -> list[MissingInformationFinding]:
        return self.missing_decisions


class ClarificationPriority(str, Enum):
    HIGH = "HIGH"
    MEDIUM = "MEDIUM"
    LOW = "LOW"


class ClarificationQuestion(BaseModel):
    """A deterministic, traceable question for a client clarification."""

    id: str = Field(..., min_length=1)
    question: str = Field(..., min_length=1)
    priority: ClarificationPriority
    category: str = Field(..., min_length=1)
    reason: str = Field(..., min_length=1)
    related_requirement_ids: list[str] = Field(default_factory=list)
    related_finding_ids: list[str] = Field(default_factory=list)
    source_phrase: str | None = None
    start_offset: int | None = Field(default=None, ge=0)
    end_offset: int | None = Field(default=None, gt=0)
    missing_information: bool = False

    @model_validator(mode="after")
    def validate_source_traceability(self) -> "ClarificationQuestion":
        if (self.start_offset is None) != (self.end_offset is None):
            raise ValueError("start_offset and end_offset must be provided together.")
        if (
            self.start_offset is not None
            and self.end_offset is not None
            and self.end_offset <= self.start_offset
        ):
            raise ValueError("end_offset must be greater than start_offset.")
        if (self.start_offset is not None or self.end_offset is not None) and not self.source_phrase:
            raise ValueError("A source phrase is required when source offsets are provided.")
        if (self.start_offset is None or self.end_offset is None) and self.source_phrase:
            raise ValueError("A source phrase requires valid source offsets.")
        if self.missing_information and self.source_phrase is not None:
            raise ValueError("Missing information must not be represented as source evidence.")
        return self


class ClarificationQuestionResult(BaseModel):
    """Ordered clarification questions produced without external AI calls."""

    original_request: str = ""
    questions: list[ClarificationQuestion] = Field(default_factory=list)
    high_count: int = Field(default=0, ge=0)
    medium_count: int = Field(default=0, ge=0)
    low_count: int = Field(default=0, ge=0)


VagueFinding = VagueWordingFinding
MissingFinding = MissingInformationFinding
DetectionResult = GapDetectionResult
QuestionPriority = ClarificationPriority
QuestionFinding = ClarificationQuestion
QuestionResult = ClarificationQuestionResult