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
      <p className="rounded-lg border border-dashed px-4 py-6 text-sm text-muted-foreground">
        No requirements are available in this section.
      </p>
    );
  }

  return (
    <div className="space-y-3">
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