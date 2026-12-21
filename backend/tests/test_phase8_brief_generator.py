"""Offline deterministic tests for BriefReady Phase 8 structured briefs."""

from __future__ import annotations

from app.schemas.brief import ProjectBrief, ReadinessLevel
from app.schemas.findings import (
    ClarificationPriority,
    ClarificationQuestion,
    GapDetectionResult,
    MissingInformationCategory,
    MissingInformationFinding,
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
from app.services.brief_generator import BriefGenerator
from app.services.gap_detector import GapDetector


def _evidence(text: str, *, confirmed: bool = True) -> EvidenceValidationResult:
    source = "export PDF invoices"
    start = text.find(source)
    exact = start >= 0
    classification = (
        RequirementClassification.CONFIRMED
        if confirmed and exact
        else RequirementClassification.UNCLEAR
    )
    end = start + len(source) if exact else None
    return EvidenceValidationResult(
        original_request=text,
        validated_requirements=[
            ValidatedRequirement(
                id="REQ-001",
                description="Allow customers to export PDF invoices.",
                category=RequirementCategory.FUNCTIONAL,
                classification=classification,
                classification_reason="Test classification.",
                evidence=EvidenceVerification(
                    is_exact_match=exact,
                    match_status="matched" if exact else "not_found",
                    source_quote=source if exact else None,
                    start_offset=start if exact else None,
                    end_offset=end,
                    reason="Test evidence.",
                ),
            )
        ],
    )


def test_correct_project_brief_generation() -> None:
    text = "Customers can export PDF invoices."
    brief = BriefGenerator().generate(original_request=text, evidence_validation=_evidence(text))
    assert isinstance(brief, ProjectBrief)
    assert brief.project_title
    assert brief.original_request == text
    assert brief.project_summary


def test_original_request_is_preserved_exactly() -> None:
    text = "  Café customers can export PDF invoices.\n"
    brief = BriefGenerator().generate(original_request=text)
    assert brief.original_request == text


def test_confirmed_requirement_included_with_traceability() -> None:
    text = "Customers can export PDF invoices."
    brief = BriefGenerator().generate(evidence_validation=_evidence(text))
    requirement = brief.confirmed_requirements[0]
    assert requirement.id == "REQ-001"
    assert requirement.source_phrase == "export PDF invoices"
    assert text[requirement.start_offset:requirement.end_offset] == requirement.source_phrase


def test_unclear_requirement_separated_from_confirmed() -> None:
    text = "The portal should provide fast search."
    evidence = _evidence(text, confirmed=False)
    brief = BriefGenerator().generate(evidence_validation=evidence)
    assert brief.confirmed_requirements == []
    assert len(brief.unclear_requirements) == 1


def test_missing_information_remains_separate() -> None:
    gap = GapDetectionResult(
        original_request="Build an application.",
        missing_decisions=[
            MissingInformationFinding(
                id="M1",
                category=MissingInformationCategory.TARGET_USERS,
                description="Audience not specified.",
                reason="Planning needs the audience.",
                clarification_question="Who will use it?",
            )
        ],
    )
    brief = BriefGenerator().generate(gap_detection=gap)
    assert len(brief.missing_information) == 1
    assert brief.missing_information[0].category == "target_users"
    assert brief.confirmed_requirements == []


def test_vague_wording_is_included() -> None:
    text = "Create a modern design."
    gap = GapDetector().detect(text)
    brief = BriefGenerator().generate(gap_detection=gap)
    assert brief.vague_wording
    assert brief.vague_wording[0].source_phrase in text


def test_clarification_questions_integrate_and_keep_priority() -> None:
    gap = GapDetector().detect("Build a fast website.")
    brief = BriefGenerator().generate(gap_detection=gap)
    assert brief.clarification_questions
    assert {item.priority.value for item in brief.clarification_questions} <= {"HIGH", "MEDIUM", "LOW"}


def test_deliverables_come_only_from_confirmed_requirements() -> None:
    text = "Customers can export PDF invoices."
    brief = BriefGenerator().generate(evidence_validation=_evidence(text))
    assert brief.deliverables
    assert all(item.id == "REQ-001" for item in brief.deliverables)


def test_no_fabricated_requirements() -> None:
    brief = BriefGenerator().generate(original_request="Build something.")
    assert brief.confirmed_requirements == []
    assert brief.deliverables == []


def test_no_fabricated_evidence() -> None:
    text = "Build a portal."
    brief = BriefGenerator().generate(original_request=text)
    assert all(item.source_phrase in text for item in brief.confirmed_requirements)


def test_empty_and_minimal_input_handling() -> None:
    empty = BriefGenerator().generate(original_request="")
    minimal = BriefGenerator().generate(original_request="Build.")
    assert empty.original_request == ""
    assert empty.readiness.level == ReadinessLevel.NOT_READY
    assert minimal.original_request == "Build."


def test_missing_optional_input_handling() -> None:
    brief = BriefGenerator().generate()
    assert brief.project_title == "Untitled Project"
    assert brief.readiness.level == ReadinessLevel.NOT_READY
    assert brief.confirmed_requirements == []


def test_readiness_is_not_ready_when_critical_gap_exists() -> None:
    gap = GapDetector().detect("Build an application.")
    brief = BriefGenerator().generate(gap_detection=gap)
    assert brief.readiness.level == ReadinessLevel.NOT_READY


def test_confirmed_only_request_is_ready() -> None:
    text = "Customers can export PDF invoices."
    brief = BriefGenerator().generate(
        evidence_validation=_evidence(text),
        gap_detection=GapDetectionResult(original_request=text),
    )
    assert brief.readiness.level == ReadinessLevel.READY


def test_deterministic_repeated_execution() -> None:
    text = "Build a secure system for customers."
    gap = GapDetector().detect(text)
    evidence = _evidence(text)
    first = BriefGenerator().generate(evidence_validation=evidence, gap_detection=gap).model_dump()
    second = BriefGenerator().generate(evidence_validation=evidence, gap_detection=gap).model_dump()
    assert first == second


def test_phase3_to_phase7_compatibility() -> None:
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
    evidence = _evidence(text)
    gap = GapDetector().detect(text)
    brief = BriefGenerator().generate(
        original_request=text,
        extraction_result=extraction,
        evidence_result=evidence,
        gap_result=gap,
    )
    assert brief.confirmed_requirements
    assert brief.original_request == text


def test_pydantic_serialization() -> None:
    brief = BriefGenerator().generate(original_request="Build a portal.")
    serialized = brief.model_dump(mode="json")
    assert serialized["original_request"] == "Build a portal."
    assert serialized["readiness"]["level"] == "not_ready"


def test_duplicate_information_is_not_repeated() -> None:
    text = "Customers can export PDF invoices."
    evidence = _evidence(text)
    brief = BriefGenerator().generate(evidence_validation=evidence)
    descriptions = [item.description.casefold() for item in brief.confirmed_requirements]
    assert len(descriptions) == len(set(descriptions))
    assert len(brief.deliverables) == len({
        (item.id, item.description.casefold()) for item in brief.deliverables
    })


def test_target_users_not_fabricated_for_generic_request() -> None:
    brief = BriefGenerator().generate(original_request="Build an application.")
    assert brief.target_users == []
    assert brief.target_users_status == "Not specified"


def test_explicit_original_request_wins_over_conflicting_phase_result() -> None:
    explicit = "  Customers can export PDF invoices.\n"
    conflicting = _evidence("A different source request.")
    conflicting.original_request = "A different source request."
    brief = BriefGenerator().generate(
        original_request=explicit,
        evidence_validation=conflicting,
    )
    assert brief.original_request == explicit


def test_extraction_only_quote_is_unclear_not_confirmed() -> None:
    text = "Customers can export PDF invoices."
    extraction = RequirementExtractionResult(
        original_request=text,
        requirements=[
            ExtractedRequirement(
                id="REQ-EXTRACT",
                description="Allow customers to export PDF invoices.",
                category=RequirementCategory.FUNCTIONAL,
                evidence_quote="export PDF invoices",
            )
        ],
    )
    brief = BriefGenerator().generate(extraction_result=extraction)
    assert brief.confirmed_requirements == []
    assert len(brief.unclear_requirements) == 1
    assert brief.unclear_requirements[0].source_phrase == "export PDF invoices"


def test_unsupported_confirmed_evidence_offsets_are_not_trusted() -> None:
    text = "Customers can export PDF invoices."
    evidence = _evidence(text)
    evidence.validated_requirements[0].evidence.start_offset = 999
    evidence.validated_requirements[0].evidence.end_offset = 1008
    brief = BriefGenerator().generate(evidence_validation=evidence)
    assert brief.confirmed_requirements == []
    assert len(brief.unclear_requirements) == 1


def test_fabricated_question_source_is_removed() -> None:
    text = "Build a portal."
    question = ClarificationQuestion(
        id="Q-1",
        question="What should the portal support?",
        priority=ClarificationPriority.HIGH,
        category="unclear_requirement",
        reason="Details are missing.",
        source_phrase="not in the request",
        start_offset=0,
        end_offset=17,
    )
    brief = BriefGenerator().generate(
        original_request=text,
        clarification_questions=[question],
    )
    assert brief.clarification_questions
    assert brief.clarification_questions[0].source_phrase is None
    assert brief.clarification_questions[0].start_offset is None
    assert brief.clarification_questions[0].end_offset is None


def test_constraint_requirement_is_not_inferred_as_deliverable() -> None:
    text = "The system must not use external vendors."
    quote = "must not use external vendors"
    start = text.index(quote)
    evidence = EvidenceValidationResult(
        original_request=text,
        validated_requirements=[
            ValidatedRequirement(
                id="REQ-CONSTRAINT",
                description="Do not use external vendors.",
                category=RequirementCategory.CONSTRAINT,
                classification=RequirementClassification.CONFIRMED,
                classification_reason="Verified.",
                evidence=EvidenceVerification(
                    is_exact_match=True,
                    match_status="matched",
                    source_quote="must not use external vendors",
                    start_offset=start,
                    end_offset=start + len(quote),
                    reason="Verified.",
                ),
            )
        ],
    )
    brief = BriefGenerator().generate(evidence_validation=evidence)
    assert brief.confirmed_requirements
    assert brief.deliverables == []
