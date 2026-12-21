import { Card } from "@/components/ui/card";
import type { ClarificationQuestion as ClarificationQuestionType } from "@/types/analysis";

const priorityStyles = {
  HIGH: "border-red-300 bg-red-50 text-red-800",
  MEDIUM: "border-amber-300 bg-amber-50 text-amber-800",
  LOW: "border-green-300 bg-green-50 text-green-800",
} as const;

export function ClarificationQuestions({
  questions,
}: {
  questions: ClarificationQuestionType[];
}) {
  return (
    <Card>
      <h2 className="font-heading text-lg font-semibold">Clarification questions</h2>
      {questions.length === 0 ? (
        <p className="mt-3 text-sm text-muted-foreground">No clarification questions remain.</p>
      ) : (
        <ol className="mt-4 space-y-3">
          {questions.map((question) => (
            <li key={question.id} className="rounded-lg border p-4">
              <div className="flex flex-wrap items-center justify-between gap-2">
                <p className="font-medium">{question.question}</p>
                <span className={`rounded-full border px-2.5 py-1 text-xs font-semibold ${priorityStyles[question.priority]}`}>
                  {question.priority}
                </span>
              </div>
              {question.related_requirement_ids.length > 0 && (
                <p className="mt-2 text-xs text-muted-foreground">
                  Requirements: {question.related_requirement_ids.join(", ")}
                </p>
              )}
              {question.source_phrase && (
                <p className="mt-2 text-xs text-muted-foreground">
                  Source: “{question.source_phrase}”
                </p>
              )}
            </li>
          ))}
        </ol>
      )}
    </Card>
  );
}