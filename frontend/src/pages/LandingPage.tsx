import {
  ArrowRight,
  BadgeCheck,
  CheckCircle2,
  ClipboardCheck,
  Download,
  FileSearch,
  Gauge,
  GitBranch,
  Languages,
  ListChecks,
  MessagesSquare,
  ShieldCheck,
  Sparkles,
  Upload,
  UsersRound,
} from "lucide-react";
import { useNavigate } from "react-router-dom";
import { Button } from "@/components/ui/button";
import { Card } from "@/components/ui/card";

const features = [
  {
    icon: ShieldCheck,
    title: "Evidence-backed requirements",
    description: "Every confirmed requirement stays connected to verified source evidence.",
    cardClass:
      "border-emerald-200/70 bg-gradient-to-br from-white via-white to-emerald-50/60 hover:border-emerald-300",
    iconClass:
      "bg-gradient-to-br from-emerald-500 to-teal-600 text-white shadow-[0_8px_18px_-6px_rgba(16,185,129,0.55)]",
  },
  {
    icon: FileSearch,
    title: "Automatic ambiguity detection",
    description: "Find vague wording that needs measurable clarification.",
    cardClass:
      "border-violet-200/75 bg-gradient-to-br from-white via-white to-violet-50/70 hover:border-violet-300",
    iconClass:
      "bg-gradient-to-br from-violet-500 to-purple-600 text-white shadow-[0_8px_18px_-6px_rgba(139,92,246,0.55)]",
  },
  {
    icon: ListChecks,
    title: "Missing information detection",
    description: "Identify decisions that could affect scope, delivery, or quality.",
    cardClass:
      "border-amber-200/75 bg-gradient-to-br from-white via-white to-amber-50/60 hover:border-amber-300",
    iconClass:
      "bg-gradient-to-br from-amber-500 to-orange-500 text-white shadow-[0_8px_18px_-6px_rgba(245,158,11,0.55)]",
  },
  {
    icon: MessagesSquare,
    title: "Prioritized clarification",
    description: "Receive useful questions ranked by implementation impact.",
    cardClass:
      "border-sky-200/75 bg-gradient-to-br from-white via-white to-sky-50/70 hover:border-sky-300",
    iconClass:
      "bg-gradient-to-br from-sky-500 to-blue-600 text-white shadow-[0_8px_18px_-6px_rgba(14,165,233,0.55)]",
  },
  {
    icon: ClipboardCheck,
    title: "Structured project briefs",
    description: "Turn scattered requests into an organized, editable brief.",
    cardClass:
      "border-indigo-200/75 bg-gradient-to-br from-white via-white to-indigo-50/75 hover:border-indigo-300",
    iconClass:
      "bg-gradient-to-br from-indigo-500 to-[#6658E5] text-white shadow-[0_8px_18px_-6px_rgba(99,102,241,0.55)]",
  },
  {
    icon: BadgeCheck,
    title: "Project readiness",
    description: "See exactly what is understood and what still needs confirmation.",
    cardClass:
      "border-fuchsia-200/65 bg-gradient-to-br from-white via-white to-fuchsia-50/55 hover:border-fuchsia-300",
    iconClass:
      "bg-gradient-to-br from-[#6658E5] to-fuchsia-600 text-white shadow-[0_8px_18px_-6px_rgba(192,38,211,0.45)]",
  },
];

const workflow = [
  {
    number: "01",
    title: "Project Request Input",
    description: "The user submits the original client request, email, or project description.",
    barClass: "from-indigo-500 to-blue-500",
  },
  {
    number: "02",
    title: "Requirement Extraction",
    description: "Gemini analyses the request and extracts potential functional and non-functional requirements.",
    barClass: "from-violet-500 to-indigo-500",
  },
  {
    number: "03",
    title: "Evidence Verification",
    description: "The deterministic evidence validator checks requirements against the original text.",
    barClass: "from-emerald-500 to-teal-500",
  },
  {
    number: "04",
    title: "Gap Detection",
    description: "The system identifies vague wording, missing decisions, assumptions, and unresolved details.",
    barClass: "from-amber-500 to-orange-500",
  },
  {
    number: "05",
    title: "Clarification Questions",
    description: "Prioritized questions help obtain missing information before implementation.",
    barClass: "from-sky-500 to-cyan-500",
  },
  {
    number: "06",
    title: "Project Brief Generation",
    description: "A structured brief organizes objectives, users, constraints, requirements, and deliverables.",
    barClass: "from-purple-500 to-fuchsia-500",
  },
  {
    number: "07",
    title: "Readiness Assessment",
    description: "The final view explains what is understood and what blockers remain.",
    barClass: "from-[#0F1B3D] to-[#6658E5]",
  },
];

const futureEnhancements = [
  {
    icon: GitBranch,
    title: "Multi-Agent AI Architecture",
    description: "Specialized agents for extraction, validation, gap detection, and brief generation.",
    cardClass: "border-indigo-300/70 bg-gradient-to-br from-indigo-50/70 to-white hover:border-indigo-400",
    iconClass: "border-indigo-200 bg-indigo-100/80 text-indigo-700",
    badgeClass: "bg-indigo-100/80 text-indigo-700",
  },
  {
    icon: Upload,
    title: "Document Upload",
    description: "Support for PDF, DOCX, and other project documents.",
    cardClass: "border-blue-300/70 bg-gradient-to-br from-blue-50/70 to-white hover:border-blue-400",
    iconClass: "border-blue-200 bg-blue-100/80 text-blue-700",
    badgeClass: "bg-blue-100/80 text-blue-700",
  },
  {
    icon: FileSearch,
    title: "Advanced Requirement Analysis",
    description: "Semantic understanding, contradiction detection, and duplicate requirement detection.",
    cardClass: "border-violet-300/70 bg-gradient-to-br from-violet-50/70 to-white hover:border-violet-400",
    iconClass: "border-violet-200 bg-violet-100/80 text-violet-700",
    badgeClass: "bg-violet-100/80 text-violet-700",
  },
  {
    icon: UsersRound,
    title: "Interactive Client Collaboration",
    description: "Let clients and development teams answer clarification questions collaboratively.",
    cardClass: "border-cyan-300/70 bg-gradient-to-br from-cyan-50/70 to-white hover:border-cyan-400",
    iconClass: "border-cyan-200 bg-cyan-100/80 text-cyan-700",
    badgeClass: "bg-cyan-100/80 text-cyan-700",
  },
  {
    icon: ListChecks,
    title: "Project Management Integration",
    description: "Connections with Jira, Trello, GitHub, and other project management platforms.",
    cardClass: "border-purple-300/70 bg-gradient-to-br from-purple-50/70 to-white hover:border-purple-400",
    iconClass: "border-purple-200 bg-purple-100/80 text-purple-700",
    badgeClass: "bg-purple-100/80 text-purple-700",
  },
  {
    icon: Download,
    title: "Export Options",
    description: "Export structured briefs to PDF, DOCX, and additional formats.",
    cardClass: "border-emerald-300/70 bg-gradient-to-br from-emerald-50/65 to-white hover:border-emerald-400",
    iconClass: "border-emerald-200 bg-emerald-100/80 text-emerald-700",
    badgeClass: "bg-emerald-100/80 text-emerald-700",
  },
  {
    icon: Languages,
    title: "Multilingual Support",
    description: "Analyze project requests written in different languages.",
    cardClass: "border-fuchsia-300/70 bg-gradient-to-br from-fuchsia-50/65 to-white hover:border-fuchsia-400",
    iconClass: "border-fuchsia-200 bg-fuchsia-100/80 text-fuchsia-700",
    badgeClass: "bg-fuchsia-100/80 text-fuchsia-700",
  },
  {
    icon: Gauge,
    title: "Advanced Readiness Intelligence",
    description: "Detailed risk analysis, complexity assessment, and implementation recommendations.",
    cardClass: "border-amber-300/70 bg-gradient-to-br from-amber-50/65 to-white hover:border-amber-400",
    iconClass: "border-amber-200 bg-amber-100/80 text-amber-700",
    badgeClass: "bg-amber-100/80 text-amber-700",
  },
];

export function LandingPage() {
  const navigate = useNavigate();

  function scrollToSection(id: string) {
    document.getElementById(id)?.scrollIntoView({ behavior: "smooth", block: "start" });
  }

  return (
    <div className="overflow-hidden">
      <section className="relative border-b border-indigo-100/80">
        <div className="hero-grid pointer-events-none absolute inset-0 -z-20 opacity-70" />
        <div className="pointer-events-none absolute inset-0 -z-10 bg-[radial-gradient(circle_at_80%_18%,rgba(124,58,237,0.18),transparent_36%),radial-gradient(circle_at_12%_22%,rgba(59,130,246,0.14),transparent_34%),radial-gradient(circle_at_50%_90%,rgba(15,27,61,0.06),transparent_40%)]" />
        <div className="pointer-events-none absolute -right-24 top-10 -z-10 h-72 w-72 rounded-full bg-purple-400/20 blur-3xl" />
        <div className="pointer-events-none absolute -left-24 bottom-8 -z-10 h-64 w-64 rounded-full bg-sky-400/15 blur-3xl" />

        <div className="mx-auto grid max-w-6xl items-center gap-12 px-4 py-16 sm:px-8 sm:py-20 lg:grid-cols-[1.08fr_0.92fr] lg:py-24">
          <div className="animate-fade-up">
            <div className="mb-5 inline-flex items-center gap-2 rounded-full border border-indigo-200/80 bg-white/85 px-3.5 py-1.5 text-xs font-semibold text-accent shadow-sm backdrop-blur">
              <Sparkles className="h-3.5 w-3.5" aria-hidden="true" />
              Evidence-powered requirements engineering
            </div>
            <h1 className="max-w-3xl font-heading text-4xl font-bold leading-[1.08] tracking-tight text-primary sm:text-5xl lg:text-6xl">
              Turn Vague Requests Into{" "}
              <span className="text-gradient">Clear Project Briefs.</span>
            </h1>
            <p className="mt-6 max-w-2xl text-base leading-7 text-muted-foreground sm:text-lg">
              BriefReady converts client requests into evidence-backed requirements,
              identifies missing decisions, and prepares a transparent plan for action.
            </p>
            <div className="mt-8 flex flex-col gap-3 sm:flex-row">
              <Button
                type="button"
                size="default"
                className="h-12 px-7 text-base"
                onClick={() => navigate("/intake")}
              >
                Start Analysis
                <ArrowRight className="h-4 w-4" />
              </Button>
              <Button
                type="button"
                variant="outline"
                className="h-12 px-7 text-base"
                onClick={() => scrollToSection("features")}
              >
                Explore Features
              </Button>
            </div>
          </div>

          <div className="animate-fade-up delay-150">
            <div className="animated-border-card animate-float-slow">
              <Card className="glass-surface relative overflow-hidden rounded-[1rem] border-0 p-5 shadow-none sm:p-7">
                <div className="pointer-events-none absolute -right-10 -top-10 h-32 w-32 rounded-full bg-violet-400/20 blur-2xl" />
                <div className="pointer-events-none absolute -bottom-10 -left-10 h-28 w-28 rounded-full bg-sky-400/15 blur-2xl" />

                <div className="relative space-y-4">
                  <div className="flex items-center justify-between gap-2">
                    <div className="flex items-center gap-2">
                      <span className="h-2.5 w-2.5 rounded-full bg-gradient-to-r from-[#6658E5] to-sky-500" />
                      <span className="text-sm font-semibold text-primary">Analysis preview</span>
                    </div>
                    <span className="inline-flex items-center gap-1.5 rounded-full border border-emerald-200 bg-emerald-50 px-2.5 py-1 text-xs font-semibold text-emerald-700 shadow-sm">
                      <CheckCircle2 className="h-3.5 w-3.5" aria-hidden="true" />
                      Evidence matched
                    </span>
                  </div>

                  <div className="rounded-xl border border-indigo-100 bg-gradient-to-r from-indigo-50/80 via-white to-sky-50/60 p-4 text-sm font-medium leading-6 text-primary/85 shadow-inner">
                    “Customers can export PDF invoices.”
                  </div>

                  <div className="grid gap-3 sm:grid-cols-2">
                    <div className="rounded-xl border border-emerald-200/90 bg-gradient-to-br from-emerald-50/90 to-white p-4 shadow-sm transition-transform duration-200 hover:-translate-y-0.5">
                      <p className="text-[11px] font-bold uppercase tracking-wider text-emerald-700">
                        Confirmed
                      </p>
                      <p className="mt-1.5 text-sm font-semibold text-primary">
                        Export PDF invoices
                      </p>
                    </div>
                    <div className="rounded-xl border border-amber-200/90 bg-gradient-to-br from-amber-50/90 to-white p-4 shadow-sm transition-transform duration-200 hover:-translate-y-0.5">
                      <p className="text-[11px] font-bold uppercase tracking-wider text-amber-700">
                        Needs detail
                      </p>
                      <p className="mt-1.5 text-sm font-semibold text-primary">
                        Payment and delivery targets
                      </p>
                    </div>
                  </div>

                  <div className="rounded-xl border border-indigo-200/70 bg-gradient-to-r from-lavender/70 via-white to-sky-50/60 p-4">
                    <div className="flex items-center justify-between">
                      <p className="text-xs font-bold uppercase tracking-wider text-accent">
                        Readiness
                      </p>
                      <span className="text-xs font-bold text-primary">75%</span>
                    </div>
                    <div className="mt-3 h-2.5 overflow-hidden rounded-full bg-white shadow-inner">
                      <div className="h-full w-3/4 rounded-full bg-gradient-to-r from-[#6658E5] via-violet-500 to-sky-500 shadow-sm" />
                    </div>
                  </div>
                </div>
              </Card>
            </div>
          </div>
        </div>
      </section>

      <section id="features" className="mx-auto max-w-6xl scroll-mt-24 px-4 py-16 sm:px-8 sm:py-24">
        <div className="mx-auto max-w-2xl text-center animate-fade-up">
          <span className="inline-flex rounded-full border border-indigo-200/70 bg-lavender/70 px-3 py-1 text-xs font-bold uppercase tracking-wider text-accent">
            Why BriefReady
          </span>
          <h2 className="mt-3 font-heading text-3xl font-bold text-primary sm:text-4xl">
            Clarity before implementation
          </h2>
        </div>

        <div className="mt-12 grid gap-5 sm:grid-cols-2 lg:grid-cols-3">
          {features.map((feature, index) => {
            const Icon = feature.icon;
            return (
              <Card
                key={feature.title}
                className={`hover-lift animate-fade-up group border p-6 ${feature.cardClass}`}
                style={{ animationDelay: `${index * 60}ms` }}
              >
                <div
                  className={`flex h-11 w-11 items-center justify-center rounded-xl transition-transform duration-200 group-hover:scale-105 ${feature.iconClass}`}
                >
                  <Icon className="h-5 w-5" />
                </div>
                <h3 className="mt-5 font-heading text-base font-bold text-primary">
                  {feature.title}
                </h3>
                <p className="mt-2 text-sm leading-6 text-muted-foreground">
                  {feature.description}
                </p>
              </Card>
            );
          })}
        </div>
      </section>

      <section
        id="how-it-works"
        className="relative scroll-mt-24 border-y border-indigo-100/80 bg-gradient-to-b from-white via-indigo-50/35 to-white"
      >
        <div className="mx-auto max-w-6xl px-4 py-16 sm:px-8 sm:py-24">
          <div className="mx-auto max-w-2xl text-center animate-fade-up">
            <span className="inline-flex rounded-full border border-indigo-200/70 bg-lavender/70 px-3 py-1 text-xs font-bold uppercase tracking-wider text-accent">
              How It Works
            </span>
            <h2 className="mt-3 font-heading text-3xl font-bold text-primary sm:text-4xl">
              From original request to implementation readiness
            </h2>
            <p className="mt-4 text-sm leading-7 text-muted-foreground sm:text-base">
              A deterministic evidence workflow connects every stage to the original client request.
            </p>
          </div>

          <div className="mt-12 grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
            {workflow.map((step, index) => (
              <div
                key={step.number}
                className="relative animate-fade-up"
                style={{ animationDelay: `${index * 50}ms` }}
              >
                <Card className="hover-lift group relative h-full overflow-hidden border-indigo-100/90 bg-white/95 hover:border-accent/35">
                  <div
                    className={`absolute inset-x-0 top-0 h-1 bg-gradient-to-r ${step.barClass} opacity-85 transition-opacity group-hover:opacity-100`}
                  />
                  <div className="flex items-center justify-between">
                    <span
                      className={`flex h-9 w-9 items-center justify-center rounded-xl bg-gradient-to-br ${step.barClass} text-xs font-bold text-white shadow-sm`}
                    >
                      {step.number}
                    </span>
                    {index < workflow.length - 1 && (
                      <ArrowRight
                        className="hidden h-4 w-4 text-accent/55 transition-transform duration-200 group-hover:translate-x-0.5 lg:block"
                        aria-hidden="true"
                      />
                    )}
                  </div>
                  <h3 className="mt-4 font-heading text-base font-bold text-primary">
                    {step.title}
                  </h3>
                  <p className="mt-2 text-sm leading-6 text-muted-foreground">
                    {step.description}
                  </p>
                </Card>
              </div>
            ))}
          </div>

          <div className="mt-8 flex flex-wrap items-center justify-center gap-2 text-xs font-semibold text-muted-foreground">
            {["Input", "Extraction", "Evidence", "Gaps", "Questions", "Brief", "Readiness"].map(
              (label, index) => (
                <span key={label} className="flex items-center gap-2">
                  <span className="rounded-full border border-indigo-200/80 bg-white px-3.5 py-1.5 text-accent shadow-sm">
                    {label}
                  </span>
                  {index < 6 && (
                    <ArrowRight className="h-3.5 w-3.5 text-accent/50" aria-hidden="true" />
                  )}
                </span>
              ),
            )}
          </div>
        </div>
      </section>

      <section id="future" className="mx-auto max-w-6xl scroll-mt-24 px-4 py-16 sm:px-8 sm:py-24">
        <div className="mx-auto max-w-2xl text-center animate-fade-up">
          <span className="inline-flex rounded-full border border-indigo-200/80 bg-lavender/70 px-3 py-1 text-xs font-bold uppercase tracking-wider text-accent">
            Planned Features
          </span>
          <h2 className="mt-3 font-heading text-3xl font-bold text-primary sm:text-4xl">
            Future Improvements
          </h2>
          <p className="mt-4 text-sm leading-7 text-muted-foreground sm:text-base">
            The following capabilities are part of our future roadmap and are not currently implemented.
          </p>
        </div>

        <div className="mt-12 grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
          {futureEnhancements.map((feature, index) => {
            const Icon = feature.icon;
            return (
              <Card
                key={feature.title}
                className={`hover-lift animate-fade-up border border-dashed ${feature.cardClass}`}
                style={{ animationDelay: `${index * 45}ms` }}
              >
                <div
                  className={`flex h-10 w-10 items-center justify-center rounded-xl border shadow-sm ${feature.iconClass}`}
                >
                  <Icon className="h-5 w-5" />
                </div>
                <span
                  className={`mt-4 inline-flex rounded-full px-2.5 py-0.5 text-[10px] font-bold uppercase tracking-wider ${feature.badgeClass}`}
                >
                  Future scope
                </span>
                <h3 className="mt-2.5 font-heading text-base font-bold text-primary">
                  {feature.title}
                </h3>
                <p className="mt-2 text-sm leading-6 text-muted-foreground">
                  {feature.description}
                </p>
              </Card>
            );
          })}
        </div>
      </section>

      <section id="about" className="mx-auto max-w-6xl scroll-mt-24 px-4 py-12 sm:px-8 sm:py-16">
        <div className="relative overflow-hidden rounded-3xl border border-indigo-400/20 bg-gradient-to-br from-[#0B1228] via-[#17214F] to-[#4338CA] p-8 text-primary-foreground shadow-[0_24px_60px_-16px_rgba(15,27,61,0.45)] sm:p-12">
          <div className="pointer-events-none absolute -right-16 -top-20 h-64 w-64 rounded-full bg-purple-500/30 blur-3xl" />
          <div className="pointer-events-none absolute -bottom-24 left-12 h-56 w-56 rounded-full bg-sky-400/20 blur-3xl" />
          <div className="relative flex flex-col gap-6 sm:flex-row sm:items-center sm:justify-between">
            <div className="max-w-2xl">
              <p className="inline-flex items-center gap-1.5 rounded-full bg-white/10 px-3 py-1 text-xs font-semibold text-indigo-100 backdrop-blur">
                <ShieldCheck className="h-3.5 w-3.5" aria-hidden="true" />
                BriefReady
              </p>
              <h2 className="mt-4 font-heading text-2xl font-bold leading-tight text-white sm:text-3xl">
                Make requirements explicit before implementation begins.
              </h2>
            </div>
            <Button
              type="button"
              variant="outline"
              className="h-12 shrink-0 border-white/30 bg-white px-7 text-base font-semibold text-primary shadow-lg hover:bg-indigo-50"
              onClick={() => navigate("/intake")}
            >
              Start Analysis
              <ArrowRight className="h-4 w-4" />
            </Button>
          </div>
        </div>
      </section>
    </div>
  );
}
