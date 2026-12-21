"""Deterministic offline tests for BriefReady Phase 6 gap detection."""

from __future__ import annotations

from app.schemas.findings import (
    DetectionResult,
    GapDetectionResult,
    MissingInformationCategory,
    MissingInformationFinding,
    VagueWordingFinding,
)
from app.schemas.requirement import ExtractedRequirement, RequirementCategory
from app.services.gap_detector import GapDetector
from app.services.vague_detector import VagueDetector


def test_common_vague_phrases_are_detected() -> None:
    text = "Build a modern design with a fast, secure system and a seamless experience."
    result = VagueDetector().detect(text)
    phrases = {item.source_phrase.casefold() for item in result.vague_findings}
    assert {"modern design", "fast", "secure system", "seamless experience"} <= phrases


def test_exact_source_phrase_and_case_are_preserved() -> None:
    text = "Please create an Attractive UI with Easy to Use controls."
    result = VagueDetector().detect(text)
    phrases = [item.source_phrase for item in result.vague_findings]
    assert "Attractive UI" in phrases
    assert "Easy to Use" in phrases
    assert all(text[item.start_offset:item.end_offset] == item.source_phrase for item in result.vague_findings)


def test_vague_phrase_offsets_are_exact() -> None:
    text = "  Build a fast-loading product with good performance.  "
    result = VagueDetector().detect(text)
    for item in result.vague_findings:
        assert item.start_offset is not None
        assert item.end_offset is not None
        assert text[item.start_offset:item.end_offset] == item.source_phrase


def test_missing_source_phrase_has_null_offsets() -> None:
    result = GapDetector().detect("Build a booking application.")
    finding = next(
        (item for item in result.missing_decisions
         if item.category == MissingInformationCategory.TARGET_USERS),
        None,
    )
    assert finding is not None
    assert finding.start_offset is None or finding.source_phrase is not None
    assert finding.end_offset is None or finding.source_phrase is not None


def test_relevant_missing_decisions_are_contextual() -> None:
    result = GapDetector().detect(
        "Create a customer portal for fast invoice downloads with Stripe checkout."
    )
    categories = {item.category for item in result.missing_decisions}
    assert MissingInformationCategory.PERFORMANCE in categories
    assert MissingInformationCategory.PAYMENT_GATEWAY not in categories
    assert MissingInformationCategory.TARGET_USERS not in categories


def test_explicit_information_is_not_reported_as_missing() -> None:
    text = (
        "Build a responsive web app for café owners. "
        "Use OAuth login and PostgreSQL storage. "
        "Integrate with Stripe. Deliver in 6 weeks with a $50,000 budget."
    )
    result = GapDetector().detect(text)
    categories = {item.category for item in result.missing_decisions}
    assert MissingInformationCategory.TARGET_USERS not in categories
    assert MissingInformationCategory.AUTHENTICATION not in categories
    assert MissingInformationCategory.DATA_STORAGE not in categories
    assert MissingInformationCategory.PAYMENT_GATEWAY not in categories
    assert MissingInformationCategory.DELIVERY_TIMELINE not in categories
    assert MissingInformationCategory.BUDGET not in categories


def test_different_project_contexts_are_supported() -> None:
    ecommerce = GapDetector().detect("Build an ecommerce checkout with credit card payments.")
    education = GapDetector().detect("Create a learning portal for students.")
    assert MissingInformationCategory.PAYMENT_GATEWAY in {
        item.category for item in ecommerce.missing_decisions
    }
    assert MissingInformationCategory.TARGET_USERS not in {
        item.category for item in education.missing_decisions
    }


def test_duplicate_vague_findings_are_suppressed() -> None:
    text = "Make it modern and modern. Modern design is desired."
    result = VagueDetector().detect(text)
    unique = {(item.source_phrase.casefold(), item.start_offset, item.end_offset) for item in result.vague_findings}
    assert len(unique) == len(result.vague_findings)
    assert len({item.source_phrase.casefold() for item in result.vague_findings}) >= 1


def test_empty_request_has_no_findings() -> None:
    result = GapDetector().detect("")
    assert result.vague_findings == []
    assert result.missing_decisions == []


def test_whitespace_only_request_has_no_findings() -> None:
    result = GapDetector().detect(" \t\n ")
    assert result.vague_findings == []
    assert result.missing_decisions == []


def test_unicode_punctuation_does_not_change_source_text() -> None:
    text = "Café owners want a secure—yet fast! interface."
    result = GapDetector().detect(text)
    for item in result.vague_findings:
        assert text[item.start_offset:item.end_offset] == item.source_phrase


def test_no_fabricated_vague_evidence() -> None:
    text = "Build a booking system in Python."
    result = VagueDetector().detect(text)
    assert all(item.source_phrase in text for item in result.vague_findings)
    assert all(item.start_offset is None or item.source_phrase == text[item.start_offset:item.end_offset]
               for item in result.vague_findings)


def test_missing_decisions_are_separated_from_requirements() -> None:
    text = "Allow users to export PDF invoices."
    requirement = ExtractedRequirement(
        id="REQ-001",
        description="Allow users to export PDF invoices.",
        category=RequirementCategory.FUNCTIONAL,
        evidence_quote="export PDF invoices",
    )
    result = GapDetector().detect(text, [requirement])
    assert all(isinstance(item, MissingInformationFinding) for item in result.missing_decisions)
    assert not hasattr(result, "validated_requirements")


def test_repeated_execution_is_deterministic() -> None:
    text = "Build a scalable platform with a high quality, user-friendly interface."
    first = GapDetector().detect(text).model_dump()
    second = GapDetector().detect(text).model_dump()
    assert first == second


def test_phase5_missing_decision_interface_remains_compatible() -> None:
    from app.schemas.requirement import MissingDecision

    decision = MissingDecision(
        id="MD-001",
        description="Specify the target audience.",
        reason="It affects planning.",
    )
    assert decision.id == "MD-001"
    assert decision.category == "other"
    assert decision.start_offset is None
    assert decision.end_offset is None


def test_result_schema_compatibility_names() -> None:
    result = GapDetector().detect("  ")
    assert isinstance(result, GapDetectionResult)
    assert isinstance(result, DetectionResult)


def test_overlapping_compound_phrases_keep_only_longest() -> None:
    text = "Use modern design and fast loading on a secure system."
    result = VagueDetector().detect(text)
    spans = {(item.source_phrase.casefold(), item.start_offset, item.end_offset) for item in result.vague_findings}

    assert ("modern design", text.index("modern design"), text.index("modern design") + len("modern design")) in spans
    assert ("fast loading", text.index("fast loading"), text.index("fast loading") + len("fast loading")) in spans
    assert ("secure system", text.index("secure system"), text.index("secure system") + len("secure system")) in spans
    assert not {"modern", "fast", "secure"} & {item.source_phrase.casefold() for item in result.vague_findings}


def test_separate_vague_occurrences_are_preserved() -> None:
    text = "Fast loading is needed; make the separate fast operation fast too."
    result = VagueDetector().detect(text)
    fast_loading = [item for item in result.vague_findings if item.source_phrase.casefold() == "fast loading"]
    fast = [item for item in result.vague_findings if item.source_phrase.casefold() == "fast"]
    assert len(fast_loading) == 1
    assert len(fast) >= 2


def test_generic_application_does_not_add_unrelated_budget_or_timeline_gaps() -> None:
    result = GapDetector().detect("Build a booking application.")
    categories = {item.category for item in result.missing_decisions}
    assert MissingInformationCategory.BUDGET not in categories
    assert MissingInformationCategory.DELIVERY_TIMELINE not in categories
    assert MissingInformationCategory.PAYMENT_GATEWAY not in categories
    assert not any(item.source_phrase is not None and item.start_offset is None for item in result.missing_decisions)


def test_for_clause_alone_is_not_treated_as_a_confirmed_audience() -> None:
    result = GapDetector().detect("Create a portal for invoice downloads.")
    assert MissingInformationCategory.TARGET_USERS in {
        item.category for item in result.missing_decisions
    }


def test_invalid_offset_pairs_are_rejected_by_schema() -> None:
    from pydantic import ValidationError

    try:
        MissingInformationFinding(
            id="MISSING-TEST",
            category=MissingInformationCategory.PERFORMANCE,
            description="Missing performance target.",
            reason="No measurable target was provided.",
            clarification_question="What target applies?",
            source_phrase="fast",
            start_offset=None,
            end_offset=4,
        )
    except ValidationError:
        pass
    else:
        raise AssertionError("Expected invalid offset pair to fail schema validation")
