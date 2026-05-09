import React from "react";
import { render, screen } from "@testing-library/react";
import { describe, expect, it } from "vitest";

import { ExperimentsPanel } from "../src/components/experiments-panel";

describe("ExperimentsPanel", () => {
  it("renders empty state when no experiments", () => {
    render(<ExperimentsPanel report={null} />);

    expect(screen.getByText("Experiments")).toBeInTheDocument();
    expect(screen.getByText(/No experiments yet/i)).toBeInTheDocument();
  });

  it("renders experiment items and summary counters", () => {
    render(
      <ExperimentsPanel
        report={{
          total_active: 1,
          total_completed: 1,
          items: [
            {
              experiment_id: "exp_1",
              axis: "Hook style",
              variant_a: "Question",
              variant_b: "List",
              status: "completed",
              confidence: 0.71,
              recommendation: "Promote list hooks for next cycle",
            },
          ],
        }}
      />,
    );

    expect(screen.getByText(/Active:\s*1\s*\|\s*Completed:\s*1/i)).toBeInTheDocument();
    expect(screen.getByText("Hook style")).toBeInTheDocument();
    expect(screen.getByText(/Promote list hooks/i)).toBeInTheDocument();
  });
});
