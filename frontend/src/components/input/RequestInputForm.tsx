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
    <form onSubmit={handleSubmit} className="space-y-4" noValidate>
      <div>
        <label htmlFor="original-request" className="mb-2 block text-sm font-semibold">
          Client project request
        </label>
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
          className="w-full resize-y rounded-xl border border-input bg-card px-4 py-3 text-base leading-7 shadow-sm outline-none transition focus:border-accent focus:ring-2 focus:ring-accent/20 disabled:cursor-not-allowed disabled:opacity-70"
          aria-describedby="request-guidance request-error"
        />
        <div className="mt-2 flex items-center justify-between gap-3 text-xs text-muted-foreground">
          <span id="request-guidance">Use as much original detail as possible.</span>
          <span>{length.toLocaleString()} / {MAX_REQUEST_LENGTH.toLocaleString()}</span>
        </div>
        {validationError && (
          <p id="request-error" role="alert" className="mt-2 text-sm font-medium text-destructive">
            {validationError}
          </p>
        )}
      </div>

      <div className="flex flex-col-reverse gap-3 sm:flex-row sm:justify-end">
        {isLoading && (
          <Button type="button" variant="outline" onClick={onCancel}>
            Cancel
          </Button>
        )}
        <Button type="submit" disabled={isLoading} className="sm:min-w-44">
          {isLoading ? "Analyzing..." : "Analyze request"}
        </Button>
      </div>
    </form>
  );
}