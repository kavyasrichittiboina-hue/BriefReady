import { Card } from "@/components/ui/card";
import type { MissingInformationFinding } from "@/types/analysis";

export function GapsPanel({ findings }: { findings: MissingInformationFinding[] }) {
  return (
    <Card>
      <h2 className="font-heading text-lg font-semibold">Missing information</h2>
      {findings.length === 0 ? (
        <p className="mt-3 text-sm text-muted-foreground">No contextual missing decisions were identified.</p>
      ) : (
        <div className="mt-4 space-y-3">
          {findings.map((finding) => (
            <article key={finding.id} className="rounded-lg border border-amber-300/70 p-4">
              <p className="text-xs font-semibold uppercase tracking-wide text-amber-800">
                {finding.category.replaceAll("_", " ")}
              </p>
              <p className="mt-1 font-semibold">{finding.description}</p>
              <p className="mt-2 text-sm text-muted-foreground">{finding.reason}</p>
              <p className="mt-2 text-sm font-medium text-foreground">{finding.clarification_question}</p>
            </article>
          ))}
        </div>
      )}
    </Card>
  );
}