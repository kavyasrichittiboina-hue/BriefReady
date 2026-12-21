"""Offline API tests for the Phase 9 complete analysis pipeline."""

from __future__ import annotations

import json

import httpx
import pytest
from fastapi.testclient import TestClient

from app.config import Settings
from app.main import create_app
from app.schemas.analysis import AnalysisResponse
from app.schemas.findings import GapDetectionResult
from app.schemas.requirement import (
    ExtractedRequirement,
    RequirementCategory,
    RequirementClassification,
    RequirementExtractionResult,
)
from app.services.brief_generator import BriefGenerator
from app.services.evidence_validator import EvidenceValidator
from app.services.gap_detector import GapDetector
from app.services.gemini_client import GeminiClient
from app.services.orchestrator import AnalysisOrchestrator
from app.services.question_generator import QuestionGenerator


def _gemini_content(payload: dict) -> httpx.Response:
    return httpx.Response(
        200,
        json={
            "candidates": [
                {
                    "finishReason": "STOP",
                    "content": {"parts": [{"text": json.dumps(payload)}]},
                }
            ]
        },
    )


def _mock_client(handler) -> GeminiClient:
    transport = httpx.MockTransport(handler)
    http_client = httpx.AsyncClient(transport=transport)
    return GeminiClient(
        api_key="test-secret-key",
        model="test-model",
        timeout=1,
        max_retries=1,
        http_client=http_client,
    )


def _valid_extraction(text: str) -> dict:
    if "export PDF invoices" not in text:
        return {
            "requirements": [],
            "insufficient_input": True,
            "extraction_note": "No actionable requirements were found.",
        }
    return {
        "requirements": [
            {
                "id": "REQ-001",
                "description": "Export PDF invoices.",
                "category": "functional",
                "evidence_quote": "export PDF invoices",
                "notes": None,
            }
        ],
        "insufficient_input": False,
        "extraction_note": None,
    }


def test_valid_analysis_request_runs_complete_pipeline(test_settings: Settings) -> None:
    text = "Customers can export PDF invoices."

    async def handler(request: httpx.Request) -> httpx.Response:
        assert "export PDF invoices" in str(request.content)
        return _gemini_content(_valid_extraction(text))

    app = create_app(settings=test_settings)
    app.state.analysis_orchestrator = AnalysisOrchestrator(
        gemini_client=_mock_client(handler),
        settings=test_settings,
    )
    with TestClient(app) as client:
        response = client.post("/api/v1/analyze", json={"original_request": text})

    assert response.status_code == 200
    body = response.json()
    assert body["original_request"] == text
    assert body["extracted_requirements"][0]["id"] == "REQ-001"
    assert body["evidence_validation"]["confirmed_count"] >= 1
    assert body["project_brief"]["original_request"] == text
    assert body["readiness_status"] in {"ready", "partially_ready", "not_ready"}
    AnalysisResponse.model_validate(body)


def test_empty_and_whitespace_input_are_rejected(client: TestClient) -> None:
    for payload in ({}, {"original_request": ""}, {"original_request": " \t\n "}):
        response = client.post("/api/v1/analyze", json=payload)
        assert response.status_code == 422
        assert response.json()["error"]["code"] == "validation_error"


def test_oversized_input_is_rejected(client: TestClient) -> None:
    response = client.post(
        "/api/v1/analyze",
        json={"original_request": "x" * 20_001},
    )
    assert response.status_code == 422


@pytest.mark.parametrize(
    ("status_code", "expected_status", "expected_code"),
    [
        (401, 502, "gemini_authentication_error"),
        (429, 429, "gemini_rate_limited"),
        (500, 502, "gemini_server_error"),
    ],
)
def test_gemini_http_failures_map_to_api_errors(
    test_settings: Settings,
    status_code: int,
    expected_status: int,
    expected_code: str,
) -> None:
    async def handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(
            status_code,
            json={"error": {"message": "test-secret-key must be redacted"}},
        )

    app = create_app(settings=test_settings)
    app.state.analysis_orchestrator = AnalysisOrchestrator(
        gemini_client=_mock_client(handler),
        settings=test_settings,
    )
    with TestClient(app) as client:
        response = client.post(
            "/api/v1/analyze",
            json={"original_request": "Build a portal."},
        )

    assert response.status_code == expected_status
    assert response.json()["error"]["code"] == expected_code
    assert "test-secret-key" not in response.text


def test_gemini_timeout_maps_to_gateway_timeout(test_settings: Settings) -> None:
    async def handler(request: httpx.Request) -> httpx.Response:
        raise httpx.TimeoutException("timeout")

    app = create_app(settings=test_settings)
    app.state.analysis_orchestrator = AnalysisOrchestrator(
        gemini_client=_mock_client(handler),
        settings=test_settings,
    )
    with TestClient(app) as client:
        response = client.post(
            "/api/v1/analyze",
            json={"original_request": "Build a portal."},
        )

    assert response.status_code == 504
    assert response.json()["error"]["code"] == "gemini_timeout"


def test_malformed_extraction_response_returns_bad_gateway(test_settings: Settings) -> None:
    async def handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(
            200,
            json={"candidates": [{"content": {"parts": [{"text": "{not valid json"}]}}]},
        )

    app = create_app(settings=test_settings)
    app.state.analysis_orchestrator = AnalysisOrchestrator(
        gemini_client=_mock_client(handler),
        settings=test_settings,
    )
    with TestClient(app) as client:
        response = client.post(
            "/api/v1/analyze",
            json={"original_request": "Build a portal."},
        )

    assert response.status_code == 502
    assert response.json()["error"]["code"] == "gemini_malformed_response"


def test_missing_api_key_returns_service_unavailable(client: TestClient) -> None:
    response = client.post(
        "/api/v1/analyze",
        json={"original_request": "Build a secure web portal."},
    )
    assert response.status_code == 503
    assert response.json()["error"]["code"] == "gemini_configuration_error"


def test_evidence_clarification_and_brief_are_integrated(test_settings: Settings) -> None:
    text = "The portal needs a fast search."
    extraction = RequirementExtractionResult(
        original_request=text,
        requirements=[
            ExtractedRequirement(
                id="REQ-001",
                description="Provide fast search.",
                category=RequirementCategory.NON_FUNCTIONAL,
                evidence_quote="fast search",
            )
        ],
    )
    evidence = EvidenceValidator().validate_extraction_result(extraction)
    gap = GapDetector().detect(text, extraction.requirements)
    questions = QuestionGenerator().generate(
        original_request=text,
        extraction_result=extraction,
        evidence_validation=evidence,
        gap_detection=gap,
    )
    brief = BriefGenerator().generate(
        original_request=text,
        extraction_result=extraction,
        evidence_result=evidence,
        gap_result=gap,
        question_result=questions,
    )
    assert evidence.unclear_count >= 1
    assert gap.vague_findings
    assert questions.questions
    assert brief.original_request == text


def test_response_serialization_contains_all_sections(test_settings: Settings) -> None:
    text = "Customers can export PDF invoices."
    extraction = RequirementExtractionResult(
        original_request=text,
        requirements=[
            ExtractedRequirement(
                id="REQ-001",
                description="Allow customers to export PDF invoices.",
                category=RequirementCategory.FUNCTIONAL,
                evidence_quote="export PDF invoices",
            )
        ],
    )
    evidence = EvidenceValidator().validate_extraction_result(extraction)
    gap = GapDetector().detect(text, extraction.requirements)
    questions = QuestionGenerator().generate(
        original_request=text,
        evidence_validation=evidence,
        gap_detection=gap,
    )
    brief = BriefGenerator().generate(
        original_request=text,
        evidence_result=evidence,
        gap_result=gap,
        question_result=questions,
    )
    response = AnalysisResponse(
        original_request=text,
        extraction=extraction,
        extracted_requirements=extraction.requirements,
        evidence_validation=evidence,
        confirmed_requirements=[
            item for item in evidence.validated_requirements
            if item.classification == RequirementClassification.CONFIRMED
        ],
        unclear_requirements=[
            item for item in evidence.validated_requirements
            if item.classification == RequirementClassification.UNCLEAR
        ],
        vague_wording=gap.vague_findings,
        missing_information=gap.missing_decisions,
        clarification_questions=questions.questions,
        project_brief=brief,
        readiness_status=brief.readiness.level,
    )
    serialized = response.model_dump(mode="json")
    assert {
        "original_request",
        "extracted_requirements",
        "evidence_validation",
        "confirmed_requirements",
        "unclear_requirements",
        "vague_wording",
        "missing_information",
        "clarification_questions",
        "project_brief",
        "readiness_status",
    }.issubset(serialized)


def test_health_endpoint_regression(client: TestClient) -> None:
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "healthy", "service": "BriefReady API"}


def test_openapi_documents_analyze_endpoint(client: TestClient) -> None:
    response = client.get("/openapi.json")
    assert response.status_code == 200
    assert "/api/v1/analyze" in response.json()["paths"]