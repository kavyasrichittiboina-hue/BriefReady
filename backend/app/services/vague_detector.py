"""Deterministic vague wording detection from exact original source text."""

from __future__ import annotations

import re
from dataclasses import dataclass

from app.schemas.findings import GapDetectionResult, VagueFindingCategory, VagueWordingFinding


@dataclass(frozen=True)
class VagueRule:
    phrase: str
    category: VagueFindingCategory
    description: str
    reason: str
    question: str


RULES: tuple[VagueRule, ...] = (
    VagueRule("modern design", VagueFindingCategory.DESIGN, "A subjective design preference is not measurable.",
              "Modern design does not define concrete visual, accessibility, or acceptance standards.",
              "What visual style, references, accessibility standards, and design acceptance criteria should be used?"),
    VagueRule("modern", VagueFindingCategory.DESIGN, "A subjective modernity qualifier needs clarification.",
              "Modern does not specify a style, technology baseline, or measurable visual standard.",
              "What does modern mean in this context, and how should it be measured?"),
    VagueRule("user-friendly interface", VagueFindingCategory.USABILITY, "The interface usability goal is subjective.",
              "User-friendly requires defined users, tasks, and usability targets.",
              "Which users and key tasks should be supported, and what usability targets should be met?"),
    VagueRule("easy to use", VagueFindingCategory.USABILITY, "Ease of use is not quantified.",
              "The phrase does not define completion rates, training time, or other usability measures.",
              "Which actions should be easy, and what measurable usability outcome is expected?"),
    VagueRule("good performance", VagueFindingCategory.PERFORMANCE, "A performance requirement is not measurable.",
              "Good gives no latency, throughput, load, or timing threshold.",
              "What response-time, throughput, and concurrency targets should the system meet?"),
    VagueRule("fast loading", VagueFindingCategory.PERFORMANCE, "Loading speed is not quantified.",
              "Fast does not state a threshold or measurement condition.",
              "What page or asset load time should be achieved, and under which network and device conditions?"),
    VagueRule("fast", VagueFindingCategory.PERFORMANCE, "A speed expectation is not quantified.",
              "Fast requires an explicit metric and target.",
              "What measurable response or processing time is required?"),
    VagueRule("secure system", VagueFindingCategory.SECURITY, "The security objective is too general.",
              "Secure does not specify threats, controls, compliance, or verification methods.",
              "Which security risks, controls, compliance standards, and testing requirements apply?"),
    VagueRule("secure", VagueFindingCategory.SECURITY, "A security expectation needs specific controls.",
              "The term does not establish a threat model or measurable security requirement.",
              "What security requirements, controls, and verification methods should apply?"),
    VagueRule("scalable platform", VagueFindingCategory.SCALABILITY, "Scalability is not expressed with targets.",
              "The phrase provides no capacity, growth, or scaling thresholds.",
              "What user, traffic, storage, or transaction growth should the platform support?"),
    VagueRule("scalable", VagueFindingCategory.SCALABILITY, "A scalability goal lacks capacity targets.",
              "The term does not state expected load or scaling boundaries.",
              "What load and growth should the system handle, and how should it scale?"),
    VagueRule("high quality", VagueFindingCategory.QUALITY, "Quality is subjective without acceptance measures.",
              "The phrase does not define defect, reliability, or quality criteria.",
              "What measurable quality, reliability, testing, and acceptance criteria should apply?"),
    VagueRule("attractive UI", VagueFindingCategory.DESIGN, "Visual attractiveness is subjective.",
              "The phrase needs references and measurable design or accessibility expectations.",
              "What visual examples or design standards should guide the UI, and what should be accepted?"),
    VagueRule("seamless experience", VagueFindingCategory.EXPERIENCE, "A seamless experience is not operationally defined.",
              "The phrase does not identify journeys, failure cases, or success measures.",
              "Which end-to-end journeys should be seamless, and what measurable behavior is required?"),
)


class VagueDetector:
    """Detect an explicit catalog of vague phrases from exact source substrings."""

    def __init__(self, rules: tuple[VagueRule, ...] | None = None) -> None:
        self._rules = rules if rules is not None else RULES

    def detect(self, original_request: str) -> GapDetectionResult:
        if not isinstance(original_request, str):
            raise ValueError("original_request must be a string.")
        if not original_request or not original_request.strip():
            return GapDetectionResult(original_request=original_request)

        findings: list[VagueWordingFinding] = []
        seen: set[tuple[str, int, int]] = set()
        number = 1

        for rule in self._rules:
            pattern = re.compile(rf"(?<!\w){re.escape(rule.phrase)}(?!\w)", re.IGNORECASE)
            for match in pattern.finditer(original_request):
                exact = original_request[match.start():match.end()]
                key = (exact.casefold(), match.start(), match.end())
                if key in seen:
                    continue
                seen.add(key)
                findings.append(VagueWordingFinding(
                    id=f"VAGUE-{number:03d}",
                    category=rule.category,
                    source_phrase=exact,
                    description=rule.description,
                    reason=rule.reason,
                    clarification_question=rule.question,
                    start_offset=match.start(),
                    end_offset=match.end(),
                ))
                number += 1

        findings.sort(
            key=lambda item: (
                item.start_offset if item.start_offset is not None else 0,
                -(item.end_offset - item.start_offset)
                if item.start_offset is not None and item.end_offset is not None
                else 0,
            )
        )
        deduplicated: list[VagueWordingFinding] = []
        for finding in findings:
            start = finding.start_offset
            end = finding.end_offset
            overlaps_kept_finding = (
                start is not None
                and end is not None
                and any(
                    other.start_offset is not None
                    and other.end_offset is not None
                    and start < other.end_offset
                    and end > other.start_offset
                    for other in deduplicated
                )
            )
            if overlaps_kept_finding:
                continue
            deduplicated.append(finding)
        for index, finding in enumerate(deduplicated, start=1):
            finding.id = f"VAGUE-{index:03d}"
        return GapDetectionResult(original_request=original_request, vague_findings=deduplicated)

    analyze = detect
    detect_vague_wording = detect