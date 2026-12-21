"""Offline deterministic tests for BriefReady Phase 7 clarification orchestration."""

from __future__ import annotations

from app.schemas.findings import (
    GapDetectionResult,
    MissingInformationCategory,
    MissingInformationFinding,
    VagueFindingCategory,
    VagueWordingFinding,
)
from app.schemas.requirement import (
    EvidenceValidationResult,
    EvidenceVerification,
    ExtractedRequirement,
    RequirementCategory,
    RequirementClassification,
    RequirementExtractionResult,
    ValidatedRequirement,
)
from app.services.gap_detector import GapDetector
from app.services.question_generator import QuestionGenerator


def _unclear(
    original: str,
    *,
    req_id: str = "REQ-001",
    description: str = "Provide a fast search.",
    source: str | None = "fast",
) -> EvidenceValidationResult:
    start = original.find(source) if source else None
    end = start + len(source) if start is not None and source else None
    return EvidenceValidationResult(
        original_request=original,
        validated_requirements=[
            ValidatedRequirement(
                id=req_id,
                description=description,
                category=RequirementCategory.NON_FUNCTIONAL,
                classification=RequirementClassification.UNCLEAR,
                classification_reason="Ambiguous evidence.",
                evidence=EvidenceVerification(
                    is_exact_match=source is not None,
                    match_status="matched" if source else "not_found",
                    source_quote=source,
                    start_offset=start,
                    end_offset=end,
                    reason="Test evidence.",
                ),
            )
        ],
    )


def test_questions_from_unclear_requirements() -> None:
    evidence = _unclear("Build a fast search.")
    result = QuestionGenerator().generate(evidence_validation=evidence)
    assert len(result.questions) == 1
    assert "REQ-001" in result.questions[0].related_requirement_ids
    assert "fast" in result.questions[0].question.lower()


def test_questions_from_vague_wording_preserve_source() -> None:
    text = "Create a modern design."
    gap = GapDetector().detect(text)
    result = QuestionGenerator().generate(gap_result=gap)
    finding = next(q for q in result.questions if q.category == "vague_wording")
    assert finding.source_phrase == "modern design"
    assert text[finding.start_offset:finding.end_offset] == finding.source_phrase


def test_questions_from_missing_information_are_not_source_evidence() -> None:
    gap = GapDetectionResult(
        original_request="Build an application.",
        missing_decisions=[
            MissingInformationFinding(
                id="MISSING-001",
                category=MissingInformationCategory.TARGET_USERS,
                description="Audience not stated.",
                reason="Planning depends on users.",
                clarification_question="Who will use this application?",
            )
        ],
    )
    result = QuestionGenerator().generate(gap_result=gap)
    question = result.questions[0]
    assert question.missing_information is True
    assert question.source_phrase is None
    assert question.start_offset is None
    assert question.end_offset is None


def test_priority_levels_are_assigned_deterministically() -> None:
    gap = GapDetectionResult(
        original_request="Build an application with fast loading.",
        missing_decisions=[
            MissingInformationFinding(
                id="M1", category=MissingInformationCategory.TARGET_USERS,
                description="Audience missing.", reason="Affects scope.",
                clarification_question="Who will use it?",
            ),
            MissingInformationFinding(
                id="M2", category=MissingInformationCategory.PERFORMANCE,
                description="Performance missing.", reason="Affects quality.",
                clarification_question="What speed target applies?",
            ),
            MissingInformationFinding(
                id="M3", category=MissingInformationCategory.BUDGET,
                description="Budget missing.", reason="Can be decided later.",
                clarification_question="What is the budget?",
            ),
        ],
    )
    result = QuestionGenerator().generate(gap_result=gap)
    priorities = {q.category: q.priority.value for q in result.questions}
    assert priorities["target_users"] == "HIGH"
    assert priorities["performance"] == "MEDIUM"
    assert priorities["budget"] == "LOW"


def test_duplicate_questions_are_suppressed() -> None:
    duplicate = [
        VagueWordingFinding(
            id="V1", category=VagueFindingCategory.PERFORMANCE,
            source_phrase="fast", description="Fast is vague.",
            reason="No target.", clarification_question="What response time is required?",
            start_offset=0, end_offset=4,
        ),
        VagueWordingFinding(
            id="V2", category=VagueFindingCategory.PERFORMANCE,
            source_phrase="fast", description="Fast is vague.",
            reason="No target.", clarification_question="What response time is required?",
            start_offset=0, end_offset=4,
        ),
    ]
    result = QuestionGenerator().generate(original_request="fast", vague_findings=duplicate)
    assert len(result.questions) == 1
    assert set(result.questions[0].related_finding_ids) == {"V1", "V2"}


def test_multiple_findings_link_to_one_question() -> None:
    evidence = _unclear("Fast loading matters.", description="Fast loading matters", source="Fast")
    gap = GapDetectionResult(
        original_request="Fast loading matters.",
        vague_findings=[
            VagueWordingFinding(
                id="V1", category=VagueFindingCategory.PERFORMANCE,
                source_phrase="Fast", description="Fast is vague.",
                reason="No target.", clarification_question="What response time is required?",
                start_offset=0, end_offset=4,
            )
        ],
    )
    result = QuestionGenerator().generate(evidence_validation=evidence, gap_detection=gap)
    assert any("REQ-001" in q.related_requirement_ids for q in result.questions)
    assert any("V1" in q.related_finding_ids for q in result.questions)


def test_source_phrase_and_requirement_id_preserved() -> None:
    text = "The portal needs a fast search."
    evidence = _unclear(text, req_id="REQ-007", source="fast")
    result = QuestionGenerator().generate(evidence_validation=evidence)
    question = result.questions[0]
    assert question.source_phrase == "fast"
    assert question.start_offset == text.index("fast")
    assert question.end_offset == text.index("fast") + 4
    assert "REQ-007" in question.related_requirement_ids


def test_no_fabricated_source_evidence() -> None:
    evidence = _unclear("Build a portal.", source=None)
    result = QuestionGenerator().generate(evidence_validation=evidence)
    question = result.questions[0]
    assert question.source_phrase is None
    assert question.start_offset is None
    assert question.end_offset is None


def test_empty_input_has_no_questions() -> None:
    result = QuestionGenerator().generate(original_request="")
    assert result.questions == []
    assert result.high_count == result.medium_count == result.low_count == 0


def test_explicit_confirmed_requirement_is_not_questioned() -> None:
    text = "Export PDF invoices."
    evidence = EvidenceValidationResult(
        original_request=text,
        validated_requirements=[
            ValidatedRequirement(
                id="REQ-1", description="Export PDF invoices.",
                category=RequirementCategory.FUNCTIONAL,
                classification=RequirementClassification.CONFIRMED,
                classification_reason="Verified.",
                evidence=EvidenceVerification(
                    is_exact_match=True, match_status="matched",
                    source_quote="Export PDF invoices", start_offset=0, end_offset=20,
                    reason="Verified.",
                ),
            )
        ],
    )
    result = QuestionGenerator().generate(evidence_validation=evidence)
    assert result.questions == []


def test_deterministic_repeated_execution() -> None:
    evidence = _unclear("Build a fast search.")
    gap = GapDetector().detect("Build a fast search.")
    first = QuestionGenerator().generate(evidence_validation=evidence, gap_detection=gap).model_dump()
    second = QuestionGenerator().generate(evidence_validation=evidence, gap_detection=gap).model_dump()
    assert first == second


def test_phase5_and_phase6_compatibility() -> None:
    text = "Build a secure system for customers."
    gap = GapDetector().detect(text)
    evidence = _unclear(text, source="secure")
    result = QuestionGenerator().generate(
        evidence_validation=evidence,
        gap_detection=gap,
    )
    assert result.questions
    assert all(q.question.endswith("?") for q in result.questions)


def test_invalid_optional_fields_are_handled_safely() -> None:
    text = "Fast loading matters."
    invalid_finding = VagueWordingFinding(
        id="V-INVALID", category=VagueFindingCategory.PERFORMANCE,
        source_phrase="Fast", description="Vague.",
        reason="No target.", clarification_question="What is the target?",
        start_offset=999, end_offset=1004,
    )
    result = QuestionGenerator().generate(original_request=text, vague_findings=[invalid_finding])
    assert result.questions
    assert result.questions[0].source_phrase is None
    assert result.questions[0].start_offset is None


def test_questions_are_specific_and_actionable() -> None:
    gap = GapDetector().detect("Build a fast website.")
    result = QuestionGenerator().generate(gap_result=gap)
    for question in result.questions:
        assert len(question.question) >= 10
        assert question.question.endswith("?")
        assert question.reason.strip()


def test_actual_extraction_result_accepts_missing_evidence() -> None:
    extraction = RequirementExtractionResult(
        original_request="Build a portal.",
        requirements=[
            ExtractedRequirement(
                id="REQ-A",
                description="Support SSO login.",
                category=RequirementCategory.TECHNICAL,
                evidence_quote=None,
            )
        ],
    )
    result = QuestionGenerator().generate(extraction_result=extraction)
    assert len(result.questions) == 1
    assert "REQ-A" in result.questions[0].related_requirement_ids
    assert result.questions[0].source_phrase is None
    assert result.questions[0].priority.value == "HIGH"


def test_phase5_missing_decision_without_optional_question_is_ignored() -> None:
    from app.schemas.requirement import MissingDecision

    result = QuestionGenerator().generate(
        missing_decisions=[
            MissingDecision(
                id="MD-1",
                description="A vendor is missing.",
                reason="Planning needs it.",
                category="integrations",
            )
        ]
    )
    assert result.questions == []


def test_contextual_budget_and_timeline_can_be_high_priority() -> None:
    gap = GapDetectionResult(
        original_request="The fixed budget and hard deadline are mandatory.",
        missing_decisions=[
            MissingInformationFinding(
                id="B1", category=MissingInformationCategory.BUDGET,
                description="Budget missing.", reason="A fixed budget is mandatory.",
                clarification_question="What is the fixed budget?",
            ),
            MissingInformationFinding(
                id="T1", category=MissingInformationCategory.DELIVERY_TIMELINE,
                description="Deadline missing.", reason="A hard deadline is mandatory.",
                clarification_question="What is the hard deadline?",
            ),
        ],
    )
    result = QuestionGenerator().generate(gap_result=gap)
    priorities = {q.category: q.priority.value for q in result.questions}
    assert priorities["budget"] == "HIGH"
    assert priorities["delivery_timeline"] == "HIGH"


def test_distinct_missing_decisions_in_same_category_are_not_merged() -> None:
    gap = GapDetectionResult(
        original_request="Build a fast application.",
        missing_decisions=[
            MissingInformationFinding(
                id="P1", category=MissingInformationCategory.PERFORMANCE,
                description="Response target missing.", reason="Response time is unspecified.",
                clarification_question="What response time is required?",
            ),
            MissingInformationFinding(
                id="P2", category=MissingInformationCategory.PERFORMANCE,
                description="Concurrency target missing.", reason="User load is unspecified.",
                clarification_question="How many users must it support at the same time?",
            ),
        ],
    )
    result = QuestionGenerator().generate(gap_result=gap)
    assert len(result.questions) == 2
    assert {"P1", "P2"} == {
        finding_id
        for question in result.questions
        for finding_id in question.related_finding_ids
    }


def test_positional_actual_models_are_accepted() -> None:
    text = "Build a fast portal."
    extraction = RequirementExtractionResult(
        original_request=text,
        requirements=[
            ExtractedRequirement(
                id="REQ-P",
                description="Provide a fast portal.",
                category=RequirementCategory.NON_FUNCTIONAL,
                evidence_quote="fast portal",
            )
        ],
    )
    evidence = _unclear(text, req_id="REQ-P", source="fast")
    gap = GapDetector().detect(text)
    result = QuestionGenerator().generate(extraction, evidence, gap)
    assert result.original_request == text
    assert result.questions
