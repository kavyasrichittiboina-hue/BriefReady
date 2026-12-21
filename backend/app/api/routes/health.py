"""Health check endpoint for BriefReady API."""

from typing import Literal

from fastapi import APIRouter
from pydantic import BaseModel

router = APIRouter(tags=["Health"])


class HealthResponse(BaseModel):
    """Response model for the service health check."""

    status: Literal["healthy"] = "healthy"
    service: str = "BriefReady API"


@router.get(
    "/health",
    response_model=HealthResponse,
    summary="Service health check",
    description="Returns the operational status of the BriefReady API without calling external services.",
)
def get_health() -> HealthResponse:
    """Return a lightweight health status payload."""
    return HealthResponse()
