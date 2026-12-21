import type { ReactNode } from "react";
import { Card } from "@/components/ui/card";
import { locateQuote } from "@/lib/offsets";
import type { ValidatedRequirement, VagueWordingFinding } from "@/types/analysis";

function highlightRanges(
  source: string,
  requirements: ValidatedRequirement[],
  vague: VagueWordingFinding[],
) {
  const ranges: Array<{ start: number; end: number; kind: "evidence" | "vague" }> = [];

  for (const requirement of requirements) {
    const evidence = requirement.evidence;
    const located = locateQuote(
      source,
      evidence.source_quote,
      evidence.start_offset,
      evidence.end_offset,
    );
    if (located) {
      ranges.push({ start: located.start, end: located.end, kind: "evidence" });
    }
  }

  for (const finding of vague) {
    const located = locateQuote(
      source,
      finding.source_phrase,
      finding.start_offset,
      finding.end_offset,
    );
    if (located) {
      ranges.push({ start: located.start, end: located.end, kind: "vague" });
    }
  }

  const sorted = ranges.sort(
    (a, b) =>
      a.start - b.start ||
      (a.kind === "evidence" ? -1 : 1) ||
      b.end - a.end,
  );
  const nonOverlapping: Array<{ start: number; end: number; kind: "evidence" | "vague" }> = [];
  let cursor = 0;
  for (const range of sorted) {
    if (range.start < cursor) continue;
    nonOverlapping.push(range);
    cursor = range.end;
  }
  return nonOverlapping;
}

export function OriginalRequestCard({
  originalRequest,
  requirements,
  vague,
}: {
  originalRequest: string;
  requirements: ValidatedRequirement[];
  vague: VagueWordingFinding[];
}) {
  const ranges = highlightRanges(originalRequest, requirements, vague);
  const pieces: ReactNode[] = [];
  let cursor = 0;

  for (const range of ranges) {
    if (range.start > cursor) pieces.push(originalRequest.slice(cursor, range.start));
    pieces.push(
      <mark
        key={`${range.start}-${range.end}-${range.kind}`}
        className={range.kind === "evidence"
          ? "rounded bg-green-100 px-0.5 text-green-900"
          : "rounded bg-purple-100 px-0.5 text-purple-900"}
      >
        {originalRequest.slice(range.start, range.end)}
      </mark>,
    );
    cursor = range.end;
  }
  if (cursor < originalRequest.length) pieces.push(originalRequest.slice(cursor));

  return (
    <Card>
      <div className="flex flex-wrap items-center justify-between gap-3">
        <h2 className="font-heading text-lg font-semibold">Original client request</h2>
        <div className="flex gap-3 text-xs text-muted-foreground">
          <span><span className="mr-1 inline-block h-2 w-2 rounded-full bg-green-500" />Evidence</span>
          <span><span className="mr-1 inline-block h-2 w-2 rounded-full bg-accent" />Vague wording</span>
        </div>
      </div>
      <p className="mt-3 whitespace-pre-wrap leading-7 text-muted-foreground">
        {pieces.length ? pieces : originalRequest}
      </p>
    </Card>
  );
}