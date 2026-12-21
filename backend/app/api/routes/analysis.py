"""POST /api/v1/analyze route for complete BriefReady analysis."""

from __future__ import annotations

from fastapi import APIRouter, Request
from fastapi.responses import JSONResponse

from app.schemas.analysis import AnalysisResponse
from app.schemas.request import AnalysisRequest
from app.services.gemini_client import (
    GeminiAuthenticationError,
    GeminiConfigurationError,
    GeminiInvalidRequestError,
    GeminiMalformedResponseError,
    GeminiNetworkError,
    GeminiRateLimitError,
    GeminiServerError,
    GeminiTimeoutError,
)
from app.services.orchestrator import AnalysisOrchestrator
from app.services.requirement_extractor import RequirementExtractionError


router = APIRouter(prefix="/api/v1", tags=["Analysis"])


def _gemini_error_response(exc: Exception) -> JSONResponse:
    if isinstance(exc, GeminiConfigurationError):
        status = 503
        code = exc.code
        message = "Gemini API is not configured. Set a valid GEMINI_API_KEY."
    elif isinstance(exc, GeminiAuthenticationError):
        status = 502
        code = exc.code
        message = "Gemini API authentication failed."
    elif isinstance(exc, GeminiRateLimitError):
        status = 429
        code = exc.code
        message = "Gemini API quota or rate limit has been exceeded."
    elif isinstance(exc, GeminiTimeoutError):
        status = 504
        code = exc.code
        message = "Gemini API timed out."
    elif isinstance(exc, (GeminiMalformedResponseError, GeminiInvalidRequestError)):
        status = 502
        code = exc.code
        message = "Gemini API returned an invalid or malformed response."
    elif isinstance(exc, (GeminiServerError, GeminiNetworkError)):
        status = 502
        code = exc.code
        message = "Gemini API is temporarily unavailable."
    elif isinstance(exc, RequirementExtractionError):
        status = 502
        code = exc.code
        message = "Requirement extraction failed."
    else:
        status = 502
        code = "upstream_ai_error"
        message = "The upstream AI service failed."
    return JSONResponse(
        status_code=status,
        content={"error": {"code": code, "message": message}},
    )


@router.post(
    "/analyze",
    response_model=AnalysisResponse,
    summary="Analyze a client project request",
    description=(
        "Extracts requirements using Gemini, validates source evidence deterministically, "
        "detects gaps and vague wording, and generates a structured project brief."
    ),
)
async def analyze_request(payload: AnalysisRequest, request: Request) -> AnalysisResponse:
    orchestrator = getattr(request.app.state, "analysis_orchestrator", None)
    if not isinstance(orchestrator, AnalysisOrchestrator) and orchestrator is not None:
        if hasattr(orchestrator, "analyze"):
            try:
                return await orchestrator.analyze(payload.original_request)
            except Exception as exc:
                if hasattr(exc, "code"):
                    return _gemini_error_response(exc)
                raise
    if orchestrator is None:
        settings = getattr(request.app.state, "settings", None)
        orchestrator = AnalysisOrchestrator(settings=settings)

    try:
        return await orchestrator.analyze(payload.original_request)
    except (ValueError, RequirementExtractionError) as exc:
        if isinstance(exc, ValueError):
            raise
        return _gemini_error_response(exc)
    except Exception as exc:
        if hasattr(exc, "code"):
            return _gemini_error_response(exc)
        raise