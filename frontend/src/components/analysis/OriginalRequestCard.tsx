import { Lock } from "lucide-react";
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
        className={
          range.kind === "evidence"
            ? "rounded-md border border-emerald-200 bg-emerald-100/90 px-1 py-0.5 text-emerald-950"
            : "rounded-md border border-purple-200 bg-purple-100/90 px-1 py-0.5 text-purple-950"
        }
      >
        {originalRequest.slice(range.start, range.end)}
      </mark>,
    );
    cursor = range.end;
  }
  if (cursor < originalRequest.length) pieces.push(originalRequest.slice(cursor));

  return (
    <Card className="border-indigo-100/90 bg-gradient-to-br from-white via-white to-indigo-50/40">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div className="flex items-center gap-2.5">
          <span className="flex h-9 w-9 items-center justify-center rounded-xl bg-gradient-to-br from-[#0F1B3D] to-[#4F46E5] text-white shadow-sm">
            <Lock className="h-4 w-4" aria-hidden="true" />
          </span>
          <h2 className="font-heading text-lg font-bold text-primary">Original client request</h2>
        </div>
        <div className="flex flex-wrap gap-2 text-xs font-semibold">
          <span className="inline-flex items-center gap-1.5 rounded-full border border-emerald-200 bg-emerald-50 px-2.5 py-1 text-emerald-800">
            <span className="inline-block h-2 w-2 rounded-full bg-emerald-500" />
            Evidence
          </span>
          <span className="inline-flex items-center gap-1.5 rounded-full border border-purple-200 bg-purple-50 px-2.5 py-1 text-purple-800">
            <span className="inline-block h-2 w-2 rounded-full bg-accent" />
            Vague wording
          </span>
        </div>
      </div>
      <div className="mt-4 rounded-xl border border-indigo-100/80 bg-white/90 p-4 shadow-inner">
        <p className="whitespace-pre-wrap leading-7 text-foreground/90">
          {pieces.length ? pieces : originalRequest}
        </p>
      </div>
    </Card>
  );
}
