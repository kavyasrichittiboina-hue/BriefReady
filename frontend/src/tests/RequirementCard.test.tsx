import { render, screen } from "@testing-library/react";
import { describe, expect, it } from "vitest";
import { ClassificationBadge } from "@/components/analysis/ClassificationBadge";
import { GapsPanel } from "@/components/analysis/GapsPanel";
import { OriginalRequestCard } from "@/components/analysis/OriginalRequestCard";
import { RequirementCard } from "@/components/analysis/RequirementCard";
import { VaguePhrasesPanel } from "@/components/analysis/VaguePhrasesPanel";
import { analysisResponse } from "./fixtures/analysisResponse";

describe("Stage 4 evidence engine", () => {
  it("renders confirmed and unclear classification badges", () => {
    const { rerender } = render(<ClassificationBadge classification="CONFIRMED" />);
    expect(screen.getByText("Confirmed")).toBeInTheDocument();
    rerender(<ClassificationBadge classification="UNCLEAR" />);
    expect(screen.getByText("Unclear")).toBeInTheDocument();
  });

  it("shows exact evidence and source offsets for a confirmed requirement", () => {
    const requirement = analysisResponse.confirmed_requirements[0];
    render(
      <RequirementCard
        requirement={requirement}
        originalRequest={analysisResponse.original_request}
      />,
    );
    expect(screen.getByText(/REQ-001/)).toBeInTheDocument();
    expect(screen.getAllByText(/Customers can export PDF invoices/i).length).toBeGreaterThan(0);
    expect(screen.getByText(/45/)).toBeInTheDocument();
  });

  it("shows the missing-evidence state for an unclear requirement", () => {
    const requirement = analysisResponse.unclear_requirements[0];
    render(
      <RequirementCard
        requirement={requirement}
        originalRequest={analysisResponse.original_request}
      />,
    );
    expect(screen.getByText("No verified source quotation is available.")).toBeInTheDocument();
    expect(screen.getByText(/missing evidence/i)).toBeInTheDocument();
  });

  it("preserves and highlights Unicode original text safely", () => {
    render(
      <OriginalRequestCard
        originalRequest={analysisResponse.original_request}
        requirements={analysisResponse.confirmed_requirements}
        vague={analysisResponse.vague_wording}
      />,
    );
    expect(screen.getByRole("heading", { name: "Original client request" })).toBeInTheDocument();
    expect(screen.getAllByText(/Customers can export PDF invoices/i).length).toBeGreaterThan(0);
  });

  it("renders vague wording, gaps, and clarification questions without invented data", () => {
    render(
      <>
        <VaguePhrasesPanel findings={analysisResponse.vague_wording} />
        <GapsPanel findings={analysisResponse.missing_information} />
      </>,
    );
    expect(screen.getAllByText(/modern/i).length).toBeGreaterThan(0);
    expect(screen.getByText("Specific performance expectations are missing.")).toBeInTheDocument();
  });
});