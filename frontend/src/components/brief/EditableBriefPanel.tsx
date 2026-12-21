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
    <Card>
      <div className="mb-5">
        <p className="text-sm font-semibold text-accent">Editable brief</p>
        <p className="mt-1 text-sm text-muted-foreground">
          Original request and evidence remain read-only.
        </p>
      </div>

      <div className="grid gap-5 lg:grid-cols-2">
        <label className="block text-sm font-semibold">
          Project title
          <input
            value={value.project_title}
            onChange={(event) => update({ ...value, project_title: event.target.value })}
            className="mt-2 w-full rounded-lg border border-input bg-card px-3 py-2.5 font-normal outline-none focus:border-accent focus:ring-2 focus:ring-accent/20"
          />
        </label>

        <label className="block text-sm font-semibold">
          Target users
          <textarea
            value={listToText(value.target_users)}
            onChange={(event) => update({ ...value, target_users: textToList(event.target.value) })}
            rows={3}
            placeholder="One target user or audience per line"
            className="mt-2 w-full resize-y rounded-lg border border-input bg-card px-3 py-2.5 font-normal leading-6 outline-none focus:border-accent focus:ring-2 focus:ring-accent/20"
          />
        </label>

        <label className="block text-sm font-semibold lg:col-span-2">
          Project summary
          <textarea
            value={value.project_summary}
            onChange={(event) => update({ ...value, project_summary: event.target.value })}
            rows={5}
            className="mt-2 w-full resize-y rounded-lg border border-input bg-card px-3 py-2.5 font-normal leading-6 outline-none focus:border-accent focus:ring-2 focus:ring-accent/20"
          />
        </label>

        <label className="block text-sm font-semibold">
          Objectives
          <textarea
            value={listToText(value.objectives)}
            onChange={(event) => update({ ...value, objectives: textToList(event.target.value) })}
            rows={5}
            placeholder="One objective per line"
            className="mt-2 w-full resize-y rounded-lg border border-input bg-card px-3 py-2.5 font-normal leading-6 outline-none focus:border-accent focus:ring-2 focus:ring-accent/20"
          />
        </label>

        <label className="block text-sm font-semibold">
          Assumptions
          <textarea
            value={listToText(value.assumptions)}
            onChange={(event) => update({ ...value, assumptions: textToList(event.target.value) })}
            rows={5}
            placeholder="One assumption per line"
            className="mt-2 w-full resize-y rounded-lg border border-input bg-card px-3 py-2.5 font-normal leading-6 outline-none focus:border-accent focus:ring-2 focus:ring-accent/20"
          />
        </label>

        <label className="block text-sm font-semibold lg:col-span-2">
          Known constraints
          <textarea
            value={listToText(value.constraints)}
            onChange={(event) => update({ ...value, constraints: textToList(event.target.value) })}
            rows={4}
            placeholder="One confirmed constraint per line"
            className="mt-2 w-full resize-y rounded-lg border border-input bg-card px-3 py-2.5 font-normal leading-6 outline-none focus:border-accent focus:ring-2 focus:ring-accent/20"
          />
        </label>
      </div>
    </Card>
  );
}