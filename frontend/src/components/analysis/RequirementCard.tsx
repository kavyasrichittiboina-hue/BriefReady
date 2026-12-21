import { AlertTriangle, Quote } from "lucide-react";
import { ClassificationBadge } from "@/components/analysis/ClassificationBadge";
import { locateQuote } from "@/lib/offsets";
import type { ValidatedRequirement } from "@/types/analysis";

export function RequirementCard({
  requirement,
  originalRequest,
}: {
  requirement: ValidatedRequirement;
  originalRequest: string;
}) {
  const evidence = requirement.evidence;
  const range = locateQuote(
    originalRequest,
    evidence.source_quote,
    evidence.start_offset,
    evidence.end_offset,
  );
  const isConfirmed = requirement.classification === "CONFIRMED";

  return (
    <article
      className={`hover-lift relative overflow-hidden rounded-xl border bg-white/95 p-5 shadow-soft ${
        isConfirmed
          ? "border-emerald-200/80 hover:border-emerald-300"
          : "border-amber-200/85 hover:border-amber-300"
      }`}
    >
      <div
        className={`absolute inset-y-0 left-0 w-1 ${
          isConfirmed
            ? "bg-gradient-to-b from-emerald-400 to-teal-600"
            : "bg-gradient-to-b from-amber-400 to-orange-500"
        }`}
      />
      <div className="pl-1">
        <div className="flex flex-wrap items-start justify-between gap-3">
          <div>
            <p className="inline-flex rounded-full bg-muted/90 px-2.5 py-0.5 text-[11px] font-bold uppercase tracking-wider text-muted-foreground">
              {requirement.id} · {requirement.category.replaceAll("_", " ")}
            </p>
            <h3 className="mt-2 font-heading text-base font-bold text-primary">
              {requirement.description}
            </h3>
          </div>
          <ClassificationBadge classification={requirement.classification} />
        </div>

        <div className="mt-4 rounded-xl border border-indigo-100/80 bg-gradient-to-br from-indigo-50/55 via-white to-lavender/45 p-4">
          <div className="flex items-center gap-1.5 text-[11px] font-bold uppercase tracking-wider text-accent">
            <Quote className="h-3.5 w-3.5" aria-hidden="true" />
            <span>Evidence</span>
          </div>
          {evidence.is_exact_match && evidence.source_quote ? (
            <>
              <blockquote className="mt-2 border-l-2 border-accent pl-3 text-sm italic leading-6 text-foreground">
                “{evidence.source_quote}”
              </blockquote>
              {range && (
                <p className="mt-2.5 inline-flex rounded-md bg-white/90 px-2 py-0.5 font-mono text-[11px] font-medium text-muted-foreground shadow-sm ring-1 ring-indigo-100">
                  Source offsets: {evidence.start_offset}–{evidence.end_offset}
                </p>
              )}
            </>
          ) : (
            <p className="mt-2 text-sm text-muted-foreground">
              No verified source quotation is available.
            </p>
          )}
        </div>

        <p className="mt-3.5 text-sm leading-6 text-muted-foreground">
          {requirement.classification_reason}
        </p>

        {requirement.issues.length > 0 && (
          <ul className="mt-3.5 space-y-1.5 rounded-xl border border-amber-200/80 bg-amber-50/75 p-3.5 text-sm text-amber-900">
            {requirement.issues.map((issue) => (
              <li key={`${requirement.id}-${issue.code}`} className="flex items-start gap-2">
                <AlertTriangle
                  className="mt-0.5 h-4 w-4 shrink-0 text-amber-600"
                  aria-hidden="true"
                />
                <span>
                  <span className="font-semibold capitalize">
                    {issue.code.replaceAll("_", " ")}:
                  </span>{" "}
                  {issue.message}
                </span>
              </li>
            ))}
          </ul>
        )}
      </div>
    </article>
  );
}
