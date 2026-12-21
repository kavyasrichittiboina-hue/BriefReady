"""Deterministic offline pytest suite for the Phase 5 Evidence Intelligence Engine."""

from __future__ import annotations

from app.schemas.requirement import (
    EvidenceIssueCode,
    ExtractedRequirement,
    MissingDecision,
    RequirementCategory,
    RequirementClassification,
    RequirementExtractionResult,
)
from app.services.evidence_validator import EvidenceValidator
from app.utils.text_matching import find_exact_occurrences, verify_exact_evidence


def _req(
    req_id: str,
    description: str,
    evidence_quote: str | None,
    *,
    category: RequirementCategory = RequirementCategory.FUNCTIONAL,
) -> ExtractedRequirement:
    return ExtractedRequirement(
        id=req_id,
        description=description,
        category=category,
        evidence_quote=evidence_quote,
    )


def test_valid_exact_evidence_and_offsets() -> None:
    """Exact match returns verified quote and accurate Python end-exclusive offsets."""
    original = "  Build a portal where customers can download PDF invoices.\n"
    quote = "customers can download PDF invoices"

    match = verify_exact_evidence(original, quote)
    assert match.matched is True
    assert match.status == "matched"
    assert match.occurrence_count == 1
    assert len(match.spans) == 1

    span = match.spans[0]
    assert original[span.start : span.end] == quote
    assert span.quote == quote
    assert span.occurrence_index == 0


def test_evidence_not_found_in_original_request() -> None:
    """Fabricated quote not present in source is rejected with no offsets."""
    original = "Build a customer billing portal."
    match = verify_exact_evidence(original, "support cryptocurrency checkout")

    assert match.matched is False
    assert match.status == "not_found"
    assert match.occurrence_count == 0
    assert match.spans == []

    result = EvidenceValidator().validate(
        original,
        [_req("REQ-001", "Support cryptocurrency checkout.", "support cryptocurrency checkout")],
    )
    item = result.validated_requirements[0]
    assert item.evidence.is_exact_match is False
    assert item.evidence.source_quote is None
    assert item.evidence.start_offset is None
    assert item.evidence.end_offset is None
    assert item.classification == RequirementClassification.UNCLEAR
    assert any(i.code == EvidenceIssueCode.QUOTE_NOT_FOUND for i in item.issues)


def test_paraphrased_evidence_rejected_as_exact() -> None:
    """Paraphrased wording is never accepted as exact verbatim evidence."""
    original = "Clients should be able to export monthly reports as PDF."
    paraphrase = "export reports monthly in PDF format"

    match = verify_exact_evidence(original, paraphrase)
    assert match.matched is False
    assert match.status == "not_found"
    assert match.spans == []


def test_changed_capitalization_rejected_as_exact() -> None:
    """Exact matching is case-sensitive and explains capitalization mismatch."""
    original = "Users can download PDF invoices."
    wrong_case = "users can download pdf invoices."

    match = verify_exact_evidence(original, wrong_case)
    assert match.matched is False
    assert match.status == "not_found"
    assert match.spans == []
    assert "capitalization" in match.reason.lower()


def test_repeated_evidence_occurrences_all_reported() -> None:
    """Repeated exact quotes report count and every exact character offset."""
    original = "Add email alerts for orders and email alerts for refunds."
    quote = "email alerts"

    spans = find_exact_occurrences(original, quote)
    assert len(spans) == 2
    assert original[spans[0].start : spans[0].end] == quote
    assert original[spans[1].start : spans[1].end] == quote
    assert spans[0].occurrence_index == 0
    assert spans[1].occurrence_index == 1
    assert spans[0].start < spans[1].start

    match = verify_exact_evidence(original, quote)
    assert match.matched is True
    assert match.occurrence_count == 2
    assert "2 occurrences" in match.reason


def test_empty_and_whitespace_only_evidence_rejected() -> None:
    """None, empty string, and whitespace-only quotes fail deterministically."""
    original = "Provide invoice search by date."

    empty_none = verify_exact_evidence(original, None)
    assert empty_none.matched is False
    assert empty_none.status == "empty"
    assert empty_none.spans == []

    empty_str = verify_exact_evidence(original, "")
    assert empty_str.matched is False
    assert empty_str.status == "empty"

    ws = verify_exact_evidence(original, "   \t\n ")
    assert ws.matched is False
    assert ws.status == "whitespace_only"
    assert ws.spans == []

    result = EvidenceValidator().validate(
        original,
        [
            _req("REQ-001", "Search invoices by date.", ""),
            _req("REQ-002", "Filter invoices.", "   \t  "),
        ],
    )
    assert result.invalid_evidence_count == 2
    assert result.unclear_count == 2
    assert any(
        i.code == EvidenceIssueCode.MISSING_EVIDENCE
        for i in result.validated_requirements[0].issues
    )
    assert any(
        i.code == EvidenceIssueCode.WHITESPACE_ONLY_EVIDENCE
        for i in result.validated_requirements[1].issues
    )


def test_unicode_and_special_characters_exact_offsets() -> None:
    """Unicode characters, accented letters, currency symbols, and emojis match accurately."""
    original = "Café owners want €50/month billing receipts — exportable via CSV ✅."
    quote = "€50/month billing receipts — exportable via CSV ✅"

    match = verify_exact_evidence(original, quote)
    assert match.matched is True
    span = match.spans[0]
    assert original[span.start : span.end] == quote

    # Smart apostrophe vs ASCII apostrophe must NOT match as exact evidence
    assert verify_exact_evidence("Client’s dashboard", "Client's dashboard").matched is False


def test_confirmed_requirement_with_sufficient_exact_evidence() -> None:
    """Faithful requirement backed by clear, exact, non-ambiguous quote is CONFIRMED."""
    original = "Build a web portal where customers can download PDF invoices."
    req = _req(
        "REQ-001",
        "Allow customers to download PDF invoices.",
        "customers can download PDF invoices",
    )

    result = EvidenceValidator().validate(original, [req])
    assert result.confirmed_count == 1
    assert result.unclear_count == 0
    assert result.invalid_evidence_count == 0

    item = result.validated_requirements[0]
    assert item.classification == RequirementClassification.CONFIRMED
    assert item.evidence.is_exact_match is True
    assert item.unsupported_assumptions == []
    assert item.issues == []


def test_unclear_requirement_with_incomplete_or_ambiguous_evidence() -> None:
    """Exact substring match alone never confirms fragmentary or ambiguous requirements."""
    original = "The portal needs a modern dashboard with fast search and login."
    validator = EvidenceValidator()

    result = validator.validate(
        original,
        [
            _req("REQ-001", "Provide a modern dashboard.", "modern dashboard"),
            _req("REQ-002", "Support login.", "login"),
        ],
    )

    assert result.confirmed_count == 0
    assert result.unclear_count == 2

    ambiguous_item, short_item = result.validated_requirements
    assert ambiguous_item.evidence.is_exact_match is True
    assert ambiguous_item.classification == RequirementClassification.UNCLEAR
    assert any(
        i.code == EvidenceIssueCode.AMBIGUOUS_OR_INCOMPLETE for i in ambiguous_item.issues
    )

    assert short_item.evidence.is_exact_match is True
    assert short_item.classification == RequirementClassification.UNCLEAR
    assert any(
        i.code == EvidenceIssueCode.INSUFFICIENT_EVIDENCE for i in short_item.issues
    )


def test_unsupported_essential_assumptions_downgrade_to_unclear() -> None:
    """Unquoted numbers, acronyms, or extra details in description flag UNCLEAR."""
    original = "Allow registered users to sign in to the workspace."
    req = _req(
        "REQ-001",
        "Allow registered users to sign in using OAuth2 and MFA with 99.9% uptime.",
        "registered users to sign in to the workspace",
    )

    result = EvidenceValidator().validate(original, [req])
    item = result.validated_requirements[0]

    assert item.evidence.is_exact_match is True
    assert item.classification == RequirementClassification.UNCLEAR
    assert any(i.code == EvidenceIssueCode.UNSUPPORTED_DETAILS for i in item.issues)
    assert len(item.unsupported_assumptions) == 1
    assumption_text = item.unsupported_assumptions[0]
    assert "OAuth2" in assumption_text
    assert "MFA" in assumption_text
    assert "99.9%" in assumption_text


def test_missing_decisions_kept_separate_from_requirements() -> None:
    """Missing decisions are preserved strictly outside validated_requirements."""
    original = "Customers can download PDF invoices."
    extraction = RequirementExtractionResult(
        original_request=original,
        requirements=[
            _req(
                "REQ-001",
                "Customers can download PDF invoices.",
                "Customers can download PDF invoices",
            )
        ],
    )
    missing = [
        MissingDecision(
            id="DEC-001",
            description="Authentication method is not specified.",
            reason="The request does not state how customers authenticate.",
            related_requirement_id="REQ-001",
        ),
        MissingDecision(
            id="DEC-002",
            description="Delivery timeline is not specified.",
            reason="No target launch date or milestone is given.",
        ),
    ]

    result = EvidenceValidator().validate_extraction_result(
        extraction,
        missing_decisions=missing,
    )

    assert len(result.validated_requirements) == 1
    assert len(result.missing_decisions) == 2
    assert result.missing_decisions == missing
    assert result.confirmed_count == 1


def test_duplicate_requirement_ids_flagged_and_preserved() -> None:
    """Duplicate IDs are preserved under unique renamed IDs with warnings recorded."""
    original = "Users can upload CSV files and export PDF summaries."
    reqs = [
        _req("REQ-001", "Users can upload CSV files.", "Users can upload CSV files"),
        _req("REQ-001", "Export PDF summaries.", "export PDF summaries"),
    ]

    result = EvidenceValidator().validate(original, reqs)

    assert len(result.validated_requirements) == 2
    assert len(result.duplicate_id_warnings) == 1
    first, second = result.validated_requirements
    assert first.id == "REQ-001"
    assert first.original_id is None
    assert second.id == "REQ-001-DUP-2"
    assert second.original_id == "REQ-001"
    assert any(i.code == EvidenceIssueCode.DUPLICATE_REQUIREMENT_ID for i in second.issues)
    # Duplicate metadata warning alone must not downgrade valid verified requirement
    assert first.classification == RequirementClassification.CONFIRMED
    assert second.classification == RequirementClassification.CONFIRMED


def test_ecommerce_paraphrase_download_export_is_confirmed() -> None:
    """Harmless download/export wording is grounded by the same invoice context."""
    original = "🚀 Build a modern, fast portal for customers. Customers can export PDF invoices."
    req = _req(
        "REQ-001",
        "Allow customer to download PDF invoices.",
        "Customers can export PDF invoices",
    )

    result = EvidenceValidator().validate(original, [req])

    item = result.validated_requirements[0]
    assert item.classification == RequirementClassification.CONFIRMED
    assert item.evidence.is_exact_match is True
    assert item.evidence.source_quote == "Customers can export PDF invoices"
    assert item.evidence.start_offset == original.index("Customers can export PDF invoices")
    assert item.evidence.end_offset == (
        item.evidence.start_offset + len("Customers can export PDF invoices")
    )


def test_ecommerce_invoice_files_variation_is_confirmed() -> None:
    """PDF invoice and invoice-file wording is a safe grammatical variation."""
    original = "Customers can export PDF invoices."
    req = _req(
        "REQ-001",
        "Customers are able to export PDF invoice files.",
        "Customers can export PDF invoices",
    )

    result = EvidenceValidator().validate(original, [req])
    assert result.validated_requirements[0].classification == RequirementClassification.CONFIRMED


def test_ecommerce_unrelated_subject_remains_unclear() -> None:
    """A subject or provider not present in evidence remains unsupported."""
    original = "🚀 Build a portal for customers. Customers can export PDF invoices."
    req = _req(
        "REQ-001",
        "Allow registered users to download PDF invoices with Stripe.",
        "Customers can export PDF invoices",
    )

    result = EvidenceValidator().validate(original, [req])
    item = result.validated_requirements[0]
    assert item.classification == RequirementClassification.UNCLEAR
    assert any(i.code == EvidenceIssueCode.UNSUPPORTED_DETAILS for i in item.issues)


def test_genuinely_vague_ecommerce_requirement_remains_unclear() -> None:
    """Subjective speed or quality wording is not made confirmed by paraphrase handling."""
    original = "The storefront has fast checkout and secure payments."
    req = _req(
        "REQ-001",
        "Provide a fast and secure shopping experience.",
        "fast checkout",
    )

    result = EvidenceValidator().validate(original, [req])
    item = result.validated_requirements[0]
    assert item.classification == RequirementClassification.UNCLEAR
    assert any(i.code == EvidenceIssueCode.AMBIGUOUS_OR_INCOMPLETE for i in item.issues)


def test_original_request_remains_completely_unchanged() -> None:
    """Leading/trailing whitespace, line breaks, and Unicode remain untouched."""
    original = "\n  Line 1: Track orders.\r\n\tLine 2: Send receipt — résumé.  \n"
    result = EvidenceValidator().validate(
        original,
        [_req("REQ-001", "Track orders.", "Track orders.")],
    )
    assert result.original_request == original


RESTAURANT_REQUEST = (
    "We need a restaurant website where customers can browse menus, place orders, "
    "and make table reservations. Admins should manage menu items and customer orders."
)


def test_restaurant_example_shared_subjects_all_five_confirmed() -> None:
    """All five coordinated restaurant requirements confirm with exact offsets."""
    reqs = [
        _req(
            "REQ-001",
            "Customers can browse menus.",
            "customers can browse menus",
        ),
        _req(
            "REQ-002",
            "Customers can place orders.",
            "place orders",
        ),
        _req(
            "REQ-003",
            "Customers can make table reservations.",
            "make table reservations",
        ),
        _req(
            "REQ-004",
            "Admins can manage menu items.",
            "manage menu items",
        ),
        _req(
            "REQ-005",
            "Admins can manage customer orders.",
            "customer orders",
        ),
    ]

    result = EvidenceValidator().validate(RESTAURANT_REQUEST, reqs)

    assert result.original_request == RESTAURANT_REQUEST
    assert result.confirmed_count == 5
    assert result.unclear_count == 0
    assert result.invalid_evidence_count == 0

    for req, validated in zip(reqs, result.validated_requirements, strict=True):
        assert validated.classification == RequirementClassification.CONFIRMED
        assert validated.evidence.is_exact_match is True
        assert validated.evidence.source_quote == req.evidence_quote
        assert validated.evidence.start_offset is not None
        assert validated.evidence.end_offset is not None
        assert (
            RESTAURANT_REQUEST[validated.evidence.start_offset : validated.evidence.end_offset]
            == req.evidence_quote
        )
        assert validated.unsupported_assumptions == []

    # Requirements that inherited governing clause context explain it transparently.
    assert "customers" in result.validated_requirements[1].classification_reason.lower()
    assert "customers" in result.validated_requirements[2].classification_reason.lower()
    assert "admins" in result.validated_requirements[3].classification_reason.lower()
    assert "admins" in result.validated_requirements[4].classification_reason.lower()
    assert "manage" in result.validated_requirements[4].classification_reason.lower()


def test_causative_shared_subject_confirmed() -> None:
    """Coordinated clauses under 'allows <subject> to' inherit the subject."""
    original = "The portal allows customers to view receipts and update billing addresses."
    reqs = [
        _req("REQ-001", "Customers can view receipts.", "view receipts"),
        _req("REQ-002", "Customers can update billing addresses.", "update billing addresses"),
    ]

    result = EvidenceValidator().validate(original, reqs)
    assert result.confirmed_count == 2
    assert result.unclear_count == 0


def test_shared_subject_does_not_cross_sentences_or_allow_unsupported_details() -> None:
    """Context inheritance never crosses sentences, swaps verbs, or approves invented scope."""
    reqs = [
        # Cross-sentence subject ("customers" is only in sentence 1, not sentence 2)
        _req("REQ-001", "Customers can manage menu items.", "manage menu items"),
        # Cross-sentence subject ("admins" is only in sentence 2, not sentence 1)
        _req("REQ-002", "Admins can place orders.", "place orders"),
        # Verb substitution from earlier coordinated clause ("browse" must not replace "place")
        _req("REQ-003", "Customers can browse orders.", "place orders"),
        # Wrong verb on coordinated object ("delete" is not "manage")
        _req("REQ-004", "Admins can delete customer orders.", "customer orders"),
        # Genuinely unsupported provider / detail
        _req("REQ-005", "Customers can place orders using Stripe.", "place orders"),
    ]

    result = EvidenceValidator().validate(RESTAURANT_REQUEST, reqs)

    assert result.confirmed_count == 0
    assert result.unclear_count == 5
    for item in result.validated_requirements:
        assert item.classification == RequirementClassification.UNCLEAR
        assert any(i.code == EvidenceIssueCode.UNSUPPORTED_DETAILS for i in item.issues)


def test_repeated_quote_selects_occurrence_matching_governing_subject() -> None:
    """When a quote appears twice, exact offsets reflect the supporting occurrence."""
    original = (
        "Customers can view orders. Admins should manage orders and archive reports."
    )
    req = _req("REQ-001", "Admins can manage orders.", "manage orders")

    result = EvidenceValidator().validate(original, [req])
    item = result.validated_requirements[0]

    assert item.classification == RequirementClassification.CONFIRMED
    assert item.evidence.source_quote == "manage orders"
    assert item.evidence.start_offset == original.index("manage orders")
    assert item.evidence.end_offset == item.evidence.start_offset + len("manage orders")


def test_restaurant_full_workflow_keeps_platform_gap_and_brief_working() -> None:
    """Full deterministic pipeline confirms all 5 requirements and flags missing platform."""
    from app.services.brief_generator import BriefGenerator
    from app.services.gap_detector import GapDetector
    from app.services.question_generator import QuestionGenerator
    from app.services.vague_detector import VagueDetector

    reqs = [
        _req("REQ-001", "Customers can browse menus.", "customers can browse menus"),
        _req("REQ-002", "Customers can place orders.", "place orders"),
        _req("REQ-003", "Customers can make table reservations.", "make table reservations"),
        _req("REQ-004", "Admins can manage menu items.", "Admins should manage menu items"),
        _req("REQ-005", "Admins can manage customer orders.", "customer orders"),
    ]
    extraction = RequirementExtractionResult(
        original_request=RESTAURANT_REQUEST,
        requirements=reqs,
    )

    evidence = EvidenceValidator().validate_extraction_result(extraction)
    gap = GapDetector(VagueDetector()).detect(RESTAURANT_REQUEST, reqs)
    questions = QuestionGenerator().generate(
        original_request=RESTAURANT_REQUEST,
        extraction_result=extraction,
        evidence_validation=evidence,
        gap_detection=gap,
    )
    brief = BriefGenerator().generate(
        original_request=RESTAURANT_REQUEST,
        extraction_result=extraction,
        evidence_result=evidence,
        gap_result=gap,
        question_result=questions,
    )

    assert evidence.confirmed_count == 5
    assert evidence.unclear_count == 0
    assert brief.original_request == RESTAURANT_REQUEST
    assert len(brief.confirmed_requirements) == 5
    assert len(brief.unclear_requirements) == 0
    assert len(brief.deliverables) >= 1
    assert brief.readiness.level is not None

    # Missing platform/devices decision must remain unresolved.
    all_gap_text = " ".join(
        f"{d.category.value} {d.description} {d.reason}" for d in gap.missing_decisions
    ).lower()
    assert "platform" in all_gap_text or "device" in all_gap_text
    assert any(
        "platform" in q.question.lower() or "device" in q.question.lower()
        for q in questions.questions
    )


def test_modal_with_also_and_be_able_to_confirms_explicit_subject() -> None:
    """'Customers should also be able to track their orders.' confirms subject with exact offsets."""
    original = "Customers should also be able to track their orders."
    reqs = [
        _req(
            "REQ-001",
            "Customers must be able to track their orders.",
            "track their orders",
        ),
        _req(
            "REQ-002",
            "Customers must be able to track their orders.",
            "be able to track their orders",
        ),
        _req(
            "REQ-003",
            "Customers must be able to track their orders.",
            "Customers should also be able to track their orders",
        ),
    ]

    result = EvidenceValidator().validate(original, reqs)

    assert result.original_request == original
    assert result.confirmed_count == 3
    assert result.unclear_count == 0
    for req, validated in zip(reqs, result.validated_requirements, strict=True):
        assert validated.classification == RequirementClassification.CONFIRMED
        assert validated.evidence.is_exact_match is True
        assert validated.evidence.source_quote == req.evidence_quote
        assert validated.evidence.start_offset is not None
        assert validated.evidence.end_offset is not None
        assert (
            original[validated.evidence.start_offset : validated.evidence.end_offset]
            == req.evidence_quote
        )

    # Wrong subject or unsupported action must still be rejected as UNCLEAR.
    negative = EvidenceValidator().validate(
        original,
        [
            _req("REQ-004", "Admins must be able to track their orders.", "track their orders"),
            _req("REQ-005", "Customers must be able to cancel their orders.", "track their orders"),
        ],
    )
    assert negative.confirmed_count == 0
    assert negative.unclear_count == 2
    for item in negative.validated_requirements:
        assert any(i.code == EvidenceIssueCode.UNSUPPORTED_DETAILS for i in item.issues)
