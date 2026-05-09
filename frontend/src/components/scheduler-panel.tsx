import React from "react";

import type { OptimizerWeightsResponse, SchedulerRecommendationsResponse } from "../lib/api-client";

type SchedulerPanelProps = {
  recommendations: SchedulerRecommendationsResponse | null;
  weights: OptimizerWeightsResponse | null;
};

export function SchedulerPanel({ recommendations, weights }: SchedulerPanelProps): React.ReactElement {
  return (
    <section className="card" style={{ marginTop: "12px" }}>
      <h3>Scheduler &amp; Optimizer</h3>

      <div style={{ marginBottom: "10px" }}>
        <h4>Recommended Posts</h4>
        {!recommendations || recommendations.slots.length === 0 ? (
          <p>No slot recommendations.</p>
        ) : (
          <table className="table" aria-label="scheduler-slots-table">
            <thead>
              <tr>
                <th>Format</th>
                <th>Scheduled at</th>
              </tr>
            </thead>
            <tbody>
              {recommendations.slots.map((slot, idx) => (
                <tr key={`${slot.scheduled_at}-${idx}`}>
                  <td>{slot.format}</td>
                  <td>{slot.scheduled_at}</td>
                </tr>
              ))}
            </tbody>
          </table>
        )}
      </div>

      <div>
        <h4>Optimizer Weights</h4>
        {!weights ? (
          <p>No optimizer data.</p>
        ) : (
          <div>
            <p>
              <strong>Niches:</strong>{" "}
              {Object.entries(weights.niches)
                .map(([k, v]) => `${k}: ${v.toFixed(2)}`)
                .join(" | ")}
            </p>
            <p>
              <strong>Formats:</strong>{" "}
              {Object.entries(weights.formats)
                .map(([k, v]) => `${k}: ${v.toFixed(2)}`)
                .join(" | ")}
            </p>
          </div>
        )}
      </div>
    </section>
  );
}
