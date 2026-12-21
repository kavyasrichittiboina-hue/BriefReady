import { ShieldCheck } from "lucide-react";
import { useLocation, useNavigate } from "react-router-dom";
import { Button } from "@/components/ui/button";

export function AppHeader() {
  const navigate = useNavigate();
  const location = useLocation();

  function goHome(section?: "features" | "how-it-works" | "future" | "about") {
    if (location.pathname !== "/") {
      navigate("/");
      if (section) {
        window.setTimeout(() => {
          document.getElementById(section)?.scrollIntoView({ behavior: "smooth" });
        }, 50);
      }
      return;
    }
    if (section) {
      document.getElementById(section)?.scrollIntoView({ behavior: "smooth" });
    } else {
      window.scrollTo({ top: 0, behavior: "smooth" });
    }
  }

  return (
    <header className="sticky top-0 z-40 border-b border-indigo-100/80 bg-white/80 text-primary shadow-[0_4px_24px_-12px_rgba(15,27,61,0.12)] backdrop-blur-xl">
      <div className="mx-auto flex max-w-6xl items-center justify-between px-4 py-3 sm:px-8">
        <button
          type="button"
          onClick={() => goHome()}
          className="group flex items-center gap-2.5 text-left transition-opacity hover:opacity-90"
        >
          <span className="flex h-9 w-9 items-center justify-center rounded-xl bg-gradient-to-br from-[#0F1B3D] via-[#4F46E5] to-[#7C3AED] text-white shadow-[0_6px_16px_-4px_rgba(102,88,229,0.5)] transition-transform duration-200 group-hover:scale-105">
            <ShieldCheck className="h-5 w-5" aria-hidden="true" />
          </span>
          <span>
            <span className="block font-heading text-lg font-bold tracking-tight text-primary">
              Brief<span className="text-accent">Ready</span>
            </span>
            <span className="hidden text-[11px] font-medium text-muted-foreground sm:block">
              Evidence-backed requirements
            </span>
          </span>
        </button>

        <nav aria-label="Primary navigation" className="hidden items-center gap-1 md:flex">
          {[
            { label: "Home", section: undefined },
            { label: "Features", section: "features" as const },
            { label: "How It Works", section: "how-it-works" as const },
            { label: "Future Roadmap", section: "future" as const },
            { label: "About", section: "about" as const },
          ].map((item) => (
            <button
              key={item.label}
              type="button"
              onClick={() => goHome(item.section)}
              className="rounded-lg px-3 py-1.5 text-sm font-medium text-muted-foreground transition-all duration-150 hover:bg-lavender/70 hover:text-accent"
            >
              {item.label}
            </button>
          ))}
        </nav>

        <Button type="button" size="sm" onClick={() => navigate("/intake")}>
          Start Analysis
        </Button>
      </div>

      <nav
        aria-label="Mobile navigation"
        className="flex justify-between gap-1 overflow-x-auto border-t border-indigo-100/70 bg-white/70 px-3 py-2 md:hidden"
      >
        <button
          type="button"
          onClick={() => goHome()}
          className="rounded-md px-2 py-1 text-xs font-medium text-muted-foreground transition hover:bg-lavender/70 hover:text-accent"
        >
          Home
        </button>
        <button
          type="button"
          onClick={() => goHome("features")}
          className="rounded-md px-2 py-1 text-xs font-medium text-muted-foreground transition hover:bg-lavender/70 hover:text-accent"
        >
          Features
        </button>
        <button
          type="button"
          onClick={() => goHome("how-it-works")}
          className="rounded-md px-2 py-1 text-xs font-medium text-muted-foreground transition hover:bg-lavender/70 hover:text-accent"
        >
          How It Works
        </button>
        <button
          type="button"
          onClick={() => goHome("future")}
          className="rounded-md px-2 py-1 text-xs font-medium text-muted-foreground transition hover:bg-lavender/70 hover:text-accent"
        >
          Future
        </button>
        <button
          type="button"
          onClick={() => goHome("about")}
          className="rounded-md px-2 py-1 text-xs font-medium text-muted-foreground transition hover:bg-lavender/70 hover:text-accent"
        >
          About
        </button>
      </nav>
    </header>
  );
}
