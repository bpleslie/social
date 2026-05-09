import React from "react";

import type { DraftQueueResponse } from "../lib/api-client";

type DraftQueuePanelProps = {
  queue: DraftQueueResponse | null;
  onApprove?: (draftId: string) => void;
  onReject?: (draftId: string) => void;
  onComplianceCheck?: (draftId: string) => void;
};

export function DraftQueuePanel({
  queue,
  onApprove,
  onReject,
  onComplianceCheck,
}: DraftQueuePanelProps): React.ReactElement {
  return (
    <section className="card" style={{ marginTop: "12px" }}>
      <h3>Draft Queue</h3>
      {!queue || queue.items.length === 0 ? <p>No drafts available.</p> : null}

      {queue ? <p>Total drafts: {queue.total}</p> : null}

      {queue && queue.items.length > 0 ? (
        <table className="table" aria-label="draft-queue-table">
          <thead>
            <tr>
              <th>Niche</th>
              <th>Format</th>
              <th>Hook</th>
              <th>Status</th>
              <th>Compliance</th>
              <th>Actions</th>
            </tr>
          </thead>
          <tbody>
            {queue.items.map((item) => (
              <tr key={item.draft_id}>
                <td>{item.niche}</td>
                <td>{item.format}</td>
                <td>{item.hook}</td>
                <td>{item.status}</td>
                <td>{item.compliance_status}</td>
                <td>
                  {item.status === "pending_review" ? (
                    <>
                      <button
                        aria-label={`Approve draft ${item.draft_id}`}
                        onClick={() => onApprove?.(item.draft_id)}
                        style={{ marginRight: "4px" }}
                      >
                        Approve
                      </button>
                      <button
                        aria-label={`Reject draft ${item.draft_id}`}
                        onClick={() => onReject?.(item.draft_id)}
                        style={{ marginRight: "4px" }}
                      >
                        Reject
                      </button>
                      <button
                        aria-label={`Check compliance for draft ${item.draft_id}`}
                        onClick={() => onComplianceCheck?.(item.draft_id)}
                      >
                        Check
                      </button>
                    </>
                  ) : (
                    <span>{item.status}</span>
                  )}
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      ) : null}
    </section>
  );
}
