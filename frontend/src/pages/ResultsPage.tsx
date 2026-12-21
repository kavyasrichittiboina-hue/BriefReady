import {
  AlertTriangle,
  CheckCircle2,
  ClipboardList,
  RotateCcw,
  ShieldAlert,
  Sparkles,
  Target,
  Users,
} from "lucide-react";
import { useState } from "react";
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
import type { AnalysisResponse } from "@/types/analysis";

interface ResultsPageProps {
  data: AnalysisResponse;
  onNewAnalysis: () => void;
}

const readinessMeta = {
  ready: {
    card: "border-emerald-300/80 bg-gradient-to-r from-emerald-50 via-white to-teal-50/70 text-emerald-950 shadow-[0_14px_34px_-16px_rgba(16,185,129,0.45)]",
    badge: "border-emerald-300 bg-emerald-100/90 text-emerald-800",
    iconWrap: "bg-gradient-to-br from-emerald-500 to-teal-600 text-white",
    Icon: CheckCircle2,
  },
  partially_ready: {
    card: "border-amber-300/80 bg-gradient-to-r from-amber-50 via-white to-orange-50/60 text-amber-950 shadow-[0_14px_34px_-16px_rgba(245,158,11,0.4)]",
    badge: "border-amber-300 bg-amber-100/90 text-amber-800",
    iconWrap: "bg-gradient-to-br from-amber-500 to-orange-500 text-white",
    Icon: AlertTriangle,
  },
  not_ready: {
    card: "border-rose-300/80 bg-gradient-to-r from-rose-50 via-white to-red-50/60 text-rose-950 shadow-[0_14px_34px_-16px_rgba(244,63,94,0.35)]",
    badge: "border-rose-300 bg-rose-100/90 text-rose-800",
    iconWrap: "bg-gradient-to-br from-rose-500 to-red-600 text-white",
    Icon: ShieldAlert,
  },
} as const;

export function ResultsPage({ data, onNewAnalysis }: ResultsPageProps) {
  const brief = data.project_brief;
  const readiness = brief.readiness;
  const meta = readinessMeta[readiness.level];
  const ReadinessIcon = meta.Icon;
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
    <div className="space-y-6 animate-fade-up">
      <div className="relative overflow-hidden rounded-2xl border border-indigo-100/90 bg-gradient-to-br from-white via-indigo-50/35 to-sky-50/40 p-6 shadow-card sm:p-7">
        <div className="pointer-events-none absolute -right-12 -top-12 h-40 w-40 rounded-full bg-purple-300/20 blur-3xl" />
        <div className="relative flex flex-col gap-5 sm:flex-row sm:items-start sm:justify-between">
          <div>
            <p className="inline-flex items-center gap-1.5 rounded-full border border-indigo-200/80 bg-lavender/80 px-3 py-1 text-xs font-bold uppercase tracking-wider text-accent">
              <Sparkles className="h-3.5 w-3.5" aria-hidden="true" />
              Generated brief
            </p>
            <h1 className="mt-3 font-heading text-3xl font-bold text-primary sm:text-4xl">
              {editable.project_title}
            </h1>
            <p className="mt-2.5 max-w-3xl text-base leading-7 text-muted-foreground">
              {editable.project_summary}
            </p>
          </div>
          <div className="flex shrink-0 flex-wrap gap-2.5">
            <CopyBriefButton text={copyText} />
            <Button type="button" variant="outline" onClick={onNewAnalysis}>
              <RotateCcw className="h-4 w-4" aria-hidden="true" />
              New analysis
            </Button>
          </div>
        </div>
      </div>

      <Card className={`border ${meta.card}`}>
        <div className="flex flex-col gap-4 sm:flex-row sm:items-center sm:justify-between">
          <div className="flex items-center gap-4">
            <span
              className={`flex h-12 w-12 shrink-0 items-center justify-center rounded-xl shadow-md ${meta.iconWrap}`}
            >
              <ReadinessIcon className="h-6 w-6" aria-hidden="true" />
            </span>
            <div>
              <p className="text-xs font-bold uppercase tracking-wider opacity-75">
                Readiness status
              </p>
              <p className="mt-1">
                <span className={`inline-flex rounded-full border px-3 py-0.5 text-sm font-bold capitalize shadow-sm ${meta.badge}`}>
                  {readiness.level.replaceAll("_", " ")}
                </span>
              </p>
            </div>
          </div>
          <p className="max-w-xl text-sm leading-6 opacity-90">{readiness.assessment}</p>
        </div>
      </Card>

      <OriginalRequestCard
        originalRequest={data.original_request}
        requirements={data.evidence_validation.validated_requirements}
        vague={data.vague_wording}
      />

      <EditableBriefPanel brief={brief} onChange={setEditable} />

      <DeliverablesChecklist deliverables={brief.deliverables} />

      <div className="grid gap-5 md:grid-cols-2">
        <Card className="hover-lift border-indigo-100/90 bg-gradient-to-br from-white via-white to-indigo-50/50">
          <div className="flex items-center gap-2.5">
            <span className="flex h-9 w-9 items-center justify-center rounded-xl bg-gradient-to-br from-[#0F1B3D] to-[#6658E5] text-white shadow-sm">
              <ClipboardList className="h-4 w-4" aria-hidden="true" />
            </span>
            <h2 className="font-heading text-lg font-bold text-primary">Project overview</h2>
          </div>
          <dl className="mt-5 grid gap-3 text-sm sm:grid-cols-2">
            <div className="rounded-xl border border-indigo-100 bg-white/90 p-3.5 sm:col-span-2">
              <dt className="flex items-center gap-1.5 text-xs font-bold uppercase tracking-wider text-muted-foreground">
                <Users className="h-3.5 w-3.5 text-accent" aria-hidden="true" />
                Target users
              </dt>
              <dd className="mt-1.5 font-medium text-primary">
                {brief.target_users.length ? brief.target_users.join(", ") : brief.target_users_status}
              </dd>
            </div>
            <div className="rounded-xl border border-emerald-200/80 bg-emerald-50/60 p-3.5">
              <dt className="text-xs font-bold uppercase tracking-wider text-emerald-700">
                Confirmed requirements
              </dt>
              <dd className="mt-1.5 font-heading text-2xl font-bold text-emerald-900">
                {readiness.confirmed_requirement_count}
              </dd>
            </div>
            <div className="rounded-xl border border-amber-200/80 bg-amber-50/60 p-3.5">
              <dt className="text-xs font-bold uppercase tracking-wider text-amber-700">
                Missing decisions
              </dt>
              <dd className="mt-1.5 font-heading text-2xl font-bold text-amber-900">
                {readiness.missing_information_count}
              </dd>
            </div>
          </dl>
        </Card>

        <Card className="hover-lift border-sky-100/90 bg-gradient-to-br from-white via-white to-sky-50/55">
          <div className="flex items-center gap-2.5">
            <span className="flex h-9 w-9 items-center justify-center rounded-xl bg-gradient-to-br from-sky-500 to-indigo-600 text-white shadow-sm">
              <Target className="h-4 w-4" aria-hidden="true" />
            </span>
            <h2 className="font-heading text-lg font-bold text-primary">Objectives</h2>
          </div>
          {brief.objectives.length ? (
            <ul className="mt-4 space-y-2.5 text-sm text-muted-foreground">
              {brief.objectives.map((objective, index) => (
                <li
                  key={`${objective}-${index}`}
                  className="flex items-start gap-2.5 rounded-lg border border-sky-100 bg-white/80 px-3.5 py-2.5"
                >
                  <span className="mt-1.5 h-1.5 w-1.5 shrink-0 rounded-full bg-sky-500" />
                  <span className="leading-6 text-foreground">{objective}</span>
                </li>
              ))}
            </ul>
          ) : (
            <p className="mt-4 text-sm text-muted-foreground">No supported objectives were identified.</p>
          )}
        </Card>
      </div>

      <Card className="border-indigo-100/90 bg-gradient-to-br from-white to-lavender/45">
        <h2 className="font-heading text-lg font-bold text-primary">Brief summary</h2>
        <p className="mt-3 leading-7 text-foreground/85">{readiness.understood_summary}</p>
        <p className="mt-2.5 leading-7 text-muted-foreground">{readiness.unresolved_summary}</p>
      </Card>

      <section className="grid gap-5 lg:grid-cols-2">
        <Card className="border-emerald-200/75 bg-gradient-to-br from-emerald-50/45 via-white to-white">
          <div className="flex items-center justify-between gap-2">
            <div className="flex items-center gap-2.5">
              <span className="flex h-9 w-9 items-center justify-center rounded-xl bg-gradient-to-br from-emerald-500 to-teal-600 text-white shadow-sm">
                <CheckCircle2 className="h-4 w-4" aria-hidden="true" />
              </span>
              <h2 className="font-heading text-lg font-bold text-primary">Confirmed requirements</h2>
            </div>
            <span className="rounded-full border border-emerald-200 bg-emerald-100/80 px-2.5 py-0.5 text-xs font-bold text-emerald-800">
              {data.confirmed_requirements.length}
            </span>
          </div>
          <div className="mt-4">
            <RequirementsList
              requirements={data.confirmed_requirements}
              originalRequest={data.original_request}
            />
          </div>
        </Card>

        <Card className="border-amber-200/75 bg-gradient-to-br from-amber-50/45 via-white to-white">
          <div className="flex items-center justify-between gap-2">
            <div className="flex items-center gap-2.5">
              <span className="flex h-9 w-9 items-center justify-center rounded-xl bg-gradient-to-br from-amber-500 to-orange-500 text-white shadow-sm">
                <AlertTriangle className="h-4 w-4" aria-hidden="true" />
              </span>
              <h2 className="font-heading text-lg font-bold text-primary">Unclear requirements</h2>
            </div>
            <span className="rounded-full border border-amber-200 bg-amber-100/80 px-2.5 py-0.5 text-xs font-bold text-amber-800">
              {data.unclear_requirements.length}
            </span>
          </div>
          <div className="mt-4">
            <RequirementsList
              requirements={data.unclear_requirements}
              originalRequest={data.original_request}
            />
          </div>
        </Card>
      </section>

      <div className="grid gap-5 lg:grid-cols-2">
        <VaguePhrasesPanel findings={data.vague_wording} />
        <GapsPanel findings={data.missing_information} />
      </div>

      <ClarificationQuestions questions={data.clarification_questions} />
    </div>
  );
}
