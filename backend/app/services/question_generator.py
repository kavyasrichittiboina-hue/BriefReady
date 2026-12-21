"""Deterministic clarification question orchestration for BriefReady.

This service combines evidence, vague-language, and missing-information findings.
It performs no Gemini or external API calls.
"""

from __future__ import annotations

import re
from collections.abc import Sequence

from app.schemas.findings import (
    ClarificationPriority,
    ClarificationQuestion,
    ClarificationQuestionResult,
    GapDetectionResult,
)
from app.schemas.requirement import (
    EvidenceValidationResult,
    ExtractedRequirement,
    RequirementClassification,
    RequirementExtractionResult,
)


_MISSING_HIGH = {
    "target_users",
    "project_scope",
    "required_features",
    "authentication",
    "payment_gateway",
    "acceptance_criteria",
}
_MISSING_MEDIUM = {
    "integrations",
    "performance",
    "security",
    "platform",
    "data_storage",
}
_MISSING_LOW = {"delivery_timeline", "budget", "other"}


class QuestionGenerator:
    """Combine Phase 4-6 findings into prioritized, de-duplicated questions."""

    def generate(
        self,
        original_request: str = "",
        extraction_result: RequirementExtractionResult | None = None,
        evidence_validation: EvidenceValidationResult | None = None,
        gap_detection: GapDetectionResult | None = None,
        vague_findings: Sequence[object] | None = None,
        missing_decisions: Sequence[object] | None = None,
        *,
        evidence_result: EvidenceValidationResult | None = None,
        gap_result: GapDetectionResult | None = None,
    ) -> ClarificationQuestionResult:
        """Generate a deterministic result.

        Positional or keyword Phase 5/6 result objects are accepted. Unsupported
        optional values are ignored safely rather than fabricated into evidence.
        """
        if not isinstance(original_request, str):
            if isinstance(original_request, EvidenceValidationResult):
                evidence_validation = evidence_validation or original_request
                original_request = original_request.original_request
            elif isinstance(original_request, RequirementExtractionResult):
                extraction_result = extraction_result or original_request
                original_request = original_request.original_request
            elif isinstance(original_request, GapDetectionResult):
                gap_detection = gap_detection or original_request
                original_request = original_request.original_request
            else:
                raise ValueError("original_request must be a string.")

        if evidence_result is not None:
            evidence_validation = evidence_result
        if gap_result is not None:
            gap_detection = gap_result

        if isinstance(extraction_result, EvidenceValidationResult):
            if isinstance(evidence_validation, GapDetectionResult) and gap_detection is None:
                gap_detection = evidence_validation
                evidence_validation = extraction_result
            elif evidence_validation is None:
                evidence_validation = extraction_result
            elif isinstance(evidence_validation, EvidenceValidationResult):
                evidence_validation = evidence_validation
            extraction_result = None
        if isinstance(extraction_result, GapDetectionResult):
            gap_detection = gap_detection or extraction_result
            extraction_result = None
        if isinstance(evidence_validation, GapDetectionResult):
            gap_detection = gap_detection or evidence_validation
            evidence_validation = None
        if isinstance(original_request, (EvidenceValidationResult, RequirementExtractionResult, GapDetectionResult)):
            if isinstance(original_request, EvidenceValidationResult):
                evidence_validation = evidence_validation or original_request
            elif isinstance(original_request, RequirementExtractionResult):
                extraction_result = extraction_result or original_request
            elif isinstance(original_request, GapDetectionResult):
                gap_detection = gap_detection or original_request
            original_request = ""

        if evidence_validation is not None:
            original_request = evidence_validation.original_request or original_request
        elif extraction_result is not None:
            original_request = extraction_result.original_request or original_request
        elif gap_detection is not None:
            original_request = gap_detection.original_request or original_request

        candidates: list[dict[str, object]] = []

        if evidence_validation is not None:
            for item in evidence_validation.validated_requirements:
                if item.classification != RequirementClassification.UNCLEAR:
                    continue
                source_phrase, start, end = self._validated_source(
                    original_request,
                    item.evidence.source_quote,
                    item.evidence.start_offset,
                    item.evidence.end_offset,
                )
                has_invalid_evidence = not item.evidence.is_exact_match or source_phrase is None
                if has_invalid_evidence:
                    question = self._requirement_evidence_question(item.description)
                    priority = ClarificationPriority.HIGH
                    reason = "This requirement has no verified source evidence."
                else:
                    question = self._unclear_requirement_question(
                        item.description,
                        source_phrase,
                    )
                    priority = (
                        ClarificationPriority.HIGH
                        if item.category.value in {"technical", "constraint", "business"}
                        else ClarificationPriority.MEDIUM
                    )
                    reason = "The requirement is unclear or incomplete."
                candidates.append({
                    "question": question,
                    "priority": priority,
                    "category": "unclear_requirement",
                    "reason": reason,
                    "requirement_ids": [item.id],
                    "finding_ids": [item.id],
                    "source_phrase": source_phrase,
                    "start": start,
                    "end": end,
                    "missing": False,
                })

        elif extraction_result is not None:
            for item in extraction_result.requirements:
                source_phrase = item.evidence_quote if (
                    item.evidence_quote
                    and item.evidence_quote in original_request
                ) else None
                if source_phrase is None:
                    candidates.append({
                        "question": self._requirement_evidence_question(item.description),
                        "priority": ClarificationPriority.HIGH,
                        "category": "unclear_requirement",
                        "reason": "This extracted requirement has no verified source evidence.",
                        "requirement_ids": [item.id],
                        "finding_ids": [item.id],
                        "source_phrase": None,
                        "start": None,
                        "end": None,
                        "missing": False,
                    })

        if gap_detection is not None:
            for finding in gap_detection.vague_findings:
                source_phrase, start, end = self._validated_source(
                    original_request,
                    finding.source_phrase,
                    finding.start_offset,
                    finding.end_offset,
                )
                candidates.append({
                    "question": finding.clarification_question,
                    "priority": self._vague_priority(finding.category.value),
                    "category": "vague_wording",
                    "reason": finding.reason,
                    "requirement_ids": (
                        [finding.related_requirement_id]
                        if hasattr(finding, "related_requirement_id")
                        and getattr(finding, "related_requirement_id")
                        else []
                    ),
                    "finding_ids": [finding.id],
                    "source_phrase": source_phrase,
                    "start": start,
                    "end": end,
                    "missing": False,
                })
            for finding in gap_detection.missing_decisions:
                candidates.append({
                    "question": finding.clarification_question,
                    "priority": self._missing_priority(
                        str(finding.category.value),
                        original_request,
                        finding.reason,
                    ),
                    "category": str(finding.category.value),
                    "reason": finding.reason,
                    "requirement_ids": (
                        [finding.related_requirement_id]
                        if finding.related_requirement_id
                        else []
                    ),
                    "finding_ids": [finding.id],
                    "source_phrase": None,
                    "start": None,
                    "end": None,
                    "missing": True,
                })

        for finding in vague_findings or []:
            if not hasattr(finding, "clarification_question"):
                continue
            source_phrase, start, end = self._validated_source(
                original_request,
                getattr(finding, "source_phrase", None),
                getattr(finding, "start_offset", None),
                getattr(finding, "end_offset", None),
            )
            candidates.append({
                "question": finding.clarification_question,
                "priority": self._vague_priority(
                    getattr(getattr(finding, "category", None), "value", "unclear_requirement")
                ),
                "category": "vague_wording",
                "reason": getattr(finding, "reason", "The wording needs clarification."),
                "requirement_ids": [],
                "finding_ids": [getattr(finding, "id", "")],
                "source_phrase": source_phrase,
                "start": start,
                "end": end,
                "missing": False,
            })

        for finding in missing_decisions or []:
            if not hasattr(finding, "clarification_question"):
                continue
            question_text = getattr(finding, "clarification_question", None)
            if not isinstance(question_text, str) or not question_text.strip():
                continue
            category_value = getattr(finding, "category", "other")
            category = getattr(category_value, "value", str(category_value).lower())
            candidates.append({
                "question": question_text,
                "priority": self._missing_priority(
                    category,
                    original_request,
                    getattr(finding, "reason", ""),
                ),
                "category": category,
                "reason": getattr(finding, "reason", "This project decision was not specified."),
                "requirement_ids": (
                    [finding.related_requirement_id]
                    if getattr(finding, "related_requirement_id", None)
                    else []
                ),
                "finding_ids": [getattr(finding, "id", "")],
                "source_phrase": None,
                "start": None,
                "end": None,
                "missing": True,
            })

        merged = self._merge(candidates)
        for index, question in enumerate(merged, start=1):
            question.id = f"Q-{index:03d}"

        counts = {
            ClarificationPriority.HIGH: 0,
            ClarificationPriority.MEDIUM: 0,
            ClarificationPriority.LOW: 0,
        }
        for question in merged:
            counts[question.priority] += 1

        priority_rank = {
            ClarificationPriority.HIGH: 0,
            ClarificationPriority.MEDIUM: 1,
            ClarificationPriority.LOW: 2,
        }
        merged.sort(key=lambda item: (
            priority_rank[item.priority],
            item.id,
        ))
        for index, question in enumerate(merged, start=1):
            question.id = f"Q-{index:03d}"

        return ClarificationQuestionResult(
            original_request=original_request,
            questions=merged,
            high_count=counts[ClarificationPriority.HIGH],
            medium_count=counts[ClarificationPriority.MEDIUM],
            low_count=counts[ClarificationPriority.LOW],
        )

    generate_questions = generate
    orchestrate = generate

    @staticmethod
    def _validated_source(
        original_request: str,
        source_phrase: str | None,
        start: int | None,
        end: int | None,
    ) -> tuple[str | None, int | None, int | None]:
        if not source_phrase or not isinstance(start, int) or not isinstance(end, int):
            return None, None, None
        if start < 0 or end <= start:
            return None, None, None
        if end > len(original_request):
            return None, None, None
        if original_request[start:end] != source_phrase:
            return None, None, None
        return source_phrase, start, end

    @staticmethod
    def _unclear_requirement_question(description: str, source_phrase: str | None) -> str:
        cleaned = description.strip().rstrip(".")
        if source_phrase:
            return f"What exact measurable or observable detail should be used for this requirement: '{source_phrase}'?"
        return f"What exact measurable or observable detail should define the requirement '{cleaned}'?"

    @staticmethod
    def _requirement_evidence_question(description: str) -> str:
        cleaned = description.strip().rstrip(".")
        return f"What exact information in the original request should be used to confirm '{cleaned}'?"

    @staticmethod
    def _vague_priority(category: str) -> ClarificationPriority:
        if category in {"security"}:
            return ClarificationPriority.MEDIUM
        if category in {"quality", "usability", "experience", "design"}:
            return ClarificationPriority.LOW
        return ClarificationPriority.MEDIUM

    @staticmethod
    def _missing_priority(
        category: str,
        original_request: str = "",
        reason: str = "",
    ) -> ClarificationPriority:
        context = f"{original_request} {reason}".casefold()
        critical_markers = (
            "hard deadline",
            "firm deadline",
            "fixed budget",
            "must",
            "mandatory",
            "non-negotiable",
            "required for launch",
            "contract",
        )
        if category in {"delivery_timeline", "budget"} and any(
            marker in context for marker in critical_markers
        ):
            return ClarificationPriority.HIGH
        if category in _MISSING_HIGH:
            return ClarificationPriority.HIGH
        if category in _MISSING_MEDIUM:
            return ClarificationPriority.MEDIUM
        return ClarificationPriority.LOW

    @staticmethod
    def _normalize_question(question: str) -> str:
        return re.sub(r"\s+", " ", question.strip().casefold())

    def _merge(
        self,
        candidates: list[dict[str, object]],
    ) -> list[ClarificationQuestion]:
        merged: dict[str, ClarificationQuestion] = {}
        rank = {
            ClarificationPriority.HIGH: 0,
            ClarificationPriority.MEDIUM: 1,
            ClarificationPriority.LOW: 2,
        }

        for candidate in candidates:
            question_text = str(candidate["question"]).strip()
            if not question_text:
                continue
            category = str(candidate["category"])
            missing = bool(candidate["missing"])
            exact_key = self._normalize_question(question_text)
            key = f"missing:{exact_key}" if missing else f"source:{exact_key}"

            existing = merged.get(key)
            if existing is None:
                source_phrase = candidate["source_phrase"] if isinstance(candidate["source_phrase"], str) else None
                start = candidate["start"] if isinstance(candidate["start"], int) else None
                end = candidate["end"] if isinstance(candidate["end"], int) else None
                finding_ids = sorted(
                    str(value) for value in candidate["finding_ids"] if str(value)
                )
                requirement_ids = sorted(
                    dict.fromkeys(
                        str(value) for value in candidate["requirement_ids"] if str(value)
                    )
                )
                merged[key] = ClarificationQuestion(
                    id="Q-TEMP",
                    question=question_text,
                    priority=candidate["priority"],  # type: ignore[arg-type]
                    category=category,
                    reason=str(candidate["reason"]),
                    related_requirement_ids=requirement_ids,
                    related_finding_ids=finding_ids,
                    source_phrase=source_phrase,
                    start_offset=start,
                    end_offset=end,
                    missing_information=missing,
                )
                continue

            existing_priority = existing.priority
            candidate_priority = candidate["priority"]
            if rank[candidate_priority] < rank[existing_priority]:  # type: ignore[index]
                existing.priority = candidate_priority  # type: ignore[assignment]
            existing.related_requirement_ids = sorted(set(existing.related_requirement_ids).union(
                str(value) for value in candidate["requirement_ids"] if str(value)
            ))
            existing.related_finding_ids = sorted(set(existing.related_finding_ids).union(
                str(value) for value in candidate["finding_ids"] if str(value)
            ))

        return list(merged.values())