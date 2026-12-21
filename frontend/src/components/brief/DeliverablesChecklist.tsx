import { CheckSquare } from "lucide-react";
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

  const pct = deliverables.length ? Math.round((checked.size / deliverables.length) * 100) : 0;

  return (
    <Card className="border-indigo-100/90 bg-gradient-to-br from-white via-white to-sky-50/45">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div className="flex items-center gap-2.5">
          <span className="flex h-9 w-9 items-center justify-center rounded-xl bg-gradient-to-br from-emerald-500 to-sky-600 text-white shadow-sm">
            <CheckSquare className="h-4 w-4" aria-hidden="true" />
          </span>
          <h2 className="font-heading text-lg font-bold text-primary">Deliverables checklist</h2>
        </div>
        {deliverables.length > 0 && (
          <span className="rounded-full border border-indigo-200/80 bg-lavender/75 px-3 py-1 text-xs font-bold tabular-nums text-accent">
            {checked.size} / {deliverables.length} complete
          </span>
        )}
      </div>

      {deliverables.length > 0 && (
        <div className="mt-4 h-2 overflow-hidden rounded-full bg-muted/90">
          <div
            className="h-full rounded-full bg-gradient-to-r from-[#6658E5] via-sky-500 to-emerald-500 transition-all duration-300"
            style={{ width: `${pct}%` }}
          />
        </div>
      )}

      {deliverables.length === 0 ? (
        <p className="mt-4 rounded-xl border border-dashed border-indigo-200/80 bg-white/60 px-4 py-6 text-center text-sm text-muted-foreground">
          No deliverables are explicitly supported by confirmed evidence.
        </p>
      ) : (
        <div className="mt-4 space-y-2.5">
          {deliverables.map((deliverable) => {
            const isChecked = checked.has(deliverable.id);
            return (
              <label
                key={deliverable.id}
                className={`flex cursor-pointer items-start gap-3.5 rounded-xl border p-3.5 shadow-sm transition-all duration-200 ${
                  isChecked
                    ? "border-emerald-200 bg-emerald-50/55"
                    : "border-indigo-100/90 bg-white/95 hover:-translate-y-[1px] hover:border-accent/40 hover:shadow-soft"
                }`}
              >
                <input
                  type="checkbox"
                  checked={isChecked}
                  onChange={() => toggle(deliverable.id)}
                  className="mt-1 h-4 w-4 rounded accent-[rgb(var(--accent))]"
                />
                <span>
                  <span
                    className={
                      isChecked
                        ? "text-muted-foreground line-through"
                        : "font-semibold text-primary"
                    }
                  >
                    {deliverable.description}
                  </span>
                  <span className="mt-1 block text-xs text-muted-foreground">
                    <span className="font-semibold text-accent">{deliverable.id}</span> · Source: “{deliverable.source_phrase}”
                  </span>
                </span>
              </label>
            );
          })}
        </div>
      )}
    </Card>
  );
}
