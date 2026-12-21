import { MessagesSquare } from "lucide-react";
import { Card } from "@/components/ui/card";
import type { ClarificationQuestion as ClarificationQuestionType } from "@/types/analysis";

const priorityStyles = {
  HIGH: "border-rose-300 bg-rose-50 text-rose-800",
  MEDIUM: "border-amber-300 bg-amber-50 text-amber-800",
  LOW: "border-emerald-300 bg-emerald-50 text-emerald-800",
} as const;

export function ClarificationQuestions({
  questions,
}: {
  questions: ClarificationQuestionType[];
}) {
  return (
    <Card className="border-indigo-100/90 bg-gradient-to-br from-white via-white to-lavender/45">
      <div className="flex items-center justify-between gap-2">
        <div className="flex items-center gap-2.5">
          <span className="flex h-9 w-9 items-center justify-center rounded-xl bg-gradient-to-br from-sky-500 to-[#6658E5] text-white shadow-sm">
            <MessagesSquare className="h-4 w-4" aria-hidden="true" />
          </span>
          <h2 className="font-heading text-lg font-bold text-primary">Clarification questions</h2>
        </div>
        <span className="rounded-full border border-indigo-200 bg-lavender/80 px-2.5 py-0.5 text-xs font-bold text-accent">
          {questions.length}
        </span>
      </div>

      {questions.length === 0 ? (
        <p className="mt-4 rounded-xl border border-dashed border-indigo-200/80 bg-white/60 px-4 py-6 text-center text-sm text-muted-foreground">
          No clarification questions remain.
        </p>
      ) : (
        <ol className="mt-4 space-y-3">
          {questions.map((question, index) => (
            <li
              key={question.id}
              className="hover-lift rounded-xl border border-indigo-100/90 bg-white/95 p-4 shadow-sm hover:border-accent/35"
            >
              <div className="flex flex-wrap items-start justify-between gap-3">
                <div className="flex items-start gap-3">
                  <span className="flex h-7 w-7 shrink-0 items-center justify-center rounded-lg bg-lavender text-xs font-bold text-accent">
                    {index + 1}
                  </span>
                  <p className="font-semibold leading-6 text-primary">{question.question}</p>
                </div>
                <span
                  className={`shrink-0 rounded-full border px-2.5 py-0.5 text-xs font-bold ${priorityStyles[question.priority]}`}
                >
                  {question.priority}
                </span>
              </div>
              {(question.related_requirement_ids.length > 0 || question.source_phrase) && (
                <div className="mt-3 flex flex-wrap gap-2 pl-10 text-xs">
                  {question.related_requirement_ids.length > 0 && (
                    <span className="rounded-md bg-muted px-2.5 py-1 font-medium text-muted-foreground">
                      Requirements: {question.related_requirement_ids.join(", ")}
                    </span>
                  )}
                  {question.source_phrase && (
                    <span className="rounded-md border border-indigo-100 bg-indigo-50/60 px-2.5 py-1 font-medium text-accent">
                      Source: “{question.source_phrase}”
                    </span>
                  )}
                </div>
              )}
            </li>
          ))}
        </ol>
      )}
    </Card>
  );
}
