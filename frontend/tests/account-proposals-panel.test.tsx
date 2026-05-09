import React from "react";
import { describe, expect, it, vi } from "vitest";
import { render, screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";

import { AccountProposalsPanel } from "../src/components/account-proposals-panel";
import type { AccountProposal } from "../src/lib/api-client";

const proposals: AccountProposal[] = [
  {
    proposal_id: "ap_1",
    created_at: "2026-05-04T10:00:00Z",
    archived_at: null,
    suggested_handle: "@aiprod.playbook",
    primary_niche: "AI Tools & Productivity",
    content_style: "clean cinematic",
    voice: "light practical",
    publishing_mode: "manual_approval",
    confidence: 0.84,
    risk_level: "low",
    status: "proposed",
    reasons: ["High trend velocity"],
    cta_preferences: ["save this"],
    banned_terms: ["guaranteed"],
    banned_topics: ["controversial"],
    preferred_formats: ["reel", "carousel"],
    content_types: ["tool teardown", "workflow comparison"],
    hook_styles: ["time-saved metric", "mistake-first"],
    audience_personas: ["solo founder", "operations lead"],
    example_posts: ["3 automations that saved our ops team 11 hours this week"],
    example_captions: ["Most AI setups fail because the handoff step is vague."],
    generated_samples: [],
    posts_per_niche: 2,
  },
  {
    proposal_id: "ap_2",
    created_at: "2026-05-03T10:00:00Z",
    archived_at: null,
    suggested_handle: "@moneymoves.daily",
    primary_niche: "Personal Finance",
    content_style: "editorial minimal",
    voice: "clear educational",
    publishing_mode: "manual_approval",
    confidence: 0.82,
    risk_level: "low",
    status: "approved",
    reasons: ["Evergreen demand"],
    cta_preferences: ["share with a friend"],
    banned_terms: ["guaranteed"],
    banned_topics: ["controversial"],
    preferred_formats: ["carousel"],
    content_types: ["framework carousel"],
    hook_styles: ["counterintuitive stat"],
    audience_personas: ["new parent"],
    example_posts: ["Emergency fund math for freelancers"],
    example_captions: ["Budgeting is about protecting cashflow."],
    generated_samples: [],
    posts_per_niche: 2,
  },
];

describe("AccountProposalsPanel", () => {
  it("renders generation controls and summary counts", () => {
    render(
      <AccountProposalsPanel
        proposals={proposals}
        count={10}
        onCountChange={() => {}}
        onGenerate={() => {}}
        onApprove={() => {}}
        onReject={() => {}}
        onUnarchive={() => {}}
      />,
    );

    expect(screen.getByLabelText("Number of accounts")).toBeDefined();
    expect(screen.getByText("All Proposals")).toBeDefined();
    expect(screen.getByText("Ready For Review")).toBeDefined();
    expect(screen.getByText("Approved", { selector: "strong" })).toBeDefined();
    expect(screen.queryByLabelText("proposal detail view")).toBeNull();
  });

  it("filters the list and keeps list links in sync", async () => {
    const user = userEvent.setup();
    render(
      <AccountProposalsPanel
        proposals={proposals}
        count={10}
        onCountChange={() => {}}
        onGenerate={() => {}}
        onApprove={() => {}}
        onReject={() => {}}
        onUnarchive={() => {}}
      />,
    );

    await user.click(screen.getByRole("button", { name: "Approved (1)" }));

    expect(screen.getByRole("link", { name: "View proposal details ap_2" })).toBeDefined();
    expect(screen.queryByRole("link", { name: "View proposal details ap_1" })).toBeNull();
    expect(screen.getAllByText("@moneymoves.daily").length).toBeGreaterThan(0);
  });

  it("fires approve and reject actions from list rows", async () => {
    const user = userEvent.setup();
    const onApprove = vi.fn();
    const onReject = vi.fn();

    render(
      <AccountProposalsPanel
        proposals={proposals}
        count={10}
        onCountChange={() => {}}
        onGenerate={() => {}}
        onApprove={onApprove}
        onReject={onReject}
        onUnarchive={() => {}}
      />,
    );

    await user.click(screen.getByRole("button", { name: "Approve proposal ap_1" }));
    expect(onApprove).toHaveBeenCalledWith("ap_1");

    await user.click(screen.getByRole("button", { name: "Reject proposal ap_1" }));
    expect(onReject).toHaveBeenCalledWith("ap_1");
  });

  it("renders restore action for archived proposals", async () => {
    const user = userEvent.setup();
    const onUnarchive = vi.fn();

    render(
      <AccountProposalsPanel
        proposals={[
          {
            ...proposals[0],
            proposal_id: "ap_3",
            status: "archived",
            archived_at: "2026-05-04T12:00:00Z",
          },
        ]}
        count={5}
        onCountChange={() => {}}
        onGenerate={() => {}}
        onApprove={() => {}}
        onReject={() => {}}
        onUnarchive={onUnarchive}
      />,
    );

    await user.click(screen.getByRole("button", { name: "Restore proposal ap_3" }));
    expect(onUnarchive).toHaveBeenCalledWith("ap_3");
  });

  it("renders generation status progress bar", () => {
    render(
      <AccountProposalsPanel
        proposals={proposals}
        count={10}
        onCountChange={() => {}}
        onGenerate={() => {}}
        onApprove={() => {}}
        onReject={() => {}}
        onUnarchive={() => {}}
        generationStatus={{
          isActive: true,
          label: "Generating proposal media...",
          completed: 1,
          total: 3,
          failed: 0,
          etaSeconds: 74,
          elapsedSeconds: 36,
        }}
      />,
    );

    expect(screen.getByLabelText("proposal generation status")).toBeDefined();
    expect(screen.getByLabelText("Proposal generation progress")).toHaveAttribute("max", "3");
    expect(screen.getByText(/Time remaining: 01:14 \| Elapsed: 00:36/)).toBeDefined();
  });

  it("paginates the list view", async () => {
    const user = userEvent.setup();
    const pagedProposals: AccountProposal[] = Array.from({ length: 13 }, (_, index) => ({
      ...proposals[0],
      proposal_id: `ap_page_${index + 1}`,
      suggested_handle: `@paged.handle${index + 1}`,
      generated_samples: [],
      created_at: `2026-05-${String((index % 9) + 1).padStart(2, "0")}T10:00:00Z`,
    }));

    render(
      <AccountProposalsPanel
        proposals={pagedProposals}
        count={10}
        onCountChange={() => {}}
        onGenerate={() => {}}
        onApprove={() => {}}
        onReject={() => {}}
        onUnarchive={() => {}}
      />,
    );

    expect(screen.getByText("Page 1 of 2")).toBeDefined();
    expect(screen.getByRole("link", { name: "View proposal details ap_page_1" })).toBeDefined();
    expect(screen.queryByRole("link", { name: "View proposal details ap_page_13" })).toBeNull();

    await user.click(screen.getByRole("button", { name: "Next proposals page" }));

    expect(screen.getByText("Page 2 of 2")).toBeDefined();
    expect(screen.getByRole("link", { name: "View proposal details ap_page_13" })).toBeDefined();
  });
});
