"""Context-aware detection of potentially missing project decisions."""

from __future__ import annotations

import re
from collections.abc import Sequence

from app.schemas.findings import (
    GapDetectionResult,
    MissingInformationCategory,
    MissingInformationFinding,
)
from app.schemas.requirement import ExtractedRequirement
from app.services.vague_detector import VagueDetector


class GapDetector:
    """Detect only contextually relevant decisions absent from the source request."""

    def __init__(self, vague_detector: VagueDetector | None = None) -> None:
        self._vague_detector = vague_detector or VagueDetector()

    @staticmethod
    def _contains(text: str, patterns: Sequence[str] | str) -> bool:
        if isinstance(patterns, str):
            patterns = (patterns,)
        lowered = text.casefold()
        return any(re.search(pattern, lowered, re.IGNORECASE) for pattern in patterns)

    def detect(
        self,
        original_request: str,
        requirements: Sequence[ExtractedRequirement] | None = None,
    ) -> GapDetectionResult:
        if not isinstance(original_request, str):
            raise ValueError("original_request must be a string.")

        vague_result = self._vague_detector.detect(original_request)
        if not original_request or not original_request.strip():
            return vague_result

        text = original_request
        lowered = text.casefold()
        requirement_text = " ".join(
            item.evidence_quote
            for item in (requirements or [])
            if item.evidence_quote and item.evidence_quote in original_request
        ).casefold()
        combined = f"{lowered} {requirement_text}"

        def _add(
            findings: list[MissingInformationFinding],
            category: MissingInformationCategory,
            description: str,
            reason: str,
            question: str,
            trigger: str | None = None,
        ) -> None:
            start: int | None = None
            end: int | None = None
            if trigger:
                match = re.search(re.escape(trigger), text, re.IGNORECASE)
                if match:
                    start, end = match.start(), match.end()
                    trigger = text[start:end]
            if any(item.category == category for item in findings):
                return
            findings.append(MissingInformationFinding(
                id=f"Missing-{len(findings) + 1:03d}",
                category=category,
                description=description,
                reason=reason,
                clarification_question=question,
                source_phrase=trigger if trigger else None,
                start_offset=start,
                end_offset=end,
            ))

        missing: list[MissingInformationFinding] = []

        build_action = self._contains(combined, (
            r"\b(build|create|develop|make|design)\b",
        ))
        project_noun = self._contains(combined, (
            r"\b(app|application|website|portal|dashboard|platform|store|system|tool|software|service)\b",
        ))
        build_project = build_action and project_noun
        has_audience = self._contains(combined, (
            r"\b(targeting|used by|users?|customers?|clients?|students?|employees?|parents?|teachers?|buyers?|owners?|patients?|team|teams|enterprise|organization|organisation|audience)\b",
        ))
        if build_project and not has_audience:
            _add(missing, MissingInformationCategory.TARGET_USERS,
                 "The intended target users or audience are not stated.",
                 "Planning, UX scope, permissions, and launch priorities depend on who will use the project.",
                 "Who are the intended users or customers, and are there different roles or priority audiences?")

        has_detailed_features = self._contains(combined, (
            r"\b(add|allow|support|manage|track|search|export|download|upload|login|sign in|payment|pay|checkout|notify|report|dashboard)\b",
        ))
        if build_project and not has_detailed_features:
            _add(missing, MissingInformationCategory.PROJECT_SCOPE,
                 "The project scope is not sufficiently bounded.",
                 "A broad build request can hide major differences in effort, deliverables, and dependencies.",
                 "What are the must-have deliverables and which capabilities are explicitly out of scope?")
            _add(missing, MissingInformationCategory.REQUIRED_FEATURES,
                 "Required features or core workflows are not specified.",
                 "Feature details are needed to estimate implementation work and acceptance.",
                 "Which user workflows and must-have features should the first release include?")

        auth_context = self._contains(combined, (
            r"\b(login|log in|sign in|authentication|auth|account|accounts|registered users?)\b",
        ))
        auth_specific = self._contains(combined, (
            r"\b(oauth|sso|saml|mfa|2fa|passwordless|jwt|role-based|rbac|google auth|microsoft auth)\b",
        ))
        if auth_context and not auth_specific:
            _add(missing, MissingInformationCategory.AUTHENTICATION,
                 "Authentication behavior or provider is not sufficiently specified.",
                 "Sign-in behavior affects security, user management, identity providers, and implementation.",
                 "Which authentication method and account roles should be supported?",
                 "login" if "login" in lowered else ("sign in" if "sign in" in lowered else None))

        payment_context = self._contains(combined, (
            r"\b(payment|checkout|billing|subscription|store|ecommerce|e-commerce)\b",
        ))
        payment_specific = self._contains(combined, (
            r"\b(stripe|paypal|razorpay|square|braintree|adyen|payment gateway|card processor)\b",
        ))
        if payment_context and not payment_specific:
            _add(missing, MissingInformationCategory.PAYMENT_GATEWAY,
                 "A payment gateway or billing decision is not established.",
                 "Payment provider, currencies, taxes, refunds, and compliance affect the architecture.",
                 "Which payment provider and checkout, currency, refund, and subscription rules should apply?",
                 "payment" if "payment" in lowered else ("checkout" if "checkout" in lowered else None))

        integration_context = self._contains(combined, (
            r"\b(integrate|integration|third-party|third party|api|sync|synchronise|synchronize)\b",
        ))
        integration_specific = self._contains(combined, (
            r"\b(stripe|paypal|salesforce|slack|google|microsoft|sap|twilio|sendgrid|hubspot|shopify)\b",
        ))
        if integration_context and not integration_specific:
            _add(missing, MissingInformationCategory.INTEGRATIONS,
                 "External integrations are named or implied but not sufficiently specified.",
                 "Integration endpoints, ownership, data flow, and failure behavior affect planning.",
                 "Which systems must integrate, what data will move between them, and who owns each integration?")

        performance_context = self._contains(combined, (
            r"\b(fast|good performance|fast loading|response time|latency|throughput|concurrent|scalable)\b",
        ))
        performance_specific = self._contains(combined, (
            r"\b\d+\s*(ms|milliseconds|seconds?|minutes?|rps|qps|requests? per second|concurrent users?|users?)\b",
        ))
        if performance_context and not performance_specific:
            _add(missing, MissingInformationCategory.PERFORMANCE,
                 "Specific performance expectations are missing.",
                 "Response, load, and concurrency targets affect infrastructure and validation.",
                 "What measurable response time, throughput, and user/concurrency limits are required?",
                 "fast" if "fast" in lowered else ("performance" if "performance" in lowered else None))

        security_context = self._contains(combined, (r"\b(secure|security|encrypted|encryption|privacy|gdpr|hipaa)\b",))
        security_specific = self._contains(combined, (
            r"\b(aes|tls|https|gdpr|hipaa|soc 2|pci|encryption at rest|encryption in transit|penetration test)\b",
        ))
        if security_context and not security_specific:
            _add(missing, MissingInformationCategory.SECURITY,
                 "Security controls and verification requirements are not specific.",
                 "Security standards determine architecture, development controls, testing, and compliance.",
                 "Which security standards, controls, privacy rules, and verification tests apply?",
                 "secure" if "secure" in lowered else ("security" if "security" in lowered else None))

        platform_context = self._contains(combined, r"\b(app|application|mobile|desktop|website|web app|platform)\b")
        platform_specific = self._contains(combined, (
            r"\b(web|browser|ios|android|windows|macos|linux|cross-platform|cross platform|responsive|desktop|mobile)\b",
        ))
        if platform_context and not platform_specific:
            _add(missing, MissingInformationCategory.PLATFORM,
                 "The target platform or supported devices are not stated.",
                 "Platform choice affects technology, testing, responsive behavior, and distribution.",
                 "Which platforms, devices, browsers, and operating systems must be supported?")

        storage_context = self._contains(combined, r"\b(database|storage|persist|save data|store data|data)\b")
        storage_specific = self._contains(combined, (
            r"\b(postgres(?:ql)?|mysql|sql server|mongodb|dynamodb|redis|firebase|sqlite|s3|cloud storage)\b",
        ))
        if storage_context and not storage_specific:
            _add(missing, MissingInformationCategory.DATA_STORAGE,
                 "Data storage technology or retention behavior is not specified.",
                 "Storage choice affects retention, backups, privacy, querying, and infrastructure.",
                 "What records must be stored, for how long, and with which database or retention constraints?",
                 "database" if "database" in lowered else ("storage" if "storage" in lowered else None))

        timeline_context = self._contains(combined, r"\b(deadline|timeline|delivery date|launch date|deliver by|due date|by \w+|as soon)\b")
        timeline_specific = self._contains(combined, (
            r"\b(january|february|march|april|may|june|july|august|september|october|november|december|\d{1,2}[/-]\d{1,2}[/-]\d{2,4}|\d+\s*(days?|weeks?|months?))\b",
        ))
        if timeline_context and not timeline_specific:
            _add(missing, MissingInformationCategory.DELIVERY_TIMELINE,
                 "A delivery timeline or launch date is not established.",
                 "Schedule commitments affect resourcing, sequencing, and risk management.",
                 "What delivery date or milestone schedule is required?",
                 "deadline" if "deadline" in lowered else None)

        budget_context = self._contains(combined, r"\b(budget|cost|spending|afford)\b")
        budget_specific = self._contains(combined, r"([$€£]\s?\d[\d,.]*|\b\d[\d,.]*\s*(usd|eur|gbp|dollars?|euros?|pounds?)\b)")
        if budget_context and not budget_specific:
            _add(missing, MissingInformationCategory.BUDGET,
                 "The available budget or cost constraint is not quantified.",
                 "Budget boundaries affect architecture, vendor choices, scope, and delivery options.",
                 "What is the total budget or approved cost range, including one-time and recurring costs?",
                 "budget" if "budget" in lowered else None)

        acceptance_context = self._contains(combined, r"\b(acceptance criteria|definition of done|sign-off|uat|acceptance testing)\b")
        acceptance_specific = self._contains(combined, r"\b(must|shall|pass|successful|accepted when|test case|measurable|observable)\b")
        if acceptance_context and not acceptance_specific:
            _add(missing, MissingInformationCategory.ACCEPTANCE_CRITERIA,
                 "Acceptance criteria are not concrete enough to verify completion.",
                 "Unclear completion rules can create disputes and incomplete delivery.",
                 "What observable outcomes or test cases must pass for each deliverable to be accepted?")

        return GapDetectionResult(
            original_request=original_request,
            vague_findings=vague_result.vague_findings,
            missing_decisions=missing,
        )

    analyze = detect
    detect_gaps = detect
    detect_missing_decisions = detect