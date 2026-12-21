import { useEffect, useState } from "react";
import { Card } from "@/components/ui/card";
import type { BriefRequirement } from "@/types/analysis";

export function DeliverablesChecklist({
  deliverables,
}: {
  deliverables: BriefRequirement[];
}) {
  const [checked, setChecked] = useState<Set<string>>(new Set());

  useEffect(() => {
    setChecked(new Set());
  }, [deliverables]);

  function toggle(id: string) {
    setChecked((current) => {
      const next = new Set(current);
      if (next.has(id)) next.delete(id);
      else next.add(id);
      return next;
    });
  }

  return (
    <Card>
      <div className="flex items-center justify-between gap-3">
        <h2 className="font-heading text-lg font-semibold">Deliverables checklist</h2>
        {deliverables.length > 0 && (
          <span className="text-sm text-muted-foreground">
            {checked.size} / {deliverables.length} complete
          </span>
        )}
      </div>

      {deliverables.length === 0 ? (
        <p className="mt-4 text-sm text-muted-foreground">
          No deliverables are explicitly supported by confirmed evidence.
        </p>
      ) : (
        <div className="mt-4 space-y-2">
          {deliverables.map((deliverable) => (
            <label
              key={deliverable.id}
              className="flex cursor-pointer items-start gap-3 rounded-lg border p-3 transition hover:border-accent/40"
            >
              <input
                type="checkbox"
                checked={checked.has(deliverable.id)}
                onChange={() => toggle(deliverable.id)}
                className="mt-1 h-4 w-4 accent-[rgb(var(--accent))]"
              />
              <span>
                <span className={checked.has(deliverable.id) ? "text-muted-foreground line-through" : "font-medium"}>
                  {deliverable.description}
                </span>
                <span className="mt-1 block text-xs text-muted-foreground">
                  {deliverable.id} · Source: “{deliverable.source_phrase}”
                </span>
              </span>
            </label>
          ))}
        </div>
      )}
    </Card>
  );
}