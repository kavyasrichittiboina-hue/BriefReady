"""Complete backend pipeline orchestration for BriefReady."""

from __future__ import annotations

from app.config import Settings
from app.schemas.analysis import AnalysisResponse
from app.schemas.request import ProjectRequest
from app.schemas.requirement import RequirementClassification
from app.services.brief_generator import BriefGenerator
from app.services.evidence_validator import EvidenceValidator
from app.services.gap_detector import GapDetector
from app.services.gemini_client import GeminiClient
from app.services.question_generator import QuestionGenerator
from app.services.requirement_extractor import RequirementExtractor
from app.services.vague_detector import VagueDetector


class AnalysisOrchestrator:
    """Run Phases 4-8 without duplicating phase business logic."""

    def __init__(
        self,
        *,
        gemini_client: GeminiClient | None = None,
        settings: Settings | None = None,
    ) -> None:
        self._gemini_client = gemini_client
        self._settings = settings
        self._extractor = (
            RequirementExtractor(gemini_client)
            if gemini_client is not None
            else RequirementExtractor(GeminiClient(settings=settings) if settings is not None else None)
        )
        self._evidence_validator = EvidenceValidator()
        self._vague_detector = VagueDetector()
        self._gap_detector = GapDetector(self._vague_detector)
        self._question_generator = QuestionGenerator()
        self._brief_generator = BriefGenerator()

    async def analyze(self, original_request: str) -> AnalysisResponse:
        if not isinstance(original_request, str):
            raise ValueError("original_request must be a string.")
        if not original_request.strip():
            raise ValueError("original_request must contain non-whitespace text.")

        request = ProjectRequest(raw_text=original_request)
        extraction = await self._extractor.extract(request)
        evidence = self._evidence_validator.validate_extraction_result(extraction)
        gap = self._gap_detector.detect(original_request, extraction.requirements)

        # Retain the optional Phase 5 missing decisions in validation output,
        # while the API missing-information list represents Phase 6 findings.
        questions = self._question_generator.generate(
            original_request=original_request,
            extraction_result=extraction,
            evidence_validation=evidence,
            gap_detection=gap,
        )
        brief = self._brief_generator.generate(
            original_request=original_request,
            extraction_result=extraction,
            evidence_result=evidence,
            gap_result=gap,
            question_result=questions,
        )

        confirmed = [
            item
            for item in evidence.validated_requirements
            if item.classification == RequirementClassification.CONFIRMED
        ]
        unclear = [
            item
            for item in evidence.validated_requirements
            if item.classification == RequirementClassification.UNCLEAR
        ]

        return AnalysisResponse(
            original_request=original_request,
            extraction=extraction,
            extracted_requirements=extraction.requirements,
            evidence_validation=evidence,
            confirmed_requirements=confirmed,
            unclear_requirements=unclear,
            vague_wording=gap.vague_findings,
            missing_information=gap.missing_decisions,
            clarification_questions=questions.questions,
            project_brief=brief,
            readiness_status=brief.readiness.level,
        )