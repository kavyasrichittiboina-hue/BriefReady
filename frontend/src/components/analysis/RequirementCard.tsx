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

  return (
    <article className="rounded-xl border border-border bg-card p-5">
      <div className="flex flex-wrap items-start justify-between gap-3">
        <div>
          <p className="text-xs font-semibold uppercase tracking-wide text-muted-foreground">
            {requirement.id} · {requirement.category.replaceAll("_", " ")}
          </p>
          <h3 className="mt-1 font-heading text-base font-semibold">{requirement.description}</h3>
        </div>
        <ClassificationBadge classification={requirement.classification} />
      </div>

      <div className="mt-4 rounded-lg bg-muted/60 p-4">
        <p className="text-xs font-semibold uppercase tracking-wide text-muted-foreground">
          Evidence
        </p>
        {evidence.is_exact_match && evidence.source_quote ? (
          <>
            <blockquote className="mt-2 border-l-2 border-accent pl-3 text-sm italic text-foreground">
              “{evidence.source_quote}”
            </blockquote>
            {range && (
              <p className="mt-2 text-xs text-muted-foreground">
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

      <p className="mt-3 text-sm leading-6 text-muted-foreground">
        {requirement.classification_reason}
      </p>

      {requirement.issues.length > 0 && (
        <ul className="mt-3 space-y-1 text-sm text-amber-800">
          {requirement.issues.map((issue) => (
            <li key={`${requirement.id}-${issue.code}`}>
              <span className="font-semibold">{issue.code.replaceAll("_", " ")}:</span>{" "}
              {issue.message}
            </li>
          ))}
        </ul>
      )}
    </article>
  );
}