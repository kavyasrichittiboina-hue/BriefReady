"""Deterministic Evidence Intelligence Engine for BriefReady (Phase 5).

Validates extracted project requirements strictly against the unchanged original
client request using deterministic Python checks only — zero AI/Gemini calls.

Design principles:
- Exact substring matching is necessary, never sufficient, for CONFIRMED status.
- Any requirement with missing, non-exact, ambiguous, fragmentary, or lexically
  ungrounded essential details is conservatively classified as UNCLEAR with
  structured diagnostic issues explaining why.
- Questionable requirements are never silently deleted.
- Missing decisions remain strictly separate from extracted requirements.
"""

from __future__ import annotations

import re
from collections.abc import Sequence

from app.schemas.requirement import (
    EvidenceIssue,
    EvidenceIssueCode,
    EvidenceValidationResult,
    EvidenceVerification,
    ExtractedRequirement,
    MissingDecision,
    RequirementClassification,
    RequirementExtractionResult,
    ValidatedRequirement,
)
from app.utils.text_matching import verify_exact_evidence

# Common English stopwords & neutral requirement-framing boilerplate excluded
# from lexical grounding comparisons so faithful rewording stays CONFIRMED.
_STOPWORDS: frozenset[str] = frozenset(
    {
        "a", "an", "and", "are", "as", "at", "be", "been", "being", "but", "by",
        "can", "could", "do", "does", "for", "from", "had", "has", "have", "in",
        "into", "is", "it", "its", "may", "might", "must", "need", "needs", "no",
        "not", "of", "on", "or", "our", "should", "shall", "so", "such", "that",
        "the", "their", "them", "then", "there", "these", "this", "those", "to",
        "us", "via", "want", "wants", "was", "we", "were", "what", "when", "where",
        "which", "who", "will", "with", "within", "without", "would", "you", "your",
        # Neutral requirement phrasing verbs/nouns
        "able", "ability", "allow", "allows", "allowed", "application", "app",
        "build", "capable", "capability", "create", "enable", "enables", "enabled",
        "ensure", "feature", "include", "includes", "including", "make", "provide",
        "provides", "provided", "require", "required", "requires", "solution",
        "support", "supports", "supported", "system", "thing", "tool", "use", "using",
        "used", "web", "work", "works",
    }
)

# Open-ended / subjective terms in an evidence quote that signal ambiguity or
# incomplete specification without further client confirmation.
_AMBIGUOUS_PHRASES: tuple[str, ...] = (
    "as needed",
    "easy to use",
    "etc.",
    "if possible",
    "nice to have",
    "similar to",
    "something like",
    "user-friendly",
)

_AMBIGUOUS_WORDS: frozenset[str] = frozenset(
    {
        "appropriate",
        "etc",
        "flexible",
        "fast",
        "intuitive",
        "maybe",
        "might",
        "modern",
        "possibly",
        "robust",
        "scalable",
        "seamless",
        "simple",
        "somehow",
        "tbd",
        "various",
    }
)

_WORD_RE = re.compile(r"[^\W_]+(?:[-'][^\W_]+)*", re.UNICODE)
_NUMBER_TOKEN_RE = re.compile(r"(?<!\w)\d+(?:[.,]\d+)?%?(?!\w)")
_SPECIFIC_IDENTIFIER_RE = re.compile(
    r"\b(?:[A-Z]{2,}[A-Z0-9]*|[A-Za-z]+\d+[A-Za-z0-9]*|[A-Z][a-z]+[A-Z][A-Za-z0-9]*)\b"
)

# Governing clause patterns scoped strictly to text BEFORE a quote within the same sentence.
# Captures the grammatical subject noun phrase immediately preceding a modal/auxiliary
# or causative verb, plus the trailing predicate text before the coordinated quote.
_MODAL_CLAUSE_RE = re.compile(
    r"(?:^|[,;:]|\b(?:where|that|which|who|when|while|so|because|if|although|and|but|or))\s*"
    r"((?:[A-Za-z][A-Za-z'-]*\s+){0,2}[A-Za-z][A-Za-z'-]*)\s+"
    r"(?:can|could|should|shall|will|would|may|might|must)\s+"
    r"(?:(?:also|easily)\s+)?(?:be\s+able\s+to\s+)?",
    re.IGNORECASE,
)
_CAUSATIVE_CLAUSE_RE = re.compile(
    r"\b(?:allow|allows|enable|enables|let|lets)\s+"
    r"((?:[A-Za-z][A-Za-z'-]*\s+){0,2}[A-Za-z][A-Za-z'-]*)\s+"
    r"(?:to\s+)?",
    re.IGNORECASE,
)
_COORD_SEPARATOR_END_RE = re.compile(r"(?:,\s*(?:and|or)\s+|,\s*|\b(?:and|or)\s+)$", re.IGNORECASE)
_SUBJECT_DETERMINERS: frozenset[str] = frozenset(
    {"the", "a", "an", "our", "their", "this", "these", "that", "those", "all", "each", "every"}
)


def _tokenize_words(text: str) -> list[str]:
    return [match.group(0).casefold() for match in _WORD_RE.finditer(text)]


def _meaningful_words(text: str) -> list[str]:
    return [w for w in _tokenize_words(text) if len(w) >= 3 and w not in _STOPWORDS]


def _canonical_content_token(token: str) -> str:
    """Normalize only safe grammatical inflections used in requirement prose."""
    word = token.casefold()

    if word.endswith("ies") and len(word) > 4:
        return word[:-3] + "y"
    if word.endswith("sses") and len(word) > 5:
        return word[:-2]
    if word.endswith("ses") and len(word) > 4:
        return word[:-2]
    if word.endswith("ing") and len(word) > 5:
        return word[:-3]
    if word.endswith("ed") and len(word) > 4:
        return word[:-2]
    if word.endswith("s") and len(word) > 3:
        return word[:-1]
    return word


def _equivalent_content_tokens(
    description: str,
    token: str,
    evidence_words: set[str],
) -> bool:
    """Handle narrow, demonstrably harmless e-commerce wording variants."""
    canonical_description = {_canonical_content_token(w) for w in _meaningful_words(description)}
    canonical_evidence = {_canonical_content_token(w) for w in evidence_words}
    invoice_context = (
        bool({"invoice", "billing", "receipt"} & canonical_description)
        and bool({"invoice", "billing", "receipt"} & canonical_evidence)
    )

    if invoice_context:
        export_group = {"download", "export", "retrieve", "save"}
        if (
            _canonical_content_token(token) in export_group
            and bool(export_group & canonical_evidence)
        ):
            return True
        if (
            _canonical_content_token(token) in {"file", "files"}
            and bool({"invoice", "billing", "receipt"} & canonical_evidence)
        ):
            return True

    return False


def _word_grounded(
    token: str,
    evidence_words: set[str],
    description: str = "",
) -> bool:
    """Check exact or simple prefix/stem overlap (e.g. invoice/invoices) within evidence."""
    if token in evidence_words:
        return True

    canonical = _canonical_content_token(token)
    for ev_word in evidence_words:
        if _canonical_content_token(ev_word) == canonical:
            return True

    if description and _equivalent_content_tokens(description, token, evidence_words):
        return True

    prefix_len = 5 if len(token) >= 6 else 4
    if len(token) >= prefix_len:
        token_prefix = token[:prefix_len]
        for ev_word in evidence_words:
            if len(ev_word) >= prefix_len and ev_word[:prefix_len] == token_prefix:
                return True
    return False


def _detect_ambiguous_terms(quote: str) -> list[str]:
    """Identify unqualified or ambiguous words/phrases inside the verified quote."""
    found: list[str] = []
    lowered = quote.casefold()

    for phrase in _AMBIGUOUS_PHRASES:
        pattern = re.escape(phrase)
        if phrase.endswith("."):
            if re.search(rf"(?<!\w){pattern}", lowered):
                found.append(phrase)
        elif re.search(rf"\b{pattern}\b", lowered):
            found.append(phrase)

    for word in _tokenize_words(quote):
        if word in _AMBIGUOUS_WORDS and word not in found:
            found.append(word)

    return found


def _sentence_bounds(text: str, start: int, end: int) -> tuple[int, int]:
    """Return [sent_start, sent_end) for the sentence containing text[start:end]."""
    sent_start = 0
    for idx in range(start - 1, -1, -1):
        ch = text[idx]
        if ch in "!\n\r?":
            sent_start = idx + 1
            break
        if ch == "." and not (
            0 < idx < len(text) - 1 and text[idx - 1].isdigit() and text[idx + 1].isdigit()
        ):
            sent_start = idx + 1
            break

    sent_end = len(text)
    for idx in range(end, len(text)):
        ch = text[idx]
        if ch in "!\n\r?":
            sent_end = idx
            break
        if ch == "." and not (
            0 < idx < len(text) - 1 and text[idx - 1].isdigit() and text[idx + 1].isdigit()
        ):
            sent_end = idx
            break

    return sent_start, sent_end


def _extract_subject_tokens(subject_phrase: str) -> set[str]:
    """Extract content tokens from a matched governing grammatical subject phrase."""
    tokens = _tokenize_words(subject_phrase)
    # Strip leading determiners/stopwords while preserving actor nouns/modifiers.
    cleaned = [w for w in tokens if len(w) >= 3 and w not in _SUBJECT_DETERMINERS and w not in _STOPWORDS]
    return set(cleaned)


def _extract_governing_clause_context(
    original_request: str,
    span_start: int,
    span_end: int,
) -> tuple[set[str], set[str]]:
    """Extract shared subject (and optional coordinated governing verb) from the same sentence.

    Strictly inspects ONLY text to the LEFT of `span_start` inside the same sentence
    so it never crosses sentence boundaries or borrows unrelated later clauses.
    """
    sent_start, _ = _sentence_bounds(original_request, span_start, span_end)
    left_context = original_request[sent_start:span_start]
    if not left_context.strip():
        return set(), set()

    # Pick the nearest (rightmost) governing modal or causative clause before the quote.
    candidates: list[re.Match[str]] = [
        *list(_MODAL_CLAUSE_RE.finditer(left_context)),
        *list(_CAUSATIVE_CLAUSE_RE.finditer(left_context)),
    ]
    if not candidates:
        return set(), set()

    best = max(candidates, key=lambda m: m.end())
    subject_tokens = _extract_subject_tokens(best.group(1))
    if not subject_tokens:
        return set(), set()

    remainder = left_context[best.end() :]
    if not remainder.strip():
        # Quote directly follows "Admins should " -> inherits shared subject only.
        return subject_tokens, set()

    # Only inherit context across coordination (",", "and", "or") or direct verb prefix.
    remainder_stripped = remainder.strip()
    remainder_words = _tokenize_words(remainder_stripped)
    leading_verb: set[str] = set()
    if remainder_words:
        first_word = remainder_words[0]
        if len(first_word) >= 3 and first_word not in _STOPWORDS:
            if len(remainder_words) == 1 or _COORD_SEPARATOR_END_RE.search(remainder):
                leading_verb.add(first_word)

    # Confirm we're actually in a coordinated list or directly after the governing verb.
    if not (len(remainder_words) == 1 or _COORD_SEPARATOR_END_RE.search(remainder)):
        return set(), set()

    return subject_tokens, leading_verb


def _detect_ungrounded_commitments(
    description: str,
    evidence_quote: str,
    *,
    inherited_subject_tokens: set[str] | None = None,
    inherited_verb_tokens: set[str] | None = None,
) -> tuple[list[str], list[str]]:
    """Detect specific numbers, acronyms/identifiers, or ungrounded content words.

    Compares the extracted requirement description strictly against its verified
    evidence quote, plus optional same-sentence governing clause tokens (shared
    subject and, only when every quote content word is retained, coordinated verb).

    Returns `(ungrounded_tokens, inherited_tokens_used)`.
    """
    ungrounded: list[str] = []
    inherited_used: list[str] = []
    seen: set[str] = set()
    ev_casefold = evidence_quote.casefold()

    # 1. Numeric/percentage commitments not in the evidence quote.
    for match in _NUMBER_TOKEN_RE.finditer(description):
        token = match.group(0)
        if token not in evidence_quote and token not in seen:
            ungrounded.append(token)
            seen.add(token)

    # 2. Acronyms, alphanumeric specs, or CamelCase identifiers (e.g. OAuth2, MFA, JWT).
    for match in _SPECIFIC_IDENTIFIER_RE.finditer(description):
        token = match.group(0)
        if token.casefold() not in ev_casefold and token.casefold() not in seen:
            ungrounded.append(token)
            seen.add(token.casefold())

    # 3. Meaningful content words absent from the evidence quote.
    ev_words = set(_tokenize_words(evidence_quote))
    subject_context = inherited_subject_tokens or set()

    # Allow an inherited governing verb only when the description retains every
    # meaningful word from the quote (preventing a prior clause's verb from
    # silently replacing a different verb inside the quote).
    desc_words = set(_tokenize_words(description))
    quote_words_preserved = all(
        _word_grounded(q_word, desc_words, description)
        for q_word in _meaningful_words(evidence_quote)
    )
    verb_context = (
        inherited_verb_tokens
        if inherited_verb_tokens and quote_words_preserved
        else set()
    )

    for word in _meaningful_words(description):
        if word in seen:
            continue
        if _word_grounded(word, ev_words, description):
            continue
        if subject_context and _word_grounded(word, subject_context):
            inherited_used.append(word)
            seen.add(word)
            continue
        if verb_context and _word_grounded(word, verb_context):
            inherited_used.append(word)
            seen.add(word)
            continue
        ungrounded.append(word)
        seen.add(word)

    return ungrounded, inherited_used


class EvidenceValidator:
    """Deterministic Evidence Intelligence Engine validator (zero AI calls)."""

    def __init__(self, *, min_evidence_words: int = 2) -> None:
        if min_evidence_words < 1:
            raise ValueError("min_evidence_words must be at least 1.")
        self._min_evidence_words = min_evidence_words

    def _validate_single(
        self,
        original_request: str,
        requirement: ExtractedRequirement,
        *,
        effective_id: str,
        original_id: str | None,
        duplicate_issue: EvidenceIssue | None,
    ) -> ValidatedRequirement:
        match = verify_exact_evidence(original_request, requirement.evidence_quote)

        verification = EvidenceVerification(
            is_exact_match=match.matched,
            match_status=match.status,
            source_quote=match.quote if match.matched else None,
            start_offset=match.spans[0].start if match.matched else None,
            end_offset=match.spans[0].end if match.matched else None,
            occurrence_count=match.occurrence_count,
            all_occurrences=match.spans,
            reason=match.reason,
        )

        issues: list[EvidenceIssue] = []
        unsupported_assumptions: list[str] = []
        if duplicate_issue is not None:
            issues.append(duplicate_issue)

        if not match.matched:
            issue_code_map = {
                "empty": EvidenceIssueCode.MISSING_EVIDENCE,
                "whitespace_only": EvidenceIssueCode.WHITESPACE_ONLY_EVIDENCE,
                "not_found": EvidenceIssueCode.QUOTE_NOT_FOUND,
            }
            code = issue_code_map[match.status]
            issues.append(
                EvidenceIssue(
                    code=code,
                    message=match.reason,
                    detail=requirement.evidence_quote,
                )
            )
            unsupported_assumptions.append(
                "Requirement is not backed by a verified verbatim quote from the original request."
            )
            return ValidatedRequirement(
                id=effective_id,
                original_id=original_id,
                description=requirement.description,
                category=requirement.category,
                classification=RequirementClassification.UNCLEAR,
                classification_reason=(
                    f"Classified as UNCLEAR because supporting evidence could not be verified: "
                    f"{match.reason}"
                ),
                evidence=verification,
                issues=issues,
                unsupported_assumptions=unsupported_assumptions,
                notes=requirement.notes,
            )

        assert match.quote is not None  # guaranteed when match.matched is True

        # Check 1: fragmentary / insufficient evidence quote length.
        quote_meaningful_words = _meaningful_words(match.quote)
        if len(quote_meaningful_words) < self._min_evidence_words:
            issues.append(
                EvidenceIssue(
                    code=EvidenceIssueCode.INSUFFICIENT_EVIDENCE,
                    message=(
                        "Exact quote is too short or fragmentary to confirm the full "
                        "requirement without interpretation."
                    ),
                    detail=match.quote,
                )
            )

        # Check 2: ambiguous or subjective qualifiers inside the quote.
        ambiguous_terms = _detect_ambiguous_terms(match.quote)
        if ambiguous_terms:
            joined = ", ".join(ambiguous_terms)
            issues.append(
                EvidenceIssue(
                    code=EvidenceIssueCode.AMBIGUOUS_OR_INCOMPLETE,
                    message=(
                        f"Evidence quote contains ambiguous or unqualified wording "
                        f"that requires clarification: {joined}."
                    ),
                    detail=joined,
                )
            )

        # Check 3: ungrounded numbers, identifiers, or content words added beyond quote
        # (allowing same-sentence shared grammatical subjects and coordinated governing verbs).
        best_span = match.spans[0]
        ungrounded_tokens: list[str] = []
        inherited_used: list[str] = []
        for candidate_span in match.spans:
            subject_tokens, verb_tokens = _extract_governing_clause_context(
                original_request,
                candidate_span.start,
                candidate_span.end,
            )
            cand_ungrounded, cand_inherited = _detect_ungrounded_commitments(
                requirement.description,
                match.quote,
                inherited_subject_tokens=subject_tokens,
                inherited_verb_tokens=verb_tokens,
            )
            if candidate_span is match.spans[0]:
                best_span = candidate_span
                ungrounded_tokens = cand_ungrounded
                inherited_used = cand_inherited
            elif len(cand_ungrounded) < len(ungrounded_tokens):
                best_span = candidate_span
                ungrounded_tokens = cand_ungrounded
                inherited_used = cand_inherited
            if not ungrounded_tokens:
                break

        if best_span is not match.spans[0]:
            verification = verification.model_copy(
                update={
                    "start_offset": best_span.start,
                    "end_offset": best_span.end,
                }
            )

        if ungrounded_tokens:
            joined = ", ".join(ungrounded_tokens)
            issues.append(
                EvidenceIssue(
                    code=EvidenceIssueCode.UNSUPPORTED_DETAILS,
                    message=(
                        "Requirement description introduces details not explicitly grounded "
                        f"in the exact evidence quote: {joined}."
                    ),
                    detail=joined,
                )
            )
            unsupported_assumptions.append(
                f"Unverified details added beyond quoted evidence: {joined}."
            )

        classification_issues = [
            issue for issue in issues if issue.code != EvidenceIssueCode.DUPLICATE_REQUIREMENT_ID
        ]
        if classification_issues:
            reasons = " ".join(issue.message for issue in classification_issues)
            return ValidatedRequirement(
                id=effective_id,
                original_id=original_id,
                description=requirement.description,
                category=requirement.category,
                classification=RequirementClassification.UNCLEAR,
                classification_reason=(
                    f"Classified as UNCLEAR despite exact substring match: {reasons}"
                ),
                evidence=verification,
                issues=issues,
                unsupported_assumptions=unsupported_assumptions,
                notes=requirement.notes,
            )

        if inherited_used:
            inherited_list = ", ".join(inherited_used)
            confirmed_reason = (
                "Exact verbatim evidence verified in the original request; "
                f"shared clause context ({inherited_list}) resolved from the same sentence "
                "with no detected ambiguity or unsupported details."
            )
        else:
            confirmed_reason = (
                "Exact verbatim evidence verified in the original request with no "
                "detected ambiguity or unsupported details added in the description."
            )

        return ValidatedRequirement(
            id=effective_id,
            original_id=original_id,
            description=requirement.description,
            category=requirement.category,
            classification=RequirementClassification.CONFIRMED,
            classification_reason=confirmed_reason,
            evidence=verification,
            issues=issues,
            unsupported_assumptions=[],
            notes=requirement.notes,
        )

    def validate(
        self,
        original_request: str,
        requirements: Sequence[ExtractedRequirement],
        *,
        missing_decisions: Sequence[MissingDecision] | None = None,
    ) -> EvidenceValidationResult:
        """Validate extracted requirements deterministically against `original_request`."""
        if not isinstance(original_request, str):
            raise ValueError("original_request must be a string.")

        seen_ids: set[str] = set()
        duplicate_warnings: list[str] = []
        validated_items: list[ValidatedRequirement] = []
        confirmed_count = 0
        unclear_count = 0
        invalid_evidence_count = 0

        for req in requirements:
            effective_id = req.id
            original_id: str | None = None
            duplicate_issue: EvidenceIssue | None = None

            if req.id in seen_ids:
                suffix = 2
                while f"{req.id}-DUP-{suffix}" in seen_ids:
                    suffix += 1
                effective_id = f"{req.id}-DUP-{suffix}"
                original_id = req.id
                warning = (
                    f"Duplicate requirement ID '{req.id}' detected; preserved as "
                    f"'{effective_id}' without discarding the requirement."
                )
                duplicate_warnings.append(warning)
                duplicate_issue = EvidenceIssue(
                    code=EvidenceIssueCode.DUPLICATE_REQUIREMENT_ID,
                    message=warning,
                    detail=req.id,
                )

            seen_ids.add(effective_id)

            item = self._validate_single(
                original_request,
                req,
                effective_id=effective_id,
                original_id=original_id,
                duplicate_issue=duplicate_issue,
            )
            validated_items.append(item)

            if item.classification == RequirementClassification.CONFIRMED:
                confirmed_count += 1
            else:
                unclear_count += 1

            if not item.evidence.is_exact_match:
                invalid_evidence_count += 1

        return EvidenceValidationResult(
            original_request=original_request,
            validated_requirements=validated_items,
            missing_decisions=list(missing_decisions) if missing_decisions else [],
            confirmed_count=confirmed_count,
            unclear_count=unclear_count,
            invalid_evidence_count=invalid_evidence_count,
            duplicate_id_warnings=duplicate_warnings,
        )

    def validate_extraction_result(
        self,
        extraction_result: RequirementExtractionResult,
        *,
        missing_decisions: Sequence[MissingDecision] | None = None,
    ) -> EvidenceValidationResult:
        """Validate a Phase 4 `RequirementExtractionResult` directly."""
        return self.validate(
            extraction_result.original_request,
            extraction_result.requirements,
            missing_decisions=missing_decisions,
        )
