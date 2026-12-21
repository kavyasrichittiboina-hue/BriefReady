"""FastAPI application entry point for BriefReady."""

from __future__ import annotations

import logging
from http import HTTPStatus
from typing import Any

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException as StarletteHTTPException

from app.api.routes.health import router as health_router
from app.api.routes.analysis import router as analysis_router
from app.config import Settings, get_settings
from app.services.orchestrator import AnalysisOrchestrator

logger = logging.getLogger("briefready")


def _error_payload(
    code: str,
    message: str,
    details: list[dict[str, Any]] | None = None,
) -> dict[str, Any]:
    """Build a consistent JSON error response body."""
    body: dict[str, Any] = {"code": code, "message": message}
    if details is not None:
        body["details"] = details
    return {"error": body}


def _http_error_code(status_code: int) -> str:
    """Convert an HTTP status code into a stable snake_case error code."""
    try:
        return HTTPStatus(status_code).name.lower()
    except ValueError:
        return "http_error"


def _register_exception_handlers(app: FastAPI) -> None:
    """Register centralised JSON exception handlers on the FastAPI application."""

    @app.exception_handler(StarletteHTTPException)
    async def handle_http_exception(
        _request: Request,
        exc: StarletteHTTPException,
    ) -> JSONResponse:
        message = exc.detail if isinstance(exc.detail, str) else "Request failed."
        return JSONResponse(
            status_code=exc.status_code,
            content=_error_payload(_http_error_code(exc.status_code), message),
            headers=exc.headers,
        )

    @app.exception_handler(RequestValidationError)
    async def handle_validation_exception(
        _request: Request,
        exc: RequestValidationError,
    ) -> JSONResponse:
        safe_details = [
            {
                "loc": list(err.get("loc", ())),
                "msg": str(err.get("msg", "Invalid value")),
                "type": str(err.get("type", "value_error")),
            }
            for err in exc.errors()
        ]
        return JSONResponse(
            status_code=422,
            content=_error_payload(
                "validation_error",
                "Request validation failed.",
                details=safe_details,
            ),
        )

    @app.exception_handler(Exception)
    async def handle_unexpected_exception(
        request: Request,
        exc: Exception,
    ) -> JSONResponse:
        logger.exception("Unhandled error while handling %s %s", request.method, request.url.path)
        return JSONResponse(
            status_code=500,
            content=_error_payload(
                "internal_server_error",
                "An unexpected internal server error occurred.",
            ),
        )


def create_app(settings: Settings | None = None) -> FastAPI:
    """Create and configure the BriefReady FastAPI application."""
    app_settings = settings or get_settings()

    application = FastAPI(
        title=app_settings.app_name,
        description=app_settings.app_description,
        version=app_settings.app_version,
        docs_url="/docs",
        redoc_url="/redoc",
        openapi_url="/openapi.json",
    )
    application.state.settings = app_settings
    application.state.analysis_orchestrator = AnalysisOrchestrator(settings=app_settings)

    application.add_middleware(CORSMiddleware, **app_settings.cors_middleware_kwargs)
    _register_exception_handlers(application)
    application.include_router(health_router)
    application.include_router(analysis_router)

    return application


app = create_app()
