import type { HTMLAttributes } from "react";
import { cn } from "@/lib/utils";

export function Card({ className, ...props }: HTMLAttributes<HTMLDivElement>) {
  return (
    <div
      className={cn(
        "rounded-2xl border border-border/80 bg-card/95 p-5 shadow-soft transition-all duration-200 sm:p-6",
        className,
      )}
      {...props}
    />
  );
}
