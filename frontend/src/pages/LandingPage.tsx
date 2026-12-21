import {
  ArrowRight,
  BadgeCheck,
  ClipboardCheck,
  Download,
  GitBranch,
  FileSearch,
  Gauge,
  Languages,
  ListChecks,
  MessagesSquare,
  Upload,
  UsersRound,
  ShieldCheck,
} from "lucide-react";
import { useNavigate } from "react-router-dom";
import { Button } from "@/components/ui/button";
import { Card } from "@/components/ui/card";

const features = [
  {
    icon: ShieldCheck,
    title: "Evidence-backed requirements",
    description: "Every confirmed requirement stays connected to verified source evidence.",
  },
  {
    icon: FileSearch,
    title: "Automatic ambiguity detection",
    description: "Find vague wording that needs measurable clarification.",
  },
  {
    icon: ListChecks,
    title: "Missing information detection",
    description: "Identify decisions that could affect scope, delivery, or quality.",
  },
  {
    icon: MessagesSquare,
    title: "Prioritized clarification",
    description: "Receive useful questions ranked by implementation impact.",
  },
  {
    icon: ClipboardCheck,
    title: "Structured project briefs",
    description: "Turn scattered requests into an organized, editable brief.",
  },
  {
    icon: BadgeCheck,
    title: "Project readiness",
    description: "See exactly what is understood and what still needs confirmation.",
  },
];

const workflow = [
  {
    number: "01",
    title: "Project Request Input",
    description: "The user submits the original client request, email, or project description.",
  },
  {
    number: "02",
    title: "Requirement Extraction",
    description: "Gemini analyses the request and extracts potential functional and non-functional requirements.",
  },
  {
    number: "03",
    title: "Evidence Verification",
    description: "The deterministic evidence validator checks requirements against the original text.",
  },
  {
    number: "04",
    title: "Gap Detection",
    description: "The system identifies vague wording, missing decisions, assumptions, and unresolved details.",
  },
  {
    number: "05",
    title: "Clarification Questions",
    description: "Prioritized questions help obtain missing information before implementation.",
  },
  {
    number: "06",
    title: "Project Brief Generation",
    description: "A structured brief organizes objectives, users, constraints, requirements, and deliverables.",
  },
  {
    number: "07",
    title: "Readiness Assessment",
    description: "The final view explains what is understood and what blockers remain.",
  },
];

const futureEnhancements = [
  {
    icon: GitBranch,
    title: "Multi-Agent AI Architecture",
    description: "Specialized agents for extraction, validation, gap detection, and brief generation.",
  },
  {
    icon: Upload,
    title: "Document Upload",
    description: "Support for PDF, DOCX, and other project documents.",
  },
  {
    icon: FileSearch,
    title: "Advanced Requirement Analysis",
    description: "Semantic understanding, contradiction detection, and duplicate requirement detection.",
  },
  {
    icon: UsersRound,
    title: "Interactive Client Collaboration",
    description: "Let clients and development teams answer clarification questions collaboratively.",
  },
  {
    icon: ListChecks,
    title: "Project Management Integration",
    description: "Connections with Jira, Trello, GitHub, and other project management platforms.",
  },
  {
    icon: Download,
    title: "Export Options",
    description: "Export structured briefs to PDF, DOCX, and additional formats.",
  },
  {
    icon: Languages,
    title: "Multilingual Support",
    description: "Analyze project requests written in different languages.",
  },
  {
    icon: Gauge,
    title: "Advanced Readiness Intelligence",
    description: "Detailed risk analysis, complexity assessment, and implementation recommendations.",
  },
];

export function LandingPage() {
  const navigate = useNavigate();

  function scrollToSection(id: string) {
    document.getElementById(id)?.scrollIntoView({ behavior: "smooth", block: "start" });
  }

  return (
    <div className="overflow-hidden">
      <section className="relative border-b border-border/70">
        <div className="absolute inset-0 -z-10 bg-[radial-gradient(circle_at_85%_15%,rgba(105,65,198,0.16),transparent_28%),radial-gradient(circle_at_10%_70%,rgba(16,24,40,0.08),transparent_25%)]" />
        <div className="mx-auto grid max-w-6xl items-center gap-10 px-4 py-16 sm:px-8 sm:py-20 lg:grid-cols-[1.08fr_0.92fr] lg:py-24">
          <div>
            <div className="mb-5 inline-flex items-center gap-2 rounded-full border border-accent/20 bg-accent/5 px-3 py-1.5 text-xs font-semibold text-accent">
              Evidence-powered requirements engineering
            </div>
            <h1 className="max-w-3xl font-heading text-4xl font-semibold leading-[1.08] tracking-tight text-primary sm:text-5xl lg:text-6xl">
              Turn Vague Requests Into Clear Project Briefs.
            </h1>
            <p className="mt-6 max-w-2xl text-base leading-7 text-muted-foreground sm:text-lg">
              BriefReady converts client requests into evidence-backed requirements,
              identifies missing decisions, and prepares a transparent plan for action.
            </p>
            <div className="mt-8 flex flex-col gap-3 sm:flex-row">
              <Button
                type="button"
                size="default"
                className="h-12 px-6"
                onClick={() => navigate("/intake")}
              >
                Start Analysis
                <ArrowRight className="h-4 w-4" />
              </Button>
              <Button
                type="button"
                variant="outline"
                className="h-12 px-6"
                onClick={() => scrollToSection("features")}
              >
                Explore Features
              </Button>
            </div>
          </div>

          <Card className="relative overflow-hidden border-accent/20 p-5 shadow-[0_24px_80px_rgba(16,24,40,0.12)] sm:p-7">
            <div className="absolute right-0 top-0 h-28 w-28 rounded-full bg-accent/10 blur-2xl" />
            <div className="relative space-y-4">
              <div className="flex items-center justify-between">
                <span className="text-sm font-semibold">Analysis preview</span>
                <span className="rounded-full bg-green-50 px-2.5 py-1 text-xs font-semibold text-green-700">
                  Evidence matched
                </span>
              </div>
              <div className="rounded-xl bg-muted/70 p-4 text-sm leading-6 text-muted-foreground">
                “Customers can export PDF invoices.”
              </div>
              <div className="grid gap-3 sm:grid-cols-2">
                <div className="rounded-xl border border-green-200 bg-green-50/70 p-4">
                  <p className="text-xs font-semibold uppercase text-green-700">Confirmed</p>
                  <p className="mt-2 text-sm font-medium">Export PDF invoices</p>
                </div>
                <div className="rounded-xl border border-amber-200 bg-amber-50/70 p-4">
                  <p className="text-xs font-semibold uppercase text-amber-700">Needs detail</p>
                  <p className="mt-2 text-sm font-medium">Payment and delivery targets</p>
                </div>
              </div>
              <div className="rounded-xl border border-accent/20 bg-accent/5 p-4">
                <p className="text-xs font-semibold text-accent">Readiness</p>
                <div className="mt-3 h-2 overflow-hidden rounded-full bg-white">
                  <div className="h-full w-3/4 rounded-full bg-accent" />
                </div>
              </div>
            </div>
          </Card>
        </div>
      </section>

      <section id="features" className="mx-auto max-w-6xl scroll-mt-24 px-4 py-16 sm:px-8 sm:py-20">
        <div className="mx-auto max-w-2xl text-center">
          <p className="text-sm font-semibold text-accent">Why BriefReady</p>
          <h2 className="mt-2 font-heading text-3xl font-semibold text-primary sm:text-4xl">
            Clarity before implementation
          </h2>
        </div>
        <div className="mt-10 grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
          {features.map((feature) => {
            const Icon = feature.icon;
            return (
              <Card key={feature.title} className="transition duration-200 hover:-translate-y-1 hover:shadow-lg">
                <div className="flex h-10 w-10 items-center justify-center rounded-lg bg-accent/10 text-accent">
                  <Icon className="h-5 w-5" />
                </div>
                <h3 className="mt-4 font-heading text-base font-semibold">{feature.title}</h3>
                <p className="mt-2 text-sm leading-6 text-muted-foreground">{feature.description}</p>
              </Card>
            );
          })}
        </div>
      </section>

      <section id="how-it-works" className="border-y border-border/70 bg-white">
        <div className="mx-auto max-w-6xl px-4 py-16 sm:px-8 sm:py-20">
          <div className="mx-auto max-w-2xl text-center">
            <p className="text-sm font-semibold text-accent">How It Works</p>
            <h2 className="mt-2 font-heading text-3xl font-semibold text-primary sm:text-4xl">
              From original request to implementation readiness
            </h2>
            <p className="mt-4 text-sm leading-7 text-muted-foreground sm:text-base">
              A deterministic evidence workflow connects every stage to the original client request.
            </p>
          </div>

          <div className="mt-10 grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
            {workflow.map((step, index) => (
              <div key={step.number} className="relative">
                <Card className="h-full border-border/80 transition duration-200 hover:-translate-y-1 hover:border-accent/30 hover:shadow-lg">
                  <div className="flex items-center justify-between">
                    <span className="flex h-9 w-9 items-center justify-center rounded-full bg-accent text-xs font-bold text-white">
                      {step.number}
                    </span>
                    {index < workflow.length - 1 && (
                      <ArrowRight className="hidden h-4 w-4 text-accent/60 lg:block" aria-hidden="true" />
                    )}
                  </div>
                  <h3 className="mt-4 font-heading text-base font-semibold">{step.title}</h3>
                  <p className="mt-2 text-sm leading-6 text-muted-foreground">{step.description}</p>
                </Card>
              </div>
            ))}
          </div>

          <div className="mt-6 flex flex-wrap items-center justify-center gap-2 text-xs font-semibold text-muted-foreground">
            {["Input", "Extraction", "Evidence", "Gaps", "Questions", "Brief", "Readiness"].map((label, index) => (
              <span key={label} className="flex items-center gap-2">
                <span className="rounded-full border border-accent/20 bg-accent/5 px-3 py-1.5 text-accent">
                  {label}
                </span>
                {index < 6 && <ArrowRight className="h-3.5 w-3.5 text-muted-foreground" aria-hidden="true" />}
              </span>
            ))}
          </div>
        </div>
      </section>

      <section id="future" className="mx-auto max-w-6xl scroll-mt-24 px-4 py-16 sm:px-8 sm:py-20">
        <div className="mx-auto max-w-2xl text-center">
          <span className="inline-flex rounded-full border border-accent/20 bg-accent/5 px-3 py-1 text-xs font-semibold uppercase tracking-wide text-accent">
            Planned Features
          </span>
          <h2 className="mt-3 font-heading text-3xl font-semibold text-primary sm:text-4xl">
            Future Improvements
          </h2>
          <p className="mt-4 text-sm leading-7 text-muted-foreground sm:text-base">
            The following capabilities are part of our future roadmap and are not currently implemented.
          </p>
        </div>
        <div className="mt-10 grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
          {futureEnhancements.map((feature) => {
            const Icon = feature.icon;
            return (
              <Card key={feature.title} className="border-dashed border-accent/25 bg-accent/[0.025]">
                <div className="flex h-10 w-10 items-center justify-center rounded-lg border border-accent/15 bg-white text-accent">
                  <Icon className="h-5 w-5" />
                </div>
                <span className="mt-4 block text-[11px] font-bold uppercase tracking-wide text-accent">
                  Future scope
                </span>
                <h3 className="mt-2 font-heading text-base font-semibold">{feature.title}</h3>
                <p className="mt-2 text-sm leading-6 text-muted-foreground">{feature.description}</p>
              </Card>
            );
          })}
        </div>
      </section>

      <section id="about" className="mx-auto max-w-6xl px-4 py-16 sm:px-8">
        <Card className="overflow-hidden border-primary/10 bg-primary text-primary-foreground">
          <div className="flex flex-col gap-6 sm:flex-row sm:items-center sm:justify-between">
            <div className="max-w-2xl">
              <p className="text-sm font-semibold text-white/70">BriefReady</p>
              <h2 className="mt-2 font-heading text-2xl font-semibold sm:text-3xl">
                Make requirements explicit before implementation begins.
              </h2>
            </div>
            <Button
              type="button"
              variant="outline"
              className="border-white/30 bg-white text-primary hover:bg-white/90"
              onClick={() => navigate("/intake")}
            >
              Start Analysis
            </Button>
          </div>
        </Card>
      </section>
    </div>
  );
}
