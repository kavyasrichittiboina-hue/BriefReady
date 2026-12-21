import { ShieldCheck } from "lucide-react";
import type { PropsWithChildren } from "react";
import { AppHeader } from "@/components/layout/AppHeader";

export function AppLayout({ children }: PropsWithChildren) {
  return (
    <div className="flex min-h-screen flex-col bg-background">
      <AppHeader />
      <main className="flex-1">{children}</main>
      <footer className="mt-20 border-t border-indigo-100/80 bg-gradient-to-b from-white/70 to-indigo-50/40 backdrop-blur">
        <div className="mx-auto flex max-w-6xl flex-col gap-3 px-4 py-8 text-sm text-muted-foreground sm:flex-row sm:items-center sm:justify-between sm:px-8">
          <div className="flex items-center gap-2">
            <span className="flex h-7 w-7 items-center justify-center rounded-lg bg-gradient-to-br from-[#0F1B3D] to-[#6658E5] text-white shadow-sm">
              <ShieldCheck className="h-4 w-4" aria-hidden="true" />
            </span>
            <p className="font-heading font-bold text-primary">
              Brief<span className="text-accent">Ready</span>
            </p>
          </div>
          <p className="text-xs sm:text-sm">
            Evidence-backed requirements engineering for clearer project briefs.
          </p>
        </div>
      </footer>
    </div>
  );
}
