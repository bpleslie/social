import React from "react";

import type { ValidatePostRunResponse } from "../lib/api-client";

type ValidationPanelProps = {
  onValidate: (postRunId: string, window: "6h" | "24h") => void;
  results: ValidatePostRunResponse[];
};

export function ValidationPanel({ onValidate, results }: ValidationPanelProps) {
  const [postRunId, setPostRunId] = React.useState("pr_1");
  const [window, setWindow] = React.useState<"6h" | "24h">("6h");

  return (
    <section className="card" style={{ marginTop: "14px" }}>
      <h3>Validation</h3>
      <div style={{ display: "flex", gap: "8px", alignItems: "center", marginBottom: "8px" }}>
        <label>
          Post run id
          <input
            aria-label="Post run id"
            value={postRunId}
            onChange={(event) => setPostRunId(event.target.value)}
            style={{ marginLeft: "8px" }}
          />
        </label>
        <label>
          Validation window
          <select
            aria-label="Validation window"
            value={window}
            onChange={(event) => setWindow(event.target.value as "6h" | "24h")}
            style={{ marginLeft: "8px" }}
          >
            <option value="6h">6h</option>
            <option value="24h">24h</option>
          </select>
        </label>
        <button onClick={() => onValidate(postRunId, window)}>Run validation</button>
      </div>

      {!results.length ? (
        <p>Run validation to see checkpoint results.</p>
      ) : (
        <table style={{ width: "100%", borderCollapse: "collapse" }}>
          <thead>
            <tr>
              <th align="left">Post Run</th>
              <th align="left">Window</th>
              <th align="left">Score</th>
              <th align="left">Label</th>
            </tr>
          </thead>
          <tbody>
            {results.map((result) => (
              <tr key={`${result.post_run_id}-${result.window}`}>
                <td>{result.post_run_id}</td>
                <td>{result.window}</td>
                <td>{result.engagement_score.toFixed(4)}</td>
                <td>{result.label}</td>
              </tr>
            ))}
          </tbody>
        </table>
      )}
    </section>
  );
}
