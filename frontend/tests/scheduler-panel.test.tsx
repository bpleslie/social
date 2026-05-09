import React from "react";
import { render, screen } from "@testing-library/react";
import { describe, expect, it } from "vitest";

import { SchedulerPanel } from "../src/components/scheduler-panel";

describe("SchedulerPanel", () => {
  it("renders empty states when no data", () => {
    render(<SchedulerPanel recommendations={null} weights={null} />);

    expect(screen.getByText("Scheduler & Optimizer")).toBeInTheDocument();
    expect(screen.getByText(/No slot recommendations/i)).toBeInTheDocument();
    expect(screen.getByText(/No optimizer data/i)).toBeInTheDocument();
  });

  it("renders slot recommendations and optimizer weights", () => {
    render(
      <SchedulerPanel
        recommendations={{
          slots: [
            { format: "reel", scheduled_at: "2026-01-02T10:00:00Z" },
            { format: "carousel", scheduled_at: "2026-01-04T15:00:00Z" },
          ],
          generated_at: "2026-01-01T00:00:00Z",
        }}
        weights={{
          niches: { "AI Tools & Productivity": 1.08, "Personal Finance": 0.92 },
          formats: { reel: 1.08, carousel: 0.92 },
          hook_styles: { list: 1.08, question: 1.0 },
          updated_at: "2026-01-01T00:00:00Z",
        }}
      />,
    );

    expect(screen.getByText("reel")).toBeInTheDocument();
    expect(screen.getByText(/AI Tools/i)).toBeInTheDocument();
  });
});
