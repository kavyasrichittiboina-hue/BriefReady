import { FilePenLine, Lock } from "lucide-react";
import { useEffect, useState } from "react";
import { Card } from "@/components/ui/card";
import type { ProjectBrief } from "@/types/analysis";

export interface EditableBriefValue {
  project_title: string;
  project_summary: string;
  objectives: string[];
  target_users: string[];
  assumptions: string[];
  constraints: string[];
}

interface EditableBriefPanelProps {
  brief: ProjectBrief;
  onChange: (value: EditableBriefValue) => void;
}

function listToText(values: string[]): string {
  return values.join("\n");
}

function textToList(value: string): string[] {
  return value
    .split("\n")
    .map((item) => item.trim())
    .filter(Boolean);
}

const fieldClass =
  "input-glow mt-2 w-full rounded-xl border border-input bg-white/95 px-3.5 py-2.5 text-sm font-normal leading-6 text-foreground shadow-inner outline-none placeholder:text-muted-foreground/70";

export function EditableBriefPanel({
  brief,
  onChange,
}: EditableBriefPanelProps) {
  const [value, setValue] = useState<EditableBriefValue>({
    project_title: brief.project_title,
    project_summary: brief.project_summary,
    objectives: brief.objectives,
    target_users: brief.target_users,
    assumptions: brief.assumptions,
    constraints: brief.constraints,
  });

  useEffect(() => {
    setValue({
      project_title: brief.project_title,
      project_summary: brief.project_summary,
      objectives: brief.objectives,
      target_users: brief.target_users,
      assumptions: brief.assumptions,
      constraints: brief.constraints,
    });
  }, [
    brief.project_title,
    brief.project_summary,
    brief.original_request,
    brief.objectives,
    brief.target_users,
    brief.assumptions,
    brief.constraints,
  ]);

  function update(next: EditableBriefValue) {
    setValue(next);
    onChange(next);
  }

  return (
    <Card className="border-indigo-100/90 bg-gradient-to-br from-white via-white to-lavender/40">
      <div className="mb-6 flex flex-wrap items-start justify-between gap-3">
        <div className="flex items-center gap-2.5">
          <span className="flex h-9 w-9 items-center justify-center rounded-xl bg-gradient-to-br from-[#6658E5] to-indigo-600 text-white shadow-sm">
            <FilePenLine className="h-4 w-4" aria-hidden="true" />
          </span>
          <div>
            <p className="font-heading text-lg font-bold text-primary">Editable brief</p>
            <p className="text-xs text-muted-foreground sm:text-sm">
              Original request and evidence remain read-only.
            </p>
          </div>
        </div>
        <span className="inline-flex items-center gap-1.5 rounded-full border border-indigo-200/80 bg-white/90 px-3 py-1 text-xs font-semibold text-accent shadow-sm">
          <Lock className="h-3.5 w-3.5" aria-hidden="true" />
          Evidence locked
        </span>
      </div>

      <div className="grid gap-5 lg:grid-cols-2">
        <label className="block text-sm font-semibold text-primary">
          Project title
          <input
            value={value.project_title}
            onChange={(event) => update({ ...value, project_title: event.target.value })}
            className={fieldClass}
          />
        </label>

        <label className="block text-sm font-semibold text-primary">
          Target users
          <textarea
            value={listToText(value.target_users)}
            onChange={(event) => update({ ...value, target_users: textToList(event.target.value) })}
            rows={3}
            placeholder="One target user or audience per line"
            className={`${fieldClass} resize-y`}
          />
        </label>

        <label className="block text-sm font-semibold text-primary lg:col-span-2">
          Project summary
          <textarea
            value={value.project_summary}
            onChange={(event) => update({ ...value, project_summary: event.target.value })}
            rows={5}
            className={`${fieldClass} resize-y`}
          />
        </label>

        <label className="block text-sm font-semibold text-primary">
          Objectives
          <textarea
            value={listToText(value.objectives)}
            onChange={(event) => update({ ...value, objectives: textToList(event.target.value) })}
            rows={5}
            placeholder="One objective per line"
            className={`${fieldClass} resize-y`}
          />
        </label>

        <label className="block text-sm font-semibold text-primary">
          Assumptions
          <textarea
            value={listToText(value.assumptions)}
            onChange={(event) => update({ ...value, assumptions: textToList(event.target.value) })}
            rows={5}
            placeholder="One assumption per line"
            className={`${fieldClass} resize-y`}
          />
        </label>

        <label className="block text-sm font-semibold text-primary lg:col-span-2">
          Known constraints
          <textarea
            value={listToText(value.constraints)}
            onChange={(event) => update({ ...value, constraints: textToList(event.target.value) })}
            rows={4}
            placeholder="One confirmed constraint per line"
            className={`${fieldClass} resize-y`}
          />
        </label>
      </div>
    </Card>
  );
}
