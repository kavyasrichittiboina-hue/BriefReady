import { fireEvent, render, screen, waitFor } from "@testing-library/react";
import { beforeEach, describe, expect, it, vi } from "vitest";
import App from "@/App";
import { api } from "@/lib/api";
import { analysisResponse } from "./fixtures/analysisResponse";

describe("Stage 3 analysis workspace", () => {
  beforeEach(() => {
    window.history.replaceState({}, "", "/intake");
  });

  it("validates an empty request", () => {
    render(<App />);
    fireEvent.click(screen.getByRole("button", { name: "Analyze request" }));
    expect(screen.getByRole("alert")).toHaveTextContent("Enter a project request.");
  });

  it("submits the original request and displays the generated brief", async () => {
    vi.spyOn(api, "post").mockResolvedValue({ data: analysisResponse });
    render(<App />);

    const request = analysisResponse.original_request;
    fireEvent.change(screen.getByLabelText("Client project request"), {
      target: { value: request },
    });
    fireEvent.click(screen.getByRole("button", { name: "Analyze request" }));

    await waitFor(() =>
      expect(screen.getByRole("heading", { name: analysisResponse.project_brief.project_title })).toBeInTheDocument(),
    );
    expect(api.post).toHaveBeenCalledWith(
      "/analyze",
      { original_request: request },
      expect.objectContaining({ signal: expect.any(AbortSignal) }),
    );
    expect(screen.getAllByText(request).length).toBeGreaterThanOrEqual(1);
  });
});