import { RequestInputForm } from "@/components/input/RequestInputForm";
import { Card } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import type { ApiError } from "@/lib/api";

interface HomePageProps {
  status: "idle" | "loading" | "error";
  error: ApiError | null;
  onSubmit: (request: string) => Promise<unknown>;
  onCancel: () => void;
  onReset: () => void;
}

export function HomePage({
  status,
  error,
  onSubmit,
  onCancel,
  onReset,
}: HomePageProps) {
  const isLoading = status === "loading";

  return (
    <div className="grid gap-8 lg:grid-cols-[minmax(0,1fr)_280px]">
      <section>
        <div className="mb-6">
          <p className="mb-2 text-sm font-semibold text-accent">Project intake</p>
          <h1 className="font-heading text-3xl font-semibold leading-tight sm:text-4xl">
            Turn vague requests into clear project briefs
          </h1>
          <p className="mt-3 max-w-2xl text-muted-foreground">
            Paste the original client request. BriefReady will extract requirements,
            verify evidence, identify gaps, and generate a transparent readiness summary.
          </p>
        </div>

        <Card className="shadow-sm">
          <RequestInputForm
            isLoading={isLoading}
            onSubmit={onSubmit}
            onCancel={onCancel}
          />
        </Card>

        {isLoading && (
          <div role="status" className="mt-4 rounded-lg border border-accent/20 bg-accent/5 px-4 py-3 text-sm">
            Analyzing the request and evidence...
          </div>
        )}

        {status === "error" && error && (
          <div role="alert" className="mt-4 rounded-lg border border-destructive/30 bg-destructive/5 px-4 py-4">
            <p className="font-semibold">The analysis could not be completed</p>
            <p className="mt-1 text-sm text-muted-foreground">{error.message}</p>
            <Button type="button" variant="outline" className="mt-3" onClick={onReset}>
              Try again
            </Button>
          </div>
        )}
      </section>

      <aside className="space-y-4">
        <Card>
          <p className="text-sm font-semibold">What you receive</p>
          <ul className="mt-3 space-y-2 text-sm text-muted-foreground">
            <li>Evidence-backed requirements</li>
            <li>Vague wording and missing decisions</li>
            <li>Prioritized clarification questions</li>
            <li>Structured project brief</li>
          </ul>
        </Card>
        <Card className="border-accent/20 bg-accent/5">
          <p className="text-sm font-semibold">Your source stays unchanged</p>
          <p className="mt-2 text-sm text-muted-foreground">
            The original request is preserved and used for source traceability.
          </p>
        </Card>
      </aside>
    </div>
  );
}