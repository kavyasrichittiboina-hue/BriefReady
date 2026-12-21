import { AlertCircle, CheckCircle2, Loader2, ShieldCheck, Sparkles } from "lucide-react";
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
    <div className="grid gap-8 lg:grid-cols-[minmax(0,1fr)_300px] animate-fade-up">
      <section>
        <div className="mb-7">
          <p className="mb-3 inline-flex items-center gap-1.5 rounded-full border border-indigo-200/80 bg-lavender/75 px-3 py-1 text-xs font-bold uppercase tracking-wider text-accent">
            <Sparkles className="h-3.5 w-3.5" aria-hidden="true" />
            Project intake
          </p>
          <h1 className="font-heading text-3xl font-bold leading-tight text-primary sm:text-4xl">
            Turn vague requests into{" "}
            <span className="text-gradient">clear project briefs</span>
          </h1>
          <p className="mt-3 max-w-2xl text-base leading-7 text-muted-foreground">
            Paste the original client request. BriefReady will extract requirements,
            verify evidence, identify gaps, and generate a transparent readiness summary.
          </p>
        </div>

        <div className="animated-border-card">
          <Card className="glass-surface rounded-[1rem] border-0 shadow-none">
            <RequestInputForm
              isLoading={isLoading}
              onSubmit={onSubmit}
              onCancel={onCancel}
            />
          </Card>
        </div>

        {isLoading && (
          <div
            role="status"
            className="loading-bar-sweep mt-5 flex items-center gap-3 rounded-xl border border-indigo-200/80 bg-gradient-to-r from-lavender/90 via-white to-sky-50/80 px-4 py-3.5 text-sm font-medium text-primary shadow-soft"
          >
            <Loader2 className="h-4 w-4 shrink-0 animate-spin text-accent" aria-hidden="true" />
            <span>Analyzing the request and evidence...</span>
          </div>
        )}

        {status === "error" && error && (
          <div
            role="alert"
            className="mt-5 rounded-xl border border-rose-200 bg-gradient-to-br from-rose-50/90 to-white px-5 py-4 shadow-soft"
          >
            <div className="flex items-start gap-3">
              <AlertCircle className="mt-0.5 h-5 w-5 shrink-0 text-destructive" aria-hidden="true" />
              <div>
                <p className="font-semibold text-primary">The analysis could not be completed</p>
                <p className="mt-1 text-sm text-muted-foreground">{error.message}</p>
                <Button type="button" variant="outline" size="sm" className="mt-3" onClick={onReset}>
                  Try again
                </Button>
              </div>
            </div>
          </div>
        )}
      </section>

      <aside className="space-y-4 lg:pt-[4.25rem]">
        <Card className="hover-lift border-indigo-100/90 bg-gradient-to-br from-white to-indigo-50/55">
          <p className="font-heading text-sm font-bold text-primary">What you receive</p>
          <ul className="mt-3.5 space-y-2.5 text-sm text-muted-foreground">
            {[
              "Evidence-backed requirements",
              "Vague wording and missing decisions",
              "Prioritized clarification questions",
              "Structured project brief",
            ].map((item) => (
              <li key={item} className="flex items-start gap-2.5">
                <CheckCircle2
                  className="mt-0.5 h-4 w-4 shrink-0 text-emerald-600"
                  aria-hidden="true"
                />
                <span>{item}</span>
              </li>
            ))}
          </ul>
        </Card>

        <Card className="hover-lift border-indigo-200/80 bg-gradient-to-br from-lavender/80 via-white to-sky-50/60">
          <div className="flex items-center gap-2">
            <span className="flex h-8 w-8 items-center justify-center rounded-lg bg-gradient-to-br from-[#0F1B3D] to-[#6658E5] text-white shadow-sm">
              <ShieldCheck className="h-4 w-4" aria-hidden="true" />
            </span>
            <p className="font-heading text-sm font-bold text-primary">Your source stays unchanged</p>
          </div>
          <p className="mt-2.5 text-sm leading-6 text-muted-foreground">
            The original request is preserved and used for source traceability.
          </p>
        </Card>
      </aside>
    </div>
  );
}
