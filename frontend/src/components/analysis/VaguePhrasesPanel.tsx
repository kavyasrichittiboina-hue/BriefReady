import { FileSearch } from "lucide-react";
import { Card } from "@/components/ui/card";
import type { VagueWordingFinding } from "@/types/analysis";

export function VaguePhrasesPanel({ findings }: { findings: VagueWordingFinding[] }) {
  return (
    <Card className="border-violet-200/75 bg-gradient-to-br from-violet-50/50 via-white to-white">
      <div className="flex items-center justify-between gap-2">
        <div className="flex items-center gap-2.5">
          <span className="flex h-9 w-9 items-center justify-center rounded-xl bg-gradient-to-br from-violet-500 to-purple-600 text-white shadow-sm">
            <FileSearch className="h-4 w-4" aria-hidden="true" />
          </span>
          <h2 className="font-heading text-lg font-bold text-primary">Vague wording</h2>
        </div>
        <span className="rounded-full border border-violet-200 bg-violet-100/80 px-2.5 py-0.5 text-xs font-bold text-violet-800">
          {findings.length}
        </span>
      </div>

      {findings.length === 0 ? (
        <p className="mt-4 rounded-xl border border-dashed border-violet-200/80 bg-white/60 px-4 py-6 text-center text-sm text-muted-foreground">
          No vague phrases were identified.
        </p>
      ) : (
        <div className="mt-4 space-y-3">
          {findings.map((finding) => (
            <article
              key={finding.id}
              className="hover-lift rounded-xl border border-purple-200/80 bg-white/95 p-4 shadow-sm hover:border-purple-300"
            >
              <p className="inline-flex rounded-md bg-purple-100/85 px-2.5 py-1 text-sm font-bold text-purple-950">
                “{finding.source_phrase}”
              </p>
              <p className="mt-2.5 text-sm leading-6 text-muted-foreground">{finding.reason}</p>
              <p className="mt-2.5 rounded-lg bg-lavender/65 px-3 py-2 text-sm font-medium text-accent">
                {finding.clarification_question}
              </p>
            </article>
          ))}
        </div>
      )}
    </Card>
  );
}
