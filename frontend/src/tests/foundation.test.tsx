import { fireEvent, render, screen } from "@testing-library/react";
import { beforeEach } from "vitest";
import { describe, expect, it } from "vitest";
import App from "@/App";
import { Button } from "@/components/ui/button";
import { cn } from "@/lib/utils";

describe("Stage 1 foundation", () => {
  beforeEach(() => {
    window.history.replaceState({}, "", "/");
  });

  it("renders the application shell", () => {
    render(<App />);
    expect(screen.getByRole("heading", { level: 1 })).toHaveTextContent(/clear project briefs/i);
  });

  it("navigates from the landing page to project intake", () => {
    render(<App />);
    fireEvent.click(screen.getAllByRole("button", { name: "Start Analysis" })[0]);
    expect(window.location.pathname).toBe("/intake");
    expect(screen.getByRole("heading", { name: /turn vague requests/i })).toBeInTheDocument();
  });

  it("shows the complete workflow and labels future enhancements", () => {
    render(<App />);
    expect(screen.getByRole("heading", { name: "Project Request Input" })).toBeInTheDocument();
    expect(screen.getByRole("heading", { name: "Readiness Assessment" })).toBeInTheDocument();
    expect(screen.getByText("Future Improvements")).toBeInTheDocument();
    expect(screen.getAllByText("Future scope").length).toBeGreaterThanOrEqual(8);
  });

  it("merges conflicting Tailwind classes", () => {
    expect(cn("px-2", "px-4")).toBe("px-4");
  });

  it("does not submit forms unless asked to", () => {
    render(<Button>Copy</Button>);
    expect(screen.getByRole("button", { name: "Copy" })).toHaveAttribute("type", "button");
  });

  it("can style a child element as a button", () => {
    render(
      <Button asChild>
        <a href="/">Home</a>
      </Button>,
    );
    expect(screen.getByRole("link", { name: "Home" })).toHaveClass("bg-accent");
  });
});
