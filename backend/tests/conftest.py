"""Shared pytest fixtures for BriefReady backend tests."""

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from app.config import Settings
from app.main import create_app


@pytest.fixture
def test_settings() -> Settings:
    """Provide deterministic settings for offline API tests."""
    return Settings(
        app_env="testing",
        cors_origins=["http://localhost:5173"],
    )


@pytest.fixture
def test_app(test_settings: Settings) -> FastAPI:
    """Create an isolated FastAPI application instance per test."""
    return create_app(settings=test_settings)


@pytest.fixture
def client(test_app: FastAPI) -> TestClient:
    """Provide a synchronous HTTPX-backed TestClient."""
    with TestClient(test_app) as test_client:
        yield test_client
