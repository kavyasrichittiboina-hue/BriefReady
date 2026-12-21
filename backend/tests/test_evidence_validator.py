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
