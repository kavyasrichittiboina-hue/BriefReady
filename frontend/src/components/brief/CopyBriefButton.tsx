import { Check, Copy } from "lucide-react";
import { useEffect, useRef, useState } from "react";
import { Button } from "@/components/ui/button";

export function CopyBriefButton({
  text,
  disabled = false,
}: {
  text: string;
  disabled?: boolean;
}) {
  const [state, setState] = useState<"idle" | "copied" | "error">("idle");
  const timer = useRef<number | null>(null);

  useEffect(() => () => {
    if (timer.current !== null) window.clearTimeout(timer.current);
  }, []);

  async function copy() {
    try {
      if (navigator.clipboard?.writeText) {
        await navigator.clipboard.writeText(text);
      } else {
        const textarea = document.createElement("textarea");
        textarea.value = text;
        textarea.style.position = "fixed";
        textarea.style.opacity = "0";
        document.body.appendChild(textarea);
        textarea.select();
        const copied = document.execCommand("copy");
        document.body.removeChild(textarea);
        if (!copied) throw new Error("Clipboard copy failed.");
      }
      setState("copied");
    } catch {
      setState("error");
    }
    if (timer.current !== null) window.clearTimeout(timer.current);
    timer.current = window.setTimeout(() => setState("idle"), 2500);
  }

  return (
    <div className="flex items-center gap-3">
      <Button
        type="button"
        onClick={() => void copy()}
        disabled={disabled}
        className={
          state === "copied"
            ? "bg-emerald-600 text-white shadow-[0_8px_20px_-6px_rgba(16,185,129,0.5)] hover:bg-emerald-600"
            : ""
        }
        style={state === "copied" ? { backgroundImage: "none" } : undefined}
      >
        {state === "copied" ? (
          <>
            <Check className="h-4 w-4" aria-hidden="true" />
            Copied
          </>
        ) : (
          <>
            <Copy className="h-4 w-4" aria-hidden="true" />
            Copy brief
          </>
        )}
      </Button>
      {state === "error" && (
        <span role="alert" className="text-sm font-medium text-destructive">
          Copy failed. Select and copy the brief manually.
        </span>
      )}
    </div>
  );
}
