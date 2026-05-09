import React from "react";

import type { InsightsSummaryResponse } from "../lib/api-client";

type InsightsPanelProps = {
  summary: InsightsSummaryResponse | null;
};

export function InsightsPanel({ summary }: InsightsPanelProps) {
  if (!summary) {
    return (
      <section className="card" style={{ marginTop: "14px" }}>
        <h3>Insights</h3>
        <p>No insights yet. Refresh data to load summary.</p>
      </section>
    );
  }

  return (
    <section className="card" style={{ marginTop: "14px" }}>
      <h3>Insights</h3>
      <p>Period: {summary.period}</p>
      <p>Trend: {summary.engagement_score_trend.map((v) => v.toFixed(2)).join(", ")}</p>

      <h4>Top Niches</h4>
      <ul>
        {summary.top_niches.map((niche) => (
          <li key={niche.name}>
            {niche.name} ({niche.avg_score.toFixed(2)})
          </li>
        ))}
      </ul>

      <h4>Top Templates</h4>
      <ul>
        {summary.top_templates.map((template) => (
          <li key={template.template_id}>
            {template.template_id} ({template.win_rate.toFixed(2)})
          </li>
        ))}
      </ul>
    </section>
  );
}
