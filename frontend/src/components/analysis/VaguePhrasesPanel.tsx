import { Card } from "@/components/ui/card";
import type { VagueWordingFinding } from "@/types/analysis";

export function VaguePhrasesPanel({ findings }: { findings: VagueWordingFinding[] }) {
  return (
    <Card>
      <h2 className="font-heading text-lg font-semibold">Vague wording</h2>
      {findings.length === 0 ? (
        <p className="mt-3 text-sm text-muted-foreground">No vague phrases were identified.</p>
      ) : (
        <div className="mt-4 space-y-3">
          {findings.map((finding) => (
            <article key={finding.id} className="rounded-lg border border-purple-200/70 p-4">
              <p className="font-semibold">“{finding.source_phrase}”</p>
              <p className="mt-2 text-sm text-muted-foreground">{finding.reason}</p>
              <p className="mt-2 text-sm font-medium text-accent">{finding.clarification_question}</p>
            </article>
          ))}
        </div>
      )}
    </Card>
  );
}