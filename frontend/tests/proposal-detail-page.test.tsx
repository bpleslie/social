import React from "react";
import { render, screen, waitFor } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { beforeEach, describe, expect, it, vi } from "vitest";

import ProposalDetailPage from "../src/app/proposals/[proposalId]/page";
import type { AccountProposal } from "../src/lib/api-client";

const mockUseParams = vi.fn();
const mockGetAccountProposal = vi.fn();
const mockMaterializeAccountConfigFromProposal = vi.fn();
const mockApproveAccountProposal = vi.fn();
const mockArchiveAccountProposal = vi.fn();
const mockUnarchiveAccountProposal = vi.fn();

vi.mock("next/navigation", () => ({
  useParams: () => mockUseParams(),
}));

vi.mock("next/link", () => ({
  default: ({ href, children }: { href: string; children: React.ReactNode }) => (
    <a href={href}>{children}</a>
  ),
}));

vi.mock("../src/components/app-shell", () => ({
  AppShell: ({ title, subtitle, actions, children }: { title: string; subtitle: string; actions?: React.ReactNode; children: React.ReactNode }) => (
    <div>
      <h1>{title}</h1>
      <p>{subtitle}</p>
      {actions}
      {children}
    </div>
  ),
}));

vi.mock("../src/lib/api-client", () => ({
  getAccountProposal: (...args: unknown[]) => mockGetAccountProposal(...args),
  materializeAccountConfigFromProposal: (...args: unknown[]) => mockMaterializeAccountConfigFromProposal(...args),
  approveAccountProposal: (...args: unknown[]) => mockApproveAccountProposal(...args),
  archiveAccountProposal: (...args: unknown[]) => mockArchiveAccountProposal(...args),
  unarchiveAccountProposal: (...args: unknown[]) => mockUnarchiveAccountProposal(...args),
}));

function buildProposal(overrides: Partial<AccountProposal> = {}): AccountProposal {
  return {
    proposal_id: "ap_123",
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
    generated_samples: [
      {
        asset_type: "image",
        provider: "runway-sim",
        generation_status: "preview_ready",
        asset_url: "https://example.com/sample.png",
        provider_error: "",
        continuity_key: "cont_1",
        recurring_characters: ["Alex the systems coach"],
        theme_message: "Prioritize repeatable systems",
        visual_motif: "UI overlays",
        voice_guardrail: "Stay practical and specific.",
        format: "carousel",
        hook: "The workflow most teams skip",
        angle: "mistake-first breakdown",
        visual_prompt: "Clean product workflow collage",
        production_spec: {},
        editing_notes: ["Open with contrast"],
        engagement_rationale: ["Fast payoff improves retention"],
        cover_text: "Skip this bottleneck",
        caption: "Most automation stacks break at handoff.",
        hashtags: ["#automation"],
        cta: "save this",
      },
    ],
    posts_per_niche: 2,
    ...overrides,
  };
}

describe("ProposalDetailPage", () => {
  beforeEach(() => {
    mockUseParams.mockReturnValue({ proposalId: "ap_123" });
    mockGetAccountProposal.mockReset();
    mockMaterializeAccountConfigFromProposal.mockReset();
    mockApproveAccountProposal.mockReset();
    mockArchiveAccountProposal.mockReset();
    mockUnarchiveAccountProposal.mockReset();
  });

  it("loads proposal details from the route param", async () => {
    mockGetAccountProposal.mockResolvedValue(buildProposal());

    render(<ProposalDetailPage />);

    expect(screen.getByText("Loading proposal details...")).toBeInTheDocument();
    expect(await screen.findByText("@aiprod.playbook")).toBeInTheDocument();
    expect(screen.getByText(/Proposal ID: ap_123/)).toBeInTheDocument();
    expect(screen.getByRole("link", { name: "Back to list" })).toHaveAttribute("href", "/proposals");
    expect(mockGetAccountProposal).toHaveBeenCalledWith("ws_1", "ap_123");
  });

  it("approves a proposal and materializes config first", async () => {
    const proposal = buildProposal();
    const approvedProposal = buildProposal({ status: "approved" });
    mockGetAccountProposal.mockResolvedValue(proposal);
    mockMaterializeAccountConfigFromProposal.mockResolvedValue({});
    mockApproveAccountProposal.mockResolvedValue(approvedProposal);

    const user = userEvent.setup();
    render(<ProposalDetailPage />);

    await screen.findByText("@aiprod.playbook");
    await user.click(screen.getByRole("button", { name: "Approve" }));

    await waitFor(() => {
      expect(mockMaterializeAccountConfigFromProposal).toHaveBeenCalledWith("ws_1", proposal, true);
      expect(mockApproveAccountProposal).toHaveBeenCalledWith("ws_1", "ap_123");
    });
    expect(await screen.findByRole("button", { name: "Approved" })).toBeDisabled();
  });

  it("restores archived proposals", async () => {
    const archivedProposal = buildProposal({
      status: "archived",
      archived_at: "2026-05-04T11:00:00Z",
    });
    const restoredProposal = buildProposal({ status: "proposed" });
    mockGetAccountProposal.mockResolvedValue(archivedProposal);
    mockUnarchiveAccountProposal.mockResolvedValue(restoredProposal);

    const user = userEvent.setup();
    render(<ProposalDetailPage />);

    await screen.findByText("@aiprod.playbook");
    await user.click(screen.getByRole("button", { name: "Restore" }));

    await waitFor(() => {
      expect(mockUnarchiveAccountProposal).toHaveBeenCalledWith("ws_1", "ap_123");
    });
    expect(await screen.findByRole("button", { name: "Approve" })).toBeInTheDocument();
  });

  it("shows pending replicate status without additional polling requests", async () => {
    mockGetAccountProposal.mockResolvedValue(
      buildProposal({
        generated_samples: [
          {
            asset_type: "image",
            provider: "replicate",
            generation_status: "processing",
            asset_url: "https://api.replicate.com/v1/predictions/pred_123",
            provider_error: "",
            continuity_key: "cont_1",
            recurring_characters: ["Alex the systems coach"],
            theme_message: "Prioritize repeatable systems",
            visual_motif: "UI overlays",
            voice_guardrail: "Stay practical and specific.",
            format: "carousel",
            hook: "The workflow most teams skip",
            angle: "mistake-first breakdown",
            visual_prompt: "Clean product workflow collage",
            production_spec: {},
            editing_notes: ["Open with contrast"],
            engagement_rationale: ["Fast payoff improves retention"],
            cover_text: "Skip this bottleneck",
            caption: "Most automation stacks break at handoff.",
            hashtags: ["#automation"],
            cta: "save this",
          },
        ],
      }),
    );

    render(<ProposalDetailPage />);

    await screen.findByText("Asset is still generating with Replicate. Refresh later to check status.");
  });
});