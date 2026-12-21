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
    <header className="sticky top-0 z-40 border-b border-border/70 bg-white/95 text-primary backdrop-blur">
      <div className="mx-auto flex max-w-6xl items-center justify-between px-4 py-3 sm:px-8">
        <button type="button" onClick={() => goHome()} className="text-left">
          <span className="block font-heading text-lg font-semibold tracking-tight">BriefReady</span>
          <span className="hidden text-[11px] text-muted-foreground sm:block">
            Evidence-backed requirements
          </span>
        </button>
        <nav aria-label="Primary navigation" className="hidden items-center gap-6 md:flex">
          <button type="button" onClick={() => goHome()} className="text-sm font-medium hover:text-accent">Home</button>
          <button type="button" onClick={() => goHome("features")} className="text-sm font-medium hover:text-accent">Features</button>
          <button type="button" onClick={() => goHome("how-it-works")} className="text-sm font-medium hover:text-accent">How It Works</button>
          <button type="button" onClick={() => goHome("future")} className="text-sm font-medium hover:text-accent">Future Roadmap</button>
          <button type="button" onClick={() => goHome("about")} className="text-sm font-medium hover:text-accent">About</button>
        </nav>
        <Button type="button" size="sm" onClick={() => navigate("/intake")}>
          Start Analysis
        </Button>
      </div>
      <nav aria-label="Mobile navigation" className="flex justify-between border-t border-border/60 px-4 py-2 md:hidden">
        <button type="button" onClick={() => goHome()} className="text-xs font-medium">Home</button>
        <button type="button" onClick={() => goHome("features")} className="text-xs font-medium">Features</button>
        <button type="button" onClick={() => goHome("how-it-works")} className="text-xs font-medium">How It Works</button>
        <button type="button" onClick={() => goHome("future")} className="text-xs font-medium">Future</button>
        <button type="button" onClick={() => goHome("about")} className="text-xs font-medium">About</button>
      </nav>
    </header>
  );
}
import { useLocation, useNavigate } from "react-router-dom";
import { Button } from "@/components/ui/button";
