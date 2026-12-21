import { Button } from "@/components/ui/button";
import { Card } from "@/components/ui/card";
import { ClarificationQuestions } from "@/components/analysis/ClarificationQuestions";
import { GapsPanel } from "@/components/analysis/GapsPanel";
import { OriginalRequestCard } from "@/components/analysis/OriginalRequestCard";
import { RequirementsList } from "@/components/analysis/RequirementsList";
import { VaguePhrasesPanel } from "@/components/analysis/VaguePhrasesPanel";
import { CopyBriefButton } from "@/components/brief/CopyBriefButton";
import {
  EditableBriefPanel,
  type EditableBriefValue,
} from "@/components/brief/EditableBriefPanel";
import { DeliverablesChecklist } from "@/components/brief/DeliverablesChecklist";
import { useState } from "react";
import type { AnalysisResponse } from "@/types/analysis";

interface ResultsPageProps {
  data: AnalysisResponse;
  onNewAnalysis: () => void;
}

const readinessStyles = {
  ready: "border-green-600/30 bg-green-50 text-green-800",
  partially_ready: "border-amber-600/30 bg-amber-50 text-amber-800",
  not_ready: "border-red-600/30 bg-red-50 text-red-800",
} as const;

export function ResultsPage({ data, onNewAnalysis }: ResultsPageProps) {
  const brief = data.project_brief;
  const readiness = brief.readiness;
  const [editable, setEditable] = useState<EditableBriefValue>({
    project_title: brief.project_title,
    project_summary: brief.project_summary,
    objectives: brief.objectives,
    target_users: brief.target_users,
    assumptions: brief.assumptions,
    constraints: brief.constraints,
  });

  function asLines(values: string[], emptyText: string): string {
    return values.length ? values.map((value) => `- ${value}`).join("\n") : `- ${emptyText}`;
  }

  const copyText = [
    `# ${editable.project_title}`,
    "",
    editable.project_summary,
    "",
    "## Objectives",
    asLines(editable.objectives, "No supported objectives were identified."),
    "",
    "## Target Users",
    asLines(editable.target_users, brief.target_users_status),
    "",
    "## Original Client Request",
    data.original_request,
    "",
    "## Confirmed Requirements",
    asLines(
      brief.confirmed_requirements.map((requirement) =>
        `${requirement.id}: ${requirement.description} (Source: "${requirement.source_phrase}")`
      ),
      "No confirmed requirements.",
    ),
    "",
    "## Unclear Requirements",
    asLines(
      brief.unclear_requirements.map((requirement) =>
        `${requirement.id}: ${requirement.description}`
      ),
      "No unclear requirements.",
    ),
    "",
    "## Missing Information",
    asLines(
      brief.missing_information.map((item) => `${item.id}: ${item.description}`),
      "No missing decisions identified.",
    ),
    "",
    "## Deliverables",
    asLines(
      brief.deliverables.map((deliverable) =>
        `${deliverable.id}: ${deliverable.description}`
      ),
      "No deliverables are explicitly supported.",
    ),
    "",
    "## Assumptions",
    asLines(editable.assumptions, "No assumptions are recorded."),
    "",
    "## Known Constraints",
    asLines(editable.constraints, "No known constraints are recorded."),
    "",
    "## Project Readiness",
    `${readiness.level.replaceAll("_", " ")} - ${readiness.assessment}`,
  ].join("\n");

  return (
    <div className="space-y-6">
      <div className="flex flex-col gap-4 sm:flex-row sm:items-start sm:justify-between">
        <div>
          <p className="text-sm font-semibold text-accent">Generated brief</p>
          <h1 className="mt-1 font-heading text-3xl font-semibold">{editable.project_title}</h1>
          <p className="mt-2 max-w-3xl text-muted-foreground">{editable.project_summary}</p>
        </div>
        <div className="flex flex-wrap gap-2">
          <CopyBriefButton text={copyText} />
          <Button type="button" variant="outline" onClick={onNewAnalysis}>
            New analysis
          </Button>
        </div>
      </div>

      <Card className={readinessStyles[readiness.level]}>
        <div className="flex flex-col gap-2 sm:flex-row sm:items-center sm:justify-between">
          <div>
            <p className="text-sm font-semibold uppercase tracking-wide">Readiness status</p>
            <p className="mt-1 text-lg font-semibold">{readiness.level.replaceAll("_", " ")}</p>
          </div>
          <p className="max-w-xl text-sm">{readiness.assessment}</p>
        </div>
      </Card>

      <OriginalRequestCard
        originalRequest={data.original_request}
        requirements={data.evidence_validation.validated_requirements}
        vague={data.vague_wording}
      />

      <EditableBriefPanel brief={brief} onChange={setEditable} />

      <DeliverablesChecklist deliverables={brief.deliverables} />

      <div className="grid gap-4 md:grid-cols-2">
        <Card>
          <h2 className="font-heading text-lg font-semibold">Project overview</h2>
          <dl className="mt-4 space-y-3 text-sm">
            <div>
              <dt className="font-semibold">Target users</dt>
              <dd className="mt-1 text-muted-foreground">
                {brief.target_users.length ? brief.target_users.join(", ") : brief.target_users_status}
              </dd>
            </div>
            <div>
              <dt className="font-semibold">Confirmed requirements</dt>
              <dd className="mt-1 text-muted-foreground">{readiness.confirmed_requirement_count}</dd>
            </div>
            <div>
              <dt className="font-semibold">Missing decisions</dt>
              <dd className="mt-1 text-muted-foreground">{readiness.missing_information_count}</dd>
            </div>
          </dl>
        </Card>

        <Card>
          <h2 className="font-heading text-lg font-semibold">Objectives</h2>
          {brief.objectives.length ? (
            <ul className="mt-3 list-disc space-y-2 pl-5 text-sm text-muted-foreground">
              {brief.objectives.map((objective, index) => (
                <li key={`${objective}-${index}`}>{objective}</li>
              ))}
            </ul>
          ) : (
            <p className="mt-3 text-sm text-muted-foreground">No supported objectives were identified.</p>
          )}
        </Card>
      </div>

      <Card>
        <h2 className="font-heading text-lg font-semibold">Brief summary</h2>
        <p className="mt-3 leading-7 text-muted-foreground">{readiness.understood_summary}</p>
        <p className="mt-2 leading-7 text-muted-foreground">{readiness.unresolved_summary}</p>
      </Card>

      <section className="grid gap-4 lg:grid-cols-2">
        <Card>
          <h2 className="font-heading text-lg font-semibold">Confirmed requirements</h2>
          <div className="mt-4">
            <RequirementsList
              requirements={data.confirmed_requirements}
              originalRequest={data.original_request}
            />
          </div>
        </Card>
        <Card>
          <h2 className="font-heading text-lg font-semibold">Unclear requirements</h2>
          <div className="mt-4">
            <RequirementsList
              requirements={data.unclear_requirements}
              originalRequest={data.original_request}
            />
          </div>
        </Card>
      </section>

      <div className="grid gap-4 lg:grid-cols-2">
        <VaguePhrasesPanel findings={data.vague_wording} />
        <GapsPanel findings={data.missing_information} />
      </div>

      <ClarificationQuestions questions={data.clarification_questions} />
    </div>
  );
}