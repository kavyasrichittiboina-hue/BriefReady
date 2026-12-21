import { AlertCircle } from "lucide-react";
import { Card } from "@/components/ui/card";
import type { MissingInformationFinding } from "@/types/analysis";

export function GapsPanel({ findings }: { findings: MissingInformationFinding[] }) {
  return (
    <Card className="border-amber-200/75 bg-gradient-to-br from-amber-50/45 via-white to-white">
      <div className="flex items-center justify-between gap-2">
        <div className="flex items-center gap-2.5">
          <span className="flex h-9 w-9 items-center justify-center rounded-xl bg-gradient-to-br from-amber-500 to-orange-500 text-white shadow-sm">
            <AlertCircle className="h-4 w-4" aria-hidden="true" />
          </span>
          <h2 className="font-heading text-lg font-bold text-primary">Missing information</h2>
        </div>
        <span className="rounded-full border border-amber-200 bg-amber-100/80 px-2.5 py-0.5 text-xs font-bold text-amber-800">
          {findings.length}
        </span>
      </div>

      {findings.length === 0 ? (
        <p className="mt-4 rounded-xl border border-dashed border-amber-200/80 bg-white/60 px-4 py-6 text-center text-sm text-muted-foreground">
          No contextual missing decisions were identified.
        </p>
      ) : (
        <div className="mt-4 space-y-3">
          {findings.map((finding) => (
            <article
              key={finding.id}
              className="hover-lift rounded-xl border border-amber-200/85 bg-white/95 p-4 shadow-sm hover:border-amber-300"
            >
              <p className="inline-flex rounded-full bg-amber-100/90 px-2.5 py-0.5 text-[11px] font-bold uppercase tracking-wider text-amber-800">
                {finding.category.replaceAll("_", " ")}
              </p>
              <p className="mt-2 font-semibold text-primary">{finding.description}</p>
              <p className="mt-1.5 text-sm leading-6 text-muted-foreground">{finding.reason}</p>
              <p className="mt-2.5 rounded-lg bg-amber-50/85 px-3 py-2 text-sm font-medium text-amber-950">
                {finding.clarification_question}
              </p>
            </article>
          ))}
        </div>
      )}
    </Card>
  );
}
