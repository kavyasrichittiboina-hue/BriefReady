import { AlertTriangle, CheckCircle2 } from "lucide-react";
import type { RequirementClassification } from "@/types/analysis";

const styles: Record<RequirementClassification, string> = {
  CONFIRMED:
    "border-emerald-300/80 bg-emerald-50 text-emerald-800 shadow-[0_2px_10px_-4px_rgba(16,185,129,0.4)]",
  UNCLEAR:
    "border-amber-300/80 bg-amber-50 text-amber-800 shadow-[0_2px_10px_-4px_rgba(245,158,11,0.4)]",
};

export function ClassificationBadge({
  classification,
}: {
  classification: RequirementClassification;
}) {
  const isConfirmed = classification === "CONFIRMED";
  return (
    <span
      className={`inline-flex shrink-0 items-center gap-1.5 rounded-full border px-2.5 py-1 text-xs font-bold ${styles[classification]}`}
    >
      {isConfirmed ? (
        <CheckCircle2 className="h-3.5 w-3.5" aria-hidden="true" />
      ) : (
        <AlertTriangle className="h-3.5 w-3.5" aria-hidden="true" />
      )}
      {isConfirmed ? "Confirmed" : "Unclear"}
    </span>
  );
}
