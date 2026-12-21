"""Tests for BriefReady Phase 2 FastAPI foundation."""

import pytest
from fastapi import FastAPI, HTTPException
from fastapi.testclient import TestClient
from pydantic import ValidationError

from app.config import Settings, get_settings
from app.main import app, create_app


def test_app_initialization() -> None:
    """Application metadata and docs routes are configured properly."""
    assert isinstance(app, FastAPI)
    assert app.title == "BriefReady"
    assert app.description
    assert app.version == "0.1.0"
    assert app.docs_url == "/docs"
    assert app.redoc_url == "/redoc"
    assert app.openapi_url == "/openapi.json"


def test_health_endpoint_returns_expected_payload(client: TestClient) -> None:
    """GET /health returns HTTP 200 and the expected JSON response."""
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "healthy", "service": "BriefReady API"}


def test_openapi_and_docs_endpoints(client: TestClient) -> None:
    """Built-in FastAPI documentation endpoints load cleanly."""
    openapi_response = client.get("/openapi.json")
    assert openapi_response.status_code == 200
    schema = openapi_response.json()
    assert schema["info"]["title"] == "BriefReady"
    assert "/health" in schema["paths"]

    docs_response = client.get("/docs")
    assert docs_response.status_code == 200

    redoc_response = client.get("/redoc")
    assert redoc_response.status_code == 200


def test_cors_allows_configured_origin_and_blocks_unknown_origin(client: TestClient) -> None:
    """CORS permits configured Vite origin and omits header for unapproved origins."""
    allowed_origin = "http://localhost:5173"
    preflight = client.options(
        "/health",
        headers={
            "Origin": allowed_origin,
            "Access-Control-Request-Method": "GET",
        },
    )
    assert preflight.status_code == 200
    assert preflight.headers.get("access-control-allow-origin") == allowed_origin
    assert preflight.headers.get("access-control-allow-credentials") == "true"

    disallowed_response = client.get(
        "/health",
        headers={"Origin": "https://untrusted.example.com"},
    )
    assert disallowed_response.status_code == 200
    assert "access-control-allow-origin" not in disallowed_response.headers


def test_cors_origins_configurable_via_env(monkeypatch: pytest.MonkeyPatch) -> None:
    """CORS_ORIGINS environment variable configures allowed origins."""
    monkeypatch.setenv(
        "CORS_ORIGINS",
        "http://localhost:5173, https://briefready.vercel.app/",
    )
    settings = get_settings()
    assert settings.cors_origins == [
        "http://localhost:5173",
        "https://briefready.vercel.app",
    ]


def test_deployed_vercel_origin_is_permitted_by_default(test_settings: Settings) -> None:
    isolated_app = create_app(
        settings=test_settings.model_copy(
            update={
                "cors_origins": [
                    "http://localhost:5173",
                    "https://brief-ready-seven-kappa.vercel.app",
                ]
            }
        )
    )
    with TestClient(isolated_app) as test_client:
        preflight = test_client.options(
            "/api/v1/analyze",
            headers={
                "Origin": "https://brief-ready-seven-kappa.vercel.app",
                "Access-Control-Request-Method": "POST",
            },
        )
    assert preflight.status_code == 200
    assert (
        preflight.headers.get("access-control-allow-origin")
        == "https://brief-ready-seven-kappa.vercel.app"
    )


def test_cors_rejects_wildcard_origin() -> None:
    """Wildcard '*' origin is rejected to avoid unsafe credentials configuration."""
    with pytest.raises(ValidationError):
        Settings(cors_origins=["*"])


def test_not_found_returns_consistent_json_error(client: TestClient) -> None:
    """Unknown routes return consistent JSON 404 errors."""
    response = client.get("/does-not-exist")

    assert response.status_code == 404
    body = response.json()
    assert body["error"]["code"] == "not_found"
    assert isinstance(body["error"]["message"], str)


def test_http_exception_preserves_status_and_headers(test_settings: Settings) -> None:
    """Standard HTTPException status, headers, and detail are preserved in JSON."""
    isolated_app = create_app(settings=test_settings)

    @isolated_app.get("/_test/http-error")
    def trigger_http_error() -> None:
        raise HTTPException(
            status_code=400,
            detail="Invalid request state.",
            headers={"X-Custom-Error": "bad-state"},
        )

    with TestClient(isolated_app) as test_client:
        response = test_client.get("/_test/http-error")

    assert response.status_code == 400
    assert response.headers.get("x-custom-error") == "bad-state"
    assert response.json() == {
        "error": {
            "code": "bad_request",
            "message": "Invalid request state.",
        }
    }


def test_validation_error_returns_consistent_json(test_settings: Settings) -> None:
    """Request validation failures return structured JSON 422 responses."""
    isolated_app = create_app(settings=test_settings)

    @isolated_app.get("/_test/validate")
    def trigger_validation(count: int) -> dict[str, int]:
        return {"count": count}

    with TestClient(isolated_app) as test_client:
        response = test_client.get("/_test/validate?count=not-a-number")

    assert response.status_code == 422
    body = response.json()
    assert body["error"]["code"] == "validation_error"
    assert body["error"]["message"] == "Request validation failed."
    assert len(body["error"]["details"]) == 1


def test_unexpected_exception_is_handled_safely(test_settings: Settings) -> None:
    """Unhandled exceptions return generic JSON 500 without leaking internals."""
    isolated_app = create_app(settings=test_settings)

    @isolated_app.get("/_test/boom")
    def trigger_boom() -> None:
        raise RuntimeError("sensitive internal detail")

    with TestClient(isolated_app, raise_server_exceptions=False) as test_client:
        response = test_client.get("/_test/boom")

    assert response.status_code == 500
    assert response.json() == {
        "error": {
            "code": "internal_server_error",
            "message": "An unexpected internal server error occurred.",
        }
    }
    assert "sensitive internal detail" not in response.text
    assert "Traceback" not in response.text
