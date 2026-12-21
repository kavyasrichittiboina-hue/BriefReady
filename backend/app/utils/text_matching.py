"""Deterministic exact-substring matching and offset calculation utilities.

No fuzzy matching, case folding, or silent Unicode/whitespace normalization is
used when claiming an exact evidence match. All returned character offsets are
standard Python string indices (0-based start inclusive, end exclusive) against
the unchanged original source text.
"""

from __future__ import annotations

import re
from typing import Literal

from pydantic import BaseModel, Field

_WHITESPACE_RUN_RE = re.compile(r"\s+")


class EvidenceSpan(BaseModel):
    """Exact character location of a matched evidence quote in the source text."""

    start: int = Field(..., ge=0, description="0-based inclusive start character offset.")
    end: int = Field(..., gt=0, description="0-based exclusive end character offset.")
    quote: str = Field(..., description="Exact slice source[start:end].")
    occurrence_index: int = Field(
        ...,
        ge=0,
        description="0-based index when the same quote appears multiple times.",
    )


class ExactMatchResult(BaseModel):
    """Result of checking whether a quote exists verbatim in the original text."""

    matched: bool
    status: Literal["matched", "empty", "whitespace_only", "not_found"]
    quote: str | None = Field(
        default=None,
        description="Unchanged candidate quote supplied for verification.",
    )
    occurrence_count: int = Field(default=0, ge=0)
    spans: list[EvidenceSpan] = Field(default_factory=list)
    reason: str


def find_exact_occurrences(source: str, quote: str) -> list[EvidenceSpan]:
    """Find every exact character-for-character occurrence of `quote` in `source`.

    Advances by 1 character after each match so overlapping occurrences are also
    reported accurately. Uses Python string indices (end-exclusive).
    """
    if not source or not quote:
        return []

    spans: list[EvidenceSpan] = []
    search_from = 0
    occurrence_index = 0

    while True:
        idx = source.find(quote, search_from)
        if idx == -1:
            break
        end = idx + len(quote)
        spans.append(
            EvidenceSpan(
                start=idx,
                end=end,
                quote=source[idx:end],
                occurrence_index=occurrence_index,
            )
        )
        occurrence_index += 1
        search_from = idx + 1

    return spans


def _build_not_found_reason(source: str, quote: str) -> str:
    """Explain why an exact match failed without ever accepting a fuzzy match."""
    if quote.casefold() in source.casefold():
        return (
            "Evidence quote was not found verbatim in the original request; "
            "capitalization differs, and exact case matching is required."
        )

    collapsed_quote = _WHITESPACE_RUN_RE.sub(" ", quote).strip()
    collapsed_source = _WHITESPACE_RUN_RE.sub(" ", source)
    if collapsed_quote and collapsed_quote in collapsed_source:
        return (
            "Evidence quote was not found verbatim in the original request; "
            "whitespace differs, and exact matching is required."
        )

    return (
        "Evidence quote was not found as an exact substring in the original request "
        "(exact case, whitespace, and Unicode matching required)."
    )


def verify_exact_evidence(source: str, quote: str | None) -> ExactMatchResult:
    """Deterministically verify that `quote` occurs verbatim inside `source`."""
    if not isinstance(source, str):
        raise ValueError("Original request source text must be a string.")

    if quote is None or quote == "":
        return ExactMatchResult(
            matched=False,
            status="empty",
            quote=quote,
            occurrence_count=0,
            spans=[],
            reason="Evidence quote is empty or missing.",
        )

    if not isinstance(quote, str):
        raise ValueError("Evidence quote must be a string or None.")

    if not quote.strip():
        return ExactMatchResult(
            matched=False,
            status="whitespace_only",
            quote=quote,
            occurrence_count=0,
            spans=[],
            reason="Evidence quote contains only whitespace.",
        )

    spans = find_exact_occurrences(source, quote)
    if not spans:
        return ExactMatchResult(
            matched=False,
            status="not_found",
            quote=quote,
            occurrence_count=0,
            spans=[],
            reason=_build_not_found_reason(source, quote),
        )

    count = len(spans)
    if count == 1:
        reason = (
            f"Exact evidence quote verified at character offsets "
            f"[{spans[0].start}, {spans[0].end})."
        )
    else:
        reason = (
            f"Exact evidence quote verified ({count} occurrences found in the original "
            f"request; primary offset [{spans[0].start}, {spans[0].end}))."
        )

    return ExactMatchResult(
        matched=True,
        status="matched",
        quote=quote,
        occurrence_count=count,
        spans=spans,
        reason=reason,
    )
