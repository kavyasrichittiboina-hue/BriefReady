import type { PropsWithChildren } from "react";
import { AppHeader } from "@/components/layout/AppHeader";

export function AppLayout({ children }: PropsWithChildren) {
  return (
    <div className="min-h-screen bg-background">
      <AppHeader />
      <main>
        {children}
      </main>
      <footer className="mt-16 border-t border-border/70 bg-white">
        <div className="mx-auto flex max-w-6xl flex-col gap-2 px-4 py-8 text-sm text-muted-foreground sm:flex-row sm:items-center sm:justify-between sm:px-8">
          <p className="font-heading font-semibold text-primary">BriefReady</p>
          <p>Evidence-backed requirements engineering for clearer project briefs.</p>
        </div>
      </footer>
    </div>
  );
}