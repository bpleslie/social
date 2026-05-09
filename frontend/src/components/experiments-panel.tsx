import React from "react";

import type { ExperimentsSummaryResponse } from "../lib/api-client";

type ExperimentsPanelProps = {
  report: ExperimentsSummaryResponse | null;
};

export function ExperimentsPanel({ report }: ExperimentsPanelProps): React.ReactElement {
  return (
    <section className="card" style={{ marginTop: "12px" }}>
      <h3>Experiments</h3>
      {!report || report.items.length === 0 ? <p>No experiments yet.</p> : null}

      {report ? (
        <p>
          Active: {report.total_active} | Completed: {report.total_completed}
        </p>
      ) : null}

      {report && report.items.length > 0 ? (
        <table className="table" aria-label="experiments-table">
          <thead>
            <tr>
              <th>Axis</th>
              <th>Variants</th>
              <th>Status</th>
              <th>Confidence</th>
              <th>Recommendation</th>
            </tr>
          </thead>
          <tbody>
            {report.items.map((item) => (
              <tr key={item.experiment_id}>
                <td>{item.axis}</td>
                <td>
                  {item.variant_a} vs {item.variant_b}
                </td>
                <td>{item.status}</td>
                <td>{Math.round(item.confidence * 100)}%</td>
                <td>{item.recommendation}</td>
              </tr>
            ))}
          </tbody>
        </table>
      ) : null}
    </section>
  );
}
