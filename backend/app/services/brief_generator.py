"""Deterministic structured project brief generation."""

from __future__ import annotations

import re
from collections.abc import Sequence

from app.schemas.brief import (
    BriefMissingInformation,
    BriefRequirement,
    BriefUnclearRequirement,
    BriefVagueWording,
    ProjectBrief,
    ReadinessLevel,
    ReadinessSummary,
)
from app.schemas.findings import (
    ClarificationQuestion,
    ClarificationQuestionResult,
    GapDetectionResult,
)
from app.schemas.requirement import (
    EvidenceValidationResult,
    ExtractedRequirement,
    MissingDecision,
    RequirementClassification,
    RequirementExtractionResult,
)
from app.services.question_generator import QuestionGenerator


class BriefGenerator:
    """Create a source-grounded brief from existing Phase 4-7 outputs."""

    def generate(
        self,
        original_request: str = "",
        extraction_result: RequirementExtractionResult | None = None,
        evidence_validation: EvidenceValidationResult | None = None,
        gap_detection: GapDetectionResult | None = None,
        clarification_questions: ClarificationQuestionResult | list[ClarificationQuestion] | None = None,
        *,
        evidence_result: EvidenceValidationResult | None = None,
        gap_result: GapDetectionResult | None = None,
        question_result: ClarificationQuestionResult | list[ClarificationQuestion] | None = None,
    ) -> ProjectBrief:
        explicit_original_request = (
            original_request
            if isinstance(original_request, str)
            else None
        )
        if evidence_result is not None:
            evidence_validation = evidence_result
        if gap_result is not None:
            gap_detection = gap_result
        if question_result is not None:
            clarification_questions = question_result

        if isinstance(original_request, EvidenceValidationResult):
            evidence_validation = evidence_validation or original_request
            original_request = original_request.original_request
        elif isinstance(original_request, RequirementExtractionResult):
            extraction_result = extraction_result or original_request
            original_request = original_request.original_request
        elif isinstance(original_request, GapDetectionResult):
            gap_detection = gap_detection or original_request
            original_request = original_request.original_request

        if not isinstance(original_request, str):
            raise ValueError("original_request must be a string.")

        if explicit_original_request is not None and explicit_original_request != "":
            original_request = explicit_original_request
        elif evidence_validation is not None:
            original_request = evidence_validation.original_request or original_request
        elif extraction_result is not None:
            original_request = extraction_result.original_request or original_request
        elif gap_detection is not None:
            original_request = gap_detection.original_request or original_request

        confirmed: list[BriefRequirement] = []
        unclear: list[BriefUnclearRequirement] = []

        if evidence_validation is not None:
            for item in evidence_validation.validated_requirements:
                source_phrase, start, end = self._verified_source(
                    original_request,
                    item.evidence.source_quote,
                    item.evidence.start_offset,
                    item.evidence.end_offset,
                    item.evidence.is_exact_match,
                )
                if item.classification == RequirementClassification.CONFIRMED:
                    if source_phrase is None:
                        unclear.append(BriefUnclearRequirement(
                            id=item.id,
                            description=item.description.strip(),
                            classification_reason=(
                                "The requirement is not backed by a valid exact source "
                                "phrase and source offsets."
                            ),
                        ))
                        continue
                    confirmed.append(BriefRequirement(
                        id=item.id,
                        description=item.description.strip(),
                        category=item.category.value,
                        source_phrase=source_phrase,
                        start_offset=start,
                        end_offset=end,
                    ))
                else:
                    unclear.append(BriefUnclearRequirement(
                        id=item.id,
                        description=item.description.strip(),
                        classification_reason=item.classification_reason.strip(),
                        source_phrase=source_phrase,
                        start_offset=start,
                        end_offset=end,
                    ))
        elif extraction_result is not None:
            for item in extraction_result.requirements:
                quote = item.evidence_quote
                source_phrase, start, end = self._verified_source(
                    original_request,
                    quote,
                    (
                        original_request.find(quote)
                        if quote and quote in original_request
                        else None
                    ),
                    (
                        original_request.find(quote) + len(quote)
                        if quote and quote in original_request
                        else None
                    ),
                    bool(quote),
                )
                unclear.append(BriefUnclearRequirement(
                    id=item.id,
                    description=item.description.strip(),
                    classification_reason=(
                        "Extracted requirement requires Phase 5 evidence validation "
                        "before it can be confirmed."
                    ),
                    source_phrase=source_phrase,
                    start_offset=start,
                    end_offset=end,
                ))

        confirmed = self._deduplicate_confirmed(confirmed)
        unclear = self._deduplicate_unclear(unclear)

        missing: list[BriefMissingInformation] = []
        missing_decisions: Sequence[object] = ()
        if gap_detection is not None:
            missing_decisions = gap_detection.missing_decisions
        if evidence_validation is not None:
            missing_decisions = (
                list(missing_decisions) + list(evidence_validation.missing_decisions)
            )
        for item in missing_decisions:
            description = getattr(item, "description", "")
            if not isinstance(description, str) or not description.strip():
                continue
            category_value = getattr(item, "category", "other")
            category = getattr(category_value, "value", str(category_value).lower())
            missing.append(BriefMissingInformation(
                id=str(getattr(item, "id", "") or ""),
                category=category,
                description=description.strip(),
                reason=str(getattr(item, "reason", "") or "This decision was not specified."),
                clarification_question=(
                    getattr(item, "clarification_question", None)
                    if isinstance(getattr(item, "clarification_question", None), str)
                    else None
                ),
                related_requirement_id=getattr(item, "related_requirement_id", None),
            ))
        missing = self._deduplicate_missing(missing)

        vague: list[BriefVagueWording] = []
        if gap_detection is not None:
            for item in gap_detection.vague_findings:
                source, start, end = self._verified_source(
                    original_request,
                    item.source_phrase,
                    item.start_offset,
                    item.end_offset,
                    True,
                )
                if source is None:
                    continue
                vague.append(BriefVagueWording(
                    id=item.id,
                    source_phrase=source,
                    category=item.category.value,
                    explanation=item.reason,
                    clarification_question=item.clarification_question,
                    start_offset=start,
                    end_offset=end,
                ))
        vague = self._deduplicate_vague(vague)

        if clarification_questions is None:
            question_result = QuestionGenerator().generate(
                original_request=original_request,
                extraction_result=extraction_result,
                evidence_validation=evidence_validation,
                gap_detection=gap_detection,
            )
            questions = question_result.questions
        elif isinstance(clarification_questions, ClarificationQuestionResult):
            questions = clarification_questions.questions
        elif isinstance(clarification_questions, list):
            questions = clarification_questions
        else:
            questions = []
        questions = self._sanitize_questions(questions, original_request)
        questions = self._deduplicate_questions(questions)

        title = self._project_title(original_request)
        summary = self._project_summary(original_request, confirmed)
        objectives = self._deduplicate_strings([
            item.description for item in confirmed
        ])

        target_users = self._confirmed_target_users(original_request, confirmed)
        target_status = "Confirmed" if target_users else "Not specified"

        constraints = self._constraints(original_request, confirmed)
        assumptions = ["No assumptions are inferred by the brief generator."]

        deliverables = [
            item for item in confirmed
            if item.category in {"functional", "technical", "business"}
        ]
        deliverables = self._deduplicate_confirmed(deliverables)

        readiness = self._readiness(
            original_request,
            confirmed,
            unclear,
            missing,
            questions,
        )

        return ProjectBrief(
            project_title=title,
            project_summary=summary,
            original_request=original_request,
            objectives=objectives,
            target_users=target_users,
            target_users_status=target_status,
            confirmed_requirements=confirmed,
            unclear_requirements=unclear,
            missing_information=missing,
            vague_wording=vague,
            clarification_questions=questions,
            deliverables=deliverables,
            assumptions=assumptions,
            constraints=constraints,
            readiness=readiness,
        )

    generate_brief = generate
    build = generate

    @staticmethod
    def _verified_source(
        original: str,
        quote: str | None,
        start: int | None,
        end: int | None,
        exact: bool,
    ) -> tuple[str | None, int | None, int | None]:
        if not exact or not quote or not isinstance(start, int) or not isinstance(end, int):
            return None, None, None
        if start < 0 or end <= start or end > len(original):
            return None, None, None
        if original[start:end] != quote:
            return None, None, None
        return quote, start, end

    @staticmethod
    def _deduplicate_strings(values: Sequence[str]) -> list[str]:
        output: list[str] = []
        seen: set[str] = set()
        for value in values:
            cleaned = value.strip()
            key = re.sub(r"\s+", " ", cleaned).casefold()
            if cleaned and key not in seen:
                seen.add(key)
                output.append(cleaned)
        return output

    @staticmethod
    def _deduplicate_confirmed(values: Sequence[BriefRequirement]) -> list[BriefRequirement]:
        output: list[BriefRequirement] = []
        seen: set[tuple[str, str]] = set()
        for item in values:
            key = (item.id, item.description.strip().casefold())
            if key not in seen:
                seen.add(key)
                output.append(item)
        return output

    @staticmethod
    def _deduplicate_unclear(values: Sequence[BriefUnclearRequirement]) -> list[BriefUnclearRequirement]:
        output: list[BriefUnclearRequirement] = []
        seen: set[tuple[str, str]] = set()
        for item in values:
            key = (item.id, item.description.strip().casefold())
            if key not in seen:
                seen.add(key)
                output.append(item)
        return output

    @staticmethod
    def _deduplicate_missing(values: Sequence[BriefMissingInformation]) -> list[BriefMissingInformation]:
        output: list[BriefMissingInformation] = []
        seen: set[tuple[str, str]] = set()
        for item in values:
            key = (item.category, item.description.strip().casefold())
            if key not in seen:
                seen.add(key)
                output.append(item)
        return output

    @staticmethod
    def _deduplicate_vague(values: Sequence[BriefVagueWording]) -> list[BriefVagueWording]:
        output: list[BriefVagueWording] = []
        seen: set[tuple[str, int | None, int | None]] = set()
        for item in values:
            key = (item.source_phrase.casefold(), item.start_offset, item.end_offset)
            if key not in seen:
                seen.add(key)
                output.append(item)
        return output

    @staticmethod
    def _deduplicate_questions(values: Sequence[ClarificationQuestion]) -> list[ClarificationQuestion]:
        output: list[ClarificationQuestion] = []
        seen: set[str] = set()
        for item in values:
            key = re.sub(r"\s+", " ", item.question.strip().casefold())
            if key not in seen:
                seen.add(key)
                output.append(item)
        return output

    @staticmethod
    def _sanitize_questions(
        values: Sequence[ClarificationQuestion],
        original_request: str,
    ) -> list[ClarificationQuestion]:
        output: list[ClarificationQuestion] = []
        for item in values:
            sanitized = item.model_copy(deep=True)
            if sanitized.missing_information:
                sanitized.source_phrase = None
                sanitized.start_offset = None
                sanitized.end_offset = None
            elif sanitized.source_phrase:
                source = sanitized.source_phrase
                start = sanitized.start_offset
                end = sanitized.end_offset
                if (
                    not isinstance(start, int)
                    or not isinstance(end, int)
                    or start < 0
                    or end <= start
                    or end > len(original_request)
                    or original_request[start:end] != source
                ):
                    sanitized.source_phrase = None
                    sanitized.start_offset = None
                    sanitized.end_offset = None
            output.append(sanitized)
        return output

    @staticmethod
    def _project_title(original: str) -> str:
        cleaned = re.sub(r"\s+", " ", original.strip())
        if not cleaned:
            return "Untitled Project"
        words = re.findall(r"[^\W\d_]+(?:[-'][^\W\d_]+)*", cleaned, flags=re.UNICODE)
        if not words:
            return "Untitled Project"
        title_words = words[:8]
        title = " ".join(title_words)
        return title[0].upper() + title[1:]

    @staticmethod
    def _project_summary(original: str, confirmed: Sequence[BriefRequirement]) -> str:
        cleaned = re.sub(r"\s+", " ", original.strip())
        if cleaned:
            if len(cleaned) <= 240:
                return cleaned
            return cleaned[:237].rstrip() + "..."
        if confirmed:
            return "No original request text is available; the brief contains only validated requirements."
        return "No project request or confirmed requirements were provided."

    @staticmethod
    def _confirmed_target_users(
        original: str,
        confirmed: Sequence[BriefRequirement],
    ) -> list[str]:
        if not original.strip():
            return []
        evidence = " ".join([original] + [item.source_phrase for item in confirmed])
        audience_patterns = (
            r"\b(?:for|targeting)\s+(?:the\s+)?(customers?|café owners|clients?|users?|students?|employees?|teachers?|buyers?|owners?|patients?|parents?|administrators?|managers?|team[s]?|enterprise[s]?|organizations?|organisations?|audience)\b",
        )
        matches: list[str] = []
        for pattern in audience_patterns:
            for match in re.finditer(pattern, evidence, flags=re.IGNORECASE):
                candidate = re.sub(r"\s+", " ", match.group(1).strip())
                if candidate and candidate.casefold() not in {value.casefold() for value in matches}:
                    matches.append(candidate)
        return matches

    @staticmethod
    def _constraints(
        original: str,
        confirmed: Sequence[BriefRequirement],
    ) -> list[str]:
        constraints: list[str] = []
        for item in confirmed:
            if item.category == "constraint":
                constraints.append(item.description)
        return BriefGenerator._deduplicate_strings(constraints)

    @staticmethod
    def _readiness(
        original: str,
        confirmed: Sequence[BriefRequirement],
        unclear: Sequence[BriefUnclearRequirement],
        missing: Sequence[BriefMissingInformation],
        questions: Sequence[ClarificationQuestion],
    ) -> ReadinessSummary:
        high_count = sum(
            1 for item in questions
            if item.priority.value == "HIGH"
        )
        understood = (
            f"{len(confirmed)} confirmed requirement(s) are supported by exact source evidence."
            if confirmed
            else "No requirements have been confirmed by exact source evidence."
        )
        unresolved = (
            f"{len(unclear)} unclear requirement(s), "
            f"{len(missing)} missing decision(s), and "
            f"{len(questions)} clarification question(s) remain."
        )

        if not original.strip():
            level = ReadinessLevel.NOT_READY
            assessment = "No project information is available, so the project is not implementation-ready."
        elif not confirmed and not unclear and not missing and not questions:
            level = ReadinessLevel.NOT_READY
            assessment = "No confirmed requirements or clarified scope are available, so the project is not implementation-ready."
        elif high_count or any(
            item.category in {"target_users", "project_scope", "required_features", "authentication", "payment_gateway", "acceptance_criteria"}
            for item in missing
        ):
            level = ReadinessLevel.NOT_READY
            assessment = "The project has blocking decisions or evidence gaps and is not implementation-ready."
        elif unclear or missing or questions:
            level = ReadinessLevel.PARTIALLY_READY
            assessment = "The project has useful confirmed information but remains partially ready until clarifications are resolved."
        else:
            level = ReadinessLevel.READY
            assessment = "No blocking gaps or unresolved clarification questions were detected."

        return ReadinessSummary(
            level=level,
            understood_summary=understood,
            unresolved_summary=unresolved,
            assessment=assessment,
            confirmed_requirement_count=len(confirmed),
            unclear_requirement_count=len(unclear),
            missing_information_count=len(missing),
            high_priority_question_count=high_count,
        )