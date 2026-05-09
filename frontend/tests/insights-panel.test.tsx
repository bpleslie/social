import React from "react";
import { render, screen } from "@testing-library/react";

import { InsightsPanel } from "../src/components/insights-panel";

describe("InsightsPanel", () => {
  it("renders summary metrics", () => {
    render(
      <InsightsPanel
        summary={{
          period: "last_30_days",
          engagement_score_trend: [0.62, 0.65, 0.7],
          top_niches: [{ name: "AI Tools & Productivity", avg_score: 0.79 }],
          top_templates: [{ template_id: "tpl_1", win_rate: 0.61 }],
        }}
      />,
    );

    expect(screen.getByText(/last_30_days/)).toBeInTheDocument();
    expect(screen.getByText(/AI Tools & Productivity/)).toBeInTheDocument();
    expect(screen.getByText(/tpl_1/)).toBeInTheDocument();
  });

  it("shows empty state when no summary", () => {
    render(<InsightsPanel summary={null} />);

    expect(screen.getByText("No insights yet. Refresh data to load summary."))
      .toBeInTheDocument();
  });
});
