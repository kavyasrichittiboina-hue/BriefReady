"""Input request schemas for BriefReady analysis endpoints and services."""

from __future__ import annotations

from pydantic import BaseModel, Field, field_validator

MAX_PROJECT_REQUEST_LENGTH = 20_000


class ProjectRequest(BaseModel):
    """Client project request payload preserving the exact original text."""

    raw_text: str = Field(
        ...,
        max_length=MAX_PROJECT_REQUEST_LENGTH,
        description="Exact original client project request text, preserved verbatim.",
    )


class AnalysisRequest(BaseModel):
    """POST /api/v1/analyze request payload."""

    original_request: str = Field(
        ...,
        min_length=1,
        max_length=MAX_PROJECT_REQUEST_LENGTH,
        description="Exact original client project request text, preserved verbatim.",
    )

    @field_validator("original_request")
    @classmethod
    def reject_whitespace_only(cls, value: str) -> str:
        if not value.strip():
            raise ValueError("original_request must contain non-whitespace text.")
        return value
