import { RequirementCard } from "@/components/analysis/RequirementCard";
import type { ValidatedRequirement } from "@/types/analysis";

export function RequirementsList({
  requirements,
  originalRequest,
}: {
  requirements: ValidatedRequirement[];
  originalRequest: string;
}) {
  if (requirements.length === 0) {
    return (
      <p className="rounded-xl border border-dashed border-border bg-white/60 px-4 py-7 text-center text-sm text-muted-foreground">
        No requirements are available in this section.
      </p>
    );
  }

  return (
    <div className="space-y-3.5">
      {requirements.map((requirement) => (
        <RequirementCard
          key={requirement.id}
          requirement={requirement}
          originalRequest={originalRequest}
        />
      ))}
    </div>
  );
}
