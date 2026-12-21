import type { RequirementClassification } from "@/types/analysis";

const styles: Record<RequirementClassification, string> = {
  CONFIRMED: "border-green-600/30 bg-green-50 text-green-800",
  UNCLEAR: "border-amber-600/30 bg-amber-50 text-amber-800",
};

export function ClassificationBadge({
  classification,
}: {
  classification: RequirementClassification;
}) {
  return (
    <span className={`inline-flex rounded-full border px-2.5 py-1 text-xs font-semibold ${styles[classification]}`}>
      {classification === "CONFIRMED" ? "Confirmed" : "Unclear"}
    </span>
  );
}