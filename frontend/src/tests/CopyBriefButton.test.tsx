import { fireEvent, render, screen, waitFor } from "@testing-library/react";
import { beforeEach, describe, expect, it, vi } from "vitest";
import { CopyBriefButton } from "@/components/brief/CopyBriefButton";
import { DeliverablesChecklist } from "@/components/brief/DeliverablesChecklist";
import { EditableBriefPanel } from "@/components/brief/EditableBriefPanel";
import { ResultsPage } from "@/pages/ResultsPage";
import { analysisResponse } from "./fixtures/analysisResponse";

describe("Stage 5 structured brief", () => {
  beforeEach(() => {
    Object.defineProperty(navigator, "clipboard", {
      configurable: true,
      value: { writeText: vi.fn().mockResolvedValue(undefined) },
    });
  });

  it("copies the supplied brief text", async () => {
    const text = ["# Brief Ready", "Original source is preserved."].join("\n");
    render(<CopyBriefButton text={text} />);
    fireEvent.click(screen.getByRole("button", { name: "Copy brief" }));
    await waitFor(() =>
      expect(navigator.clipboard.writeText).toHaveBeenCalledWith(text),
    );
    expect(screen.getByRole("button", { name: "Copied" })).toBeInTheDocument();
  });

  it("allows editable brief fields and reports changes", () => {
    const onChange = vi.fn();
    render(
      <EditableBriefPanel
        brief={analysisResponse.project_brief}
        onChange={onChange}
      />,
    );
    const title = screen.getByLabelText("Project title");
    fireEvent.change(title, { target: { value: "Updated project title" } });
    expect(onChange).toHaveBeenCalled();
    expect(screen.getByDisplayValue("Updated project title")).toBeInTheDocument();
  });

  it("renders deliverables as an interactive checklist", () => {
    render(
      <DeliverablesChecklist
        deliverables={analysisResponse.project_brief.deliverables}
      />,
    );
    expect(screen.getByText("0 / 1 complete")).toBeInTheDocument();
    fireEvent.click(screen.getByRole("checkbox"));
    expect(screen.getByText("1 / 1 complete")).toBeInTheDocument();
  });

  it("shows an empty deliverables state", () => {
    render(<DeliverablesChecklist deliverables={[]} />);
    expect(
      screen.getByText("No deliverables are explicitly supported by confirmed evidence."),
    ).toBeInTheDocument();
  });

  it("keeps edited title and summary synchronized in the Stage 5 results view", () => {
    render(
      <ResultsPage
        data={analysisResponse}
        onNewAnalysis={vi.fn()}
      />,
    );
    fireEvent.change(screen.getByLabelText("Project title"), {
      target: { value: "A revised project brief" },
    });
    fireEvent.change(screen.getByLabelText("Project summary"), {
      target: { value: "A revised summary." },
    });
    expect(screen.getByRole("heading", { name: "A revised project brief" })).toBeInTheDocument();
    expect(screen.getAllByText("A revised summary.").length).toBeGreaterThanOrEqual(1);
  });
});