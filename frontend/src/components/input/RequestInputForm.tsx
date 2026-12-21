import { Loader2, Sparkles, X } from "lucide-react";
import { useMemo, useState, type FormEvent } from "react";
import { Button } from "@/components/ui/button";
import { MAX_REQUEST_LENGTH, requestLength, requestSchema } from "@/schemas/requestSchema";

interface RequestInputFormProps {
  isLoading: boolean;
  onSubmit: (request: string) => void | Promise<unknown>;
  onCancel: () => void;
}

export function RequestInputForm({
  isLoading,
  onSubmit,
  onCancel,
}: RequestInputFormProps) {
  const [value, setValue] = useState("");
  const [validationError, setValidationError] = useState<string | null>(null);
  const length = useMemo(() => requestLength(value), [value]);
  const pct = Math.min(100, (length / MAX_REQUEST_LENGTH) * 100);

  function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const parsed = requestSchema.safeParse({ original_request: value });
    if (!parsed.success) {
      setValidationError(parsed.error.issues[0]?.message ?? "Enter a project request.");
      return;
    }
    setValidationError(null);
    void onSubmit(value);
  }

  return (
    <form onSubmit={handleSubmit} className="space-y-5" noValidate>
      <div>
        <div className="mb-2.5 flex flex-wrap items-center justify-between gap-2">
          <label
            htmlFor="original-request"
            className="text-sm font-semibold text-primary"
          >
            Client project request
          </label>
          <span className="rounded-full border border-indigo-100 bg-lavender/70 px-2.5 py-0.5 text-[11px] font-semibold text-accent">
            Read-only evidence source
          </span>
        </div>
        <textarea
          id="original-request"
          value={value}
          onChange={(event) => {
            setValue(event.target.value);
            if (validationError) setValidationError(null);
          }}
          disabled={isLoading}
          rows={9}
          maxLength={MAX_REQUEST_LENGTH}
          placeholder="Describe the project, goals, users, features, constraints, timeline, or known details..."
          className="input-glow w-full resize-y rounded-xl border border-input bg-white/95 px-4 py-3.5 text-base leading-7 text-foreground shadow-inner outline-none placeholder:text-muted-foreground/70 disabled:cursor-not-allowed disabled:opacity-70"
          aria-describedby="request-guidance request-error"
        />
        <div className="mt-2.5 flex items-center justify-between gap-3 text-xs text-muted-foreground">
          <span id="request-guidance">Use as much original detail as possible.</span>
          <span className="rounded-full bg-muted px-2.5 py-0.5 font-medium tabular-nums text-primary/80">
            {length.toLocaleString()} / {MAX_REQUEST_LENGTH.toLocaleString()}
          </span>
        </div>
        <div className="mt-2 h-1 overflow-hidden rounded-full bg-muted/80">
          <div
            className="h-full rounded-full bg-gradient-to-r from-[#6658E5] to-sky-500 transition-all duration-200"
            style={{ width: `${pct}%` }}
          />
        </div>
        {validationError && (
          <p id="request-error" role="alert" className="mt-2.5 text-sm font-medium text-destructive">
            {validationError}
          </p>
        )}
      </div>

      <div className="flex flex-col-reverse gap-3 sm:flex-row sm:justify-end">
        {isLoading && (
          <Button type="button" variant="outline" onClick={onCancel}>
            <X className="h-4 w-4" aria-hidden="true" />
            Cancel
          </Button>
        )}
        <Button type="submit" disabled={isLoading} className="h-11 sm:min-w-48">
          {isLoading ? (
            <>
              <Loader2 className="h-4 w-4 animate-spin" aria-hidden="true" />
              Analyzing...
            </>
          ) : (
            <>
              <Sparkles className="h-4 w-4" aria-hidden="true" />
              Analyze request
            </>
          )}
        </Button>
      </div>
    </form>
  );
}
