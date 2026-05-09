import React from "react";
import { render, screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { describe, expect, it, vi } from "vitest";

import { DraftQueuePanel } from "../src/components/draft-queue-panel";

const pendingDraft = {
  draft_id: "dr_1",
  niche: "AI Tools & Productivity",
  format: "reel",
  hook: "3 AI workflows to save 2 hours/day",
  status: "pending_review" as const,
  compliance_status: "clear" as const,
  created_at: "2026-01-01T00:00:00Z",
};

describe("DraftQueuePanel", () => {
  it("renders empty state when there are no drafts", () => {
    render(<DraftQueuePanel queue={null} />);

    expect(screen.getByText("Draft Queue")).toBeInTheDocument();
    expect(screen.getByText(/No drafts available/i)).toBeInTheDocument();
  });

  it("renders draft rows when data is provided", () => {
    render(
      <DraftQueuePanel
        queue={{ total: 1, items: [pendingDraft] }}
      />,
    );

    expect(screen.getByText("Total drafts: 1")).toBeInTheDocument();
    expect(screen.getByText("AI Tools & Productivity")).toBeInTheDocument();
    expect(screen.getByText(/3 AI workflows/i)).toBeInTheDocument();
  });

  it("calls onApprove when approve button is clicked", async () => {
    const onApprove = vi.fn();
    render(
      <DraftQueuePanel queue={{ total: 1, items: [pendingDraft] }} onApprove={onApprove} />,
    );

    await userEvent.click(screen.getByRole("button", { name: /Approve draft dr_1/i }));
    expect(onApprove).toHaveBeenCalledWith("dr_1");
  });

  it("calls onReject when reject button is clicked", async () => {
    const onReject = vi.fn();
    render(
      <DraftQueuePanel queue={{ total: 1, items: [pendingDraft] }} onReject={onReject} />,
    );

    await userEvent.click(screen.getByRole("button", { name: /Reject draft dr_1/i }));
    expect(onReject).toHaveBeenCalledWith("dr_1");
  });

  it("calls onComplianceCheck when check button is clicked", async () => {
    const onComplianceCheck = vi.fn();
    render(
      <DraftQueuePanel
        queue={{ total: 1, items: [pendingDraft] }}
        onComplianceCheck={onComplianceCheck}
      />,
    );

    await userEvent.click(screen.getByRole("button", { name: /Check compliance for draft dr_1/i }));
    expect(onComplianceCheck).toHaveBeenCalledWith("dr_1");
  });
});
