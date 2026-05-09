import { describe, expect, it, vi } from "vitest";

import {
  approveAccountProposal,
  approveDraft,
  approveNichePlan,
  archiveAccountProposal,
  generateAccountProposals,
  getAccountProposal,
  listAccountProposals,
  materializeAccountConfigFromProposal,
  checkDraftCompliance,
  createAccount,
  createJob,
  createWorkspace,
  addWorkspaceMember,
  listWorkspaceMembers,
  unarchiveAccountProposal,
  failJob,
  generateNichePlan,
  getCalendar,
  getDraftQueue,
  getExperimentsSummary,
  getInsightsSummary,
  getMediaPredictionStatus,
  getOptimizerWeights,
  getSchedulerRecommendations,
  listAccounts,
  listJobs,
  rejectDraft,
  validatePostRun,
  updateAccount,
} from "../src/lib/api-client";


describe("api-client", () => {
  it("lists accounts", async () => {
    vi.stubGlobal(
      "fetch",
      vi.fn().mockResolvedValue({
        ok: true,
        json: async () => ({ items: [{ id: "acc_1", handle: "@demo" }], total: 1 }),
      }),
    );

    const res = await listAccounts("ws_1");
    expect(res.total).toBe(1);
    expect(res.items[0].id).toBe("acc_1");
  });

  it("lists jobs", async () => {
    vi.stubGlobal(
      "fetch",
      vi.fn().mockResolvedValue({
        ok: true,
        json: async () => ({ items: [{ id: "job_1", status: "queued" }], total: 1 }),
      }),
    );

    const res = await listJobs("acc_1");
    expect(res.items[0].id).toBe("job_1");
  });

  it("creates and fails job", async () => {
    const fetchMock = vi
      .fn()
      .mockResolvedValueOnce({
        ok: true,
        json: async () => ({ id: "job_1", account_id: "acc_1", job_type: "publish_job", status: "queued", payload: {}, result: null, attempt: 1, error_message: null, created_at: "2026-01-01T00:00:00Z" }),
      })
      .mockResolvedValueOnce({
        ok: true,
        json: async () => ({ job_id: "job_1", job_type: "publish_job", status: "retry_scheduled", attempt: 2, error_code: "PROVIDER_TIMEOUT", retryable: true, next_retry_at: "2026-01-01T00:02:00Z" }),
      });
    vi.stubGlobal("fetch", fetchMock);

    const created = await createJob({
      account_id: "acc_1",
      job_type: "publish_job",
      payload: { post_run_id: "pr_1" },
    });
    expect(created.id).toBe("job_1");

    const failed = await failJob("job_1", {
      error_code: "PROVIDER_TIMEOUT",
      retryable: true,
      attempt: 1,
    });
    expect(failed.status).toBe("retry_scheduled");
  });

  it("creates and updates account", async () => {
    const fetchMock = vi
      .fn()
      .mockResolvedValueOnce({
        ok: true,
        json: async () => ({
          id: "acc_9",
          workspace_id: "ws_1",
          platform: "instagram",
          handle: "@new_account",
          status: "active",
          publishing_mode: "manual_approval",
          is_enabled: true,
          created_at: "2026-01-01T00:00:00Z",
        }),
      })
      .mockResolvedValueOnce({
        ok: true,
        json: async () => ({
          id: "acc_9",
          workspace_id: "ws_1",
          platform: "instagram",
          handle: "@new_account",
          status: "active",
          publishing_mode: "full_autonomous",
          is_enabled: true,
          created_at: "2026-01-01T00:00:00Z",
        }),
      });
    vi.stubGlobal("fetch", fetchMock);

    const created = await createAccount({
      workspace_id: "ws_1",
      platform: "instagram",
      handle: "@new_account",
      publishing_mode: "manual_approval",
    });
    expect(created.id).toBe("acc_9");

    const updated = await updateAccount("acc_9", {
      publishing_mode: "full_autonomous",
      is_enabled: true,
    });
    expect(updated.publishing_mode).toBe("full_autonomous");
  });

  it("passes pagination and sort params for account and job listing", async () => {
    const fetchMock = vi
      .fn()
      .mockResolvedValueOnce({
        ok: true,
        json: async () => ({ items: [], total: 0, page: 2, page_size: 10 }),
      })
      .mockResolvedValueOnce({
        ok: true,
        json: async () => ({ items: [], total: 0, page: 1, page_size: 5 }),
      });
    vi.stubGlobal("fetch", fetchMock);

    await listAccounts("ws_1", { page: 2, pageSize: 10, sort: "handle_asc" });
    await listJobs("acc_1", { page: 1, pageSize: 5, sort: "job_type_asc" });

    expect(fetchMock).toHaveBeenNthCalledWith(
      1,
      expect.stringContaining("/accounts?workspace_id=ws_1&page=2&page_size=10&sort=handle_asc"),
      expect.any(Object),
    );
    expect(fetchMock).toHaveBeenNthCalledWith(
      2,
      expect.stringContaining("/jobs?account_id=acc_1&page=1&page_size=5&sort=job_type_asc"),
      expect.any(Object),
    );
  });

  it("passes status filter for job listing", async () => {
    const fetchMock = vi.fn().mockResolvedValue({
      ok: true,
      json: async () => ({ items: [], total: 0, page: 1, page_size: 25 }),
    });
    vi.stubGlobal("fetch", fetchMock);

    await listJobs("acc_9", { status: "dead_letter" });

    expect(fetchMock).toHaveBeenCalledWith(
      expect.stringContaining("/jobs?account_id=acc_9&status=dead_letter"),
      expect.any(Object),
    );
  });

  it("passes is_enabled filter for account listing", async () => {
    const fetchMock = vi.fn().mockResolvedValue({
      ok: true,
      json: async () => ({ items: [], total: 0, page: 1, page_size: 25 }),
    });
    vi.stubGlobal("fetch", fetchMock);

    await listAccounts("ws_1", { isEnabled: false });

    expect(fetchMock).toHaveBeenCalledWith(
      expect.stringContaining("/accounts?workspace_id=ws_1&is_enabled=false"),
      expect.any(Object),
    );
  });

  it("generates and approves niche plans", async () => {
    const fetchMock = vi
      .fn()
      .mockResolvedValueOnce({
        ok: true,
        json: async () => ({
          plan_id: "np_1",
          status: "pending_approval",
          recommended_niches: [{ name: "AI Tools & Productivity", score: 0.9, reasons: ["fit"] }],
        }),
      })
      .mockResolvedValueOnce({
        ok: true,
        json: async () => ({
          plan_id: "np_1",
          status: "approved",
          approved_niches: ["AI Tools & Productivity"],
        }),
      });
    vi.stubGlobal("fetch", fetchMock);

    const generated = await generateNichePlan("acc_1", {
      planning_date: "2026-05-03",
      max_niches: 3,
    });
    expect(generated.plan_id).toBe("np_1");

    const approved = await approveNichePlan("np_1", {
      approved_niches: ["AI Tools & Productivity"],
    });
    expect(approved.status).toBe("approved");
  });

  it("validates post run at selected checkpoint", async () => {
    const fetchMock = vi.fn().mockResolvedValue({
      ok: true,
      json: async () => ({
        post_run_id: "pr_1",
        window: "6h",
        engagement_score: 0.77,
        label: "winner",
      }),
    });
    vi.stubGlobal("fetch", fetchMock);

    const result = await validatePostRun("pr_1", {
      window: "6h",
      metrics: {
        reach: 10000,
        saves: 500,
        shares: 300,
        video_starts: 8000,
        video_completions: 3600,
        likes: 1500,
        comments: 140,
      },
    });

    expect(result.label).toBe("winner");
    expect(fetchMock).toHaveBeenCalledWith(
      expect.stringContaining("/post-runs/pr_1/validate"),
      expect.any(Object),
    );
  });

  it("gets account insights summary", async () => {
    const fetchMock = vi.fn().mockResolvedValue({
      ok: true,
      json: async () => ({
        period: "last_30_days",
        engagement_score_trend: [0.62, 0.65, 0.7],
        top_niches: [{ name: "AI Tools & Productivity", avg_score: 0.79 }],
        top_templates: [{ template_id: "tpl_1", win_rate: 0.61 }],
      }),
    });
    vi.stubGlobal("fetch", fetchMock);

    const summary = await getInsightsSummary("acc_1");
    expect(summary.period).toBe("last_30_days");
    expect(summary.top_niches[0].name).toBe("AI Tools & Productivity");
  });

  it("gets account experiments summary", async () => {
    const fetchMock = vi.fn().mockResolvedValue({
      ok: true,
      json: async () => ({
        items: [
          {
            experiment_id: "exp_1",
            axis: "Hook style",
            variant_a: "Question",
            variant_b: "List",
            status: "active",
            confidence: 0.5,
            recommendation: "Wait",
          },
        ],
        total_active: 1,
        total_completed: 0,
      }),
    });
    vi.stubGlobal("fetch", fetchMock);

    const summary = await getExperimentsSummary("acc_1");
    expect(summary.total_active).toBe(1);
    expect(summary.items[0].axis).toBe("Hook style");
  });

  it("gets account draft queue", async () => {
    const fetchMock = vi.fn().mockResolvedValue({
      ok: true,
      json: async () => ({
        total: 1,
        items: [
          {
            draft_id: "dr_1",
            niche: "AI Tools & Productivity",
            format: "reel",
            hook: "3 AI workflows",
            status: "pending_review",
            compliance_status: "clear",
            created_at: "2026-01-01T00:00:00Z",
          },
        ],
      }),
    });
    vi.stubGlobal("fetch", fetchMock);

    const queue = await getDraftQueue("acc_1");
    expect(queue.total).toBe(1);
    expect(queue.items[0].draft_id).toBe("dr_1");
  });

  it("gets account calendar", async () => {
    const fetchMock = vi.fn().mockResolvedValue({
      ok: true,
      json: async () => ({
        total: 1,
        items: [
          {
            slot_id: "slot_1",
            draft_id: "dr_1",
            scheduled_at: "2026-01-02T14:00:00Z",
            status: "scheduled",
            niche: "AI Tools & Productivity",
            format: "reel",
          },
        ],
      }),
    });
    vi.stubGlobal("fetch", fetchMock);

    const calendar = await getCalendar("acc_1");
    expect(calendar.total).toBe(1);
    expect(calendar.items[0].slot_id).toBe("slot_1");
  });

  it("approves and rejects drafts", async () => {
    const fetchMock = vi
      .fn()
      .mockResolvedValueOnce({
        ok: true,
        json: async () => ({ draft_id: "dr_1", status: "approved" }),
      })
      .mockResolvedValueOnce({
        ok: true,
        json: async () => ({ draft_id: "dr_2", status: "rejected", reason: "off-brand" }),
      });
    vi.stubGlobal("fetch", fetchMock);

    const approved = await approveDraft("dr_1");
    expect(approved.status).toBe("approved");

    const rejected = await rejectDraft("dr_2", "off-brand");
    expect(rejected.status).toBe("rejected");
    expect(rejected.reason).toBe("off-brand");
  });

  it("gets scheduler recommendations", async () => {
    const fetchMock = vi.fn().mockResolvedValue({
      ok: true,
      json: async () => ({
        slots: [{ format: "reel", scheduled_at: "2026-01-02T10:00:00Z" }],
        generated_at: "2026-01-01T00:00:00Z",
      }),
    });
    vi.stubGlobal("fetch", fetchMock);

    const rec = await getSchedulerRecommendations("acc_1");
    expect(rec.slots[0].format).toBe("reel");
    expect(fetchMock).toHaveBeenCalledWith(
      expect.stringContaining("/scheduler/recommendations"),
      expect.any(Object),
    );
  });

  it("gets optimizer weights", async () => {
    const fetchMock = vi.fn().mockResolvedValue({
      ok: true,
      json: async () => ({
        niches: { "AI Tools & Productivity": 1.08 },
        formats: { reel: 1.08 },
        hook_styles: { list: 1.08 },
        updated_at: "2026-01-01T00:00:00Z",
      }),
    });
    vi.stubGlobal("fetch", fetchMock);

    const weights = await getOptimizerWeights("acc_1");
    expect(weights.niches["AI Tools & Productivity"]).toBe(1.08);
  });

  it("checks draft compliance", async () => {
    const fetchMock = vi.fn().mockResolvedValue({
      ok: true,
      json: async () => ({
        draft_id: "dr_1",
        compliance_status: "clear",
        violations: [],
        reason: "No policy issues detected.",
      }),
    });
    vi.stubGlobal("fetch", fetchMock);

    const result = await checkDraftCompliance("dr_1");
    expect(result.compliance_status).toBe("clear");
    expect(result.violations).toHaveLength(0);
    expect(fetchMock).toHaveBeenCalledWith(
      expect.stringContaining("/drafts/dr_1/compliance-check"),
      expect.any(Object),
    );
  });

  it("creates a workspace", async () => {
    const fetchMock = vi.fn().mockResolvedValue({
      ok: true,
      json: async () => ({ id: "ws_1", name: "Acme Corp", created_at: "2026-01-01T00:00:00Z" }),
    });
    vi.stubGlobal("fetch", fetchMock);
    const ws = await createWorkspace("Acme Corp");
    expect(ws.id).toBe("ws_1");
    expect(fetchMock).toHaveBeenCalledWith(
      expect.stringContaining("/workspaces"),
      expect.objectContaining({ method: "POST" }),
    );
  });

  it("adds a workspace member", async () => {
    const fetchMock = vi.fn().mockResolvedValue({
      ok: true,
      json: async () => ({ id: 1, workspace_id: "ws_1", user_id: "u_1", role: "editor", added_at: "2026-01-01T00:00:00Z" }),
    });
    vi.stubGlobal("fetch", fetchMock);
    const member = await addWorkspaceMember("ws_1", "u_1", "editor");
    expect(member.role).toBe("editor");
    expect(fetchMock).toHaveBeenCalledWith(
      expect.stringContaining("/workspaces/ws_1/members"),
      expect.objectContaining({ method: "POST" }),
    );
  });

  it("lists workspace members", async () => {
    const fetchMock = vi.fn().mockResolvedValue({
      ok: true,
      json: async () => ({ items: [{ id: 1, workspace_id: "ws_1", user_id: "u_1", role: "owner", added_at: "" }], total: 1 }),
    });
    vi.stubGlobal("fetch", fetchMock);
    const result = await listWorkspaceMembers("ws_1");
    expect(result.total).toBe(1);
    expect(result.items[0].role).toBe("owner");
  });

  it("generates account proposals", async () => {
    const fetchMock = vi.fn().mockResolvedValue({
      ok: true,
      json: async () => ({
        items: [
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
            generated_samples: [
              {
                format: "reel",
                asset_type: "video",
                provider: "runway-sim",
                generation_status: "preview_ready",
                asset_url: "https://samplelib.com/lib/preview/mp4/sample-5s.mp4",
                hook: "The AI Tools & Productivity metric high-performing solo founders track before posting",
                angle: "tool teardown for solo founder using a time-saved metric opener",
                visual_prompt: "Create a vertical video for Instagram about AI Tools & Productivity.",
                production_spec: { aspect_ratio: "9:16" },
                editing_notes: ["Place value proposition in first 1-2 seconds."],
                engagement_rationale: ["Early hook improves 3-second hold rate."],
                cover_text: "Tool teardown for AI",
                caption: "AI Tools & Productivity does not need more noise, it needs clearer execution.",
                hashtags: ["aitoolsandproductivity"],
                cta: "save this",
              },
            ],
            posts_per_niche: 2,
          },
        ],
        total: 1,
      }),
    });
    vi.stubGlobal("fetch", fetchMock);

    const result = await generateAccountProposals("ws_1", 10);
    expect(result.total).toBe(1);
    expect(fetchMock).toHaveBeenCalledWith(
      expect.stringContaining("/workspaces/ws_1/agent/account-proposals:generate?count=10"),
      expect.objectContaining({ method: "POST" }),
    );
  });

  it("materializes account config from proposal", async () => {
    const fetchMock = vi.fn().mockResolvedValue({
      ok: true,
      json: async () => ({
        account: { id: "acc_1", workspace_id: "ws_1", platform: "instagram", handle: "@aiprod.playbook", publishing_mode: "manual_approval" },
        materialized_config: {},
        daily_planning_job: {},
        generation_job: {},
        nightly_optimizer_job: {},
        agent_inputs: {},
      }),
    });
    vi.stubGlobal("fetch", fetchMock);

    await materializeAccountConfigFromProposal(
      "ws_1",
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
        generated_samples: [
          {
            format: "reel",
            asset_type: "video",
            provider: "runway-sim",
            generation_status: "preview_ready",
            asset_url: "https://samplelib.com/lib/preview/mp4/sample-5s.mp4",
            provider_error: "",
            continuity_key: "abc123def456",
            recurring_characters: ["Alex the systems coach", "Casey the no-fluff mentor"],
            theme_message: "Prioritize repeatable systems over one-off hacks",
            visual_motif: "mobile UI close-ups with step labels",
            voice_guardrail: "Keep narration consistently light practical, concrete, and non-hype.",
            hook: "The AI Tools & Productivity metric high-performing solo founders track before posting",
            angle: "tool teardown for solo founder using a time-saved metric opener",
            visual_prompt: "Create a vertical video for Instagram about AI Tools & Productivity.",
            production_spec: { aspect_ratio: "9:16" },
            editing_notes: ["Place value proposition in first 1-2 seconds."],
            engagement_rationale: ["Early hook improves 3-second hold rate."],
            cover_text: "Tool teardown for AI",
            caption: "AI Tools & Productivity does not need more noise, it needs clearer execution.",
            hashtags: ["aitoolsandproductivity"],
            cta: "save this",
          },
        ],
        posts_per_niche: 2,
      },
      true,
    );

    expect(fetchMock).toHaveBeenCalledWith(
      expect.stringContaining("/workspaces/ws_1/agent/account-config:materialize"),
      expect.objectContaining({ method: "POST" }),
    );
  });

  it("archives a proposal", async () => {
    const fetchMock = vi.fn().mockResolvedValue({
      ok: true,
      json: async () => ({
        proposal_id: "ap_1",
        created_at: "2026-05-04T10:00:00Z",
        archived_at: "2026-05-04T11:00:00Z",
        suggested_handle: "@aiprod.playbook",
        primary_niche: "AI Tools & Productivity",
        content_style: "clean cinematic",
        voice: "light practical",
        publishing_mode: "manual_approval",
        confidence: 0.84,
        risk_level: "low",
        status: "archived",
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
            format: "reel",
            asset_type: "video",
            provider: "runway-sim",
            generation_status: "preview_ready",
            asset_url: "https://samplelib.com/lib/preview/mp4/sample-5s.mp4",
            hook: "The AI Tools & Productivity metric high-performing solo founders track before posting",
            angle: "tool teardown for solo founder using a time-saved metric opener",
            visual_prompt: "Create a vertical video for Instagram about AI Tools & Productivity.",
            production_spec: { aspect_ratio: "9:16" },
            editing_notes: ["Place value proposition in first 1-2 seconds."],
            engagement_rationale: ["Early hook improves 3-second hold rate."],
            cover_text: "Tool teardown for AI",
            caption: "AI Tools & Productivity does not need more noise, it needs clearer execution.",
            hashtags: ["aitoolsandproductivity"],
            cta: "save this",
          },
        ],
        posts_per_niche: 2,
      }),
    });
    vi.stubGlobal("fetch", fetchMock);

    const result = await archiveAccountProposal("ws_1", "ap_1");
    expect(result.status).toBe("archived");
    expect(fetchMock).toHaveBeenCalledWith(
      expect.stringContaining("/workspaces/ws_1/agent/account-proposals/ap_1/archive"),
      expect.objectContaining({ method: "POST" }),
    );
  });

  it("approves a proposal", async () => {
    const fetchMock = vi.fn().mockResolvedValue({
      ok: true,
      json: async () => ({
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
        status: "approved",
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
      }),
    });
    vi.stubGlobal("fetch", fetchMock);

    const result = await approveAccountProposal("ws_1", "ap_1");
    expect(result.status).toBe("approved");
    expect(fetchMock).toHaveBeenCalledWith(
      expect.stringContaining("/workspaces/ws_1/agent/account-proposals/ap_1/approve"),
      expect.objectContaining({ method: "POST" }),
    );
  });

  it("lists archived proposals", async () => {
    const fetchMock = vi.fn().mockResolvedValue({
      ok: true,
      json: async () => ({ items: [], total: 0 }),
    });
    vi.stubGlobal("fetch", fetchMock);

    await listAccountProposals("ws_1", "archived");
    expect(fetchMock).toHaveBeenCalledWith(
      expect.stringContaining("/workspaces/ws_1/agent/account-proposals?status=archived"),
      expect.any(Object),
    );
  });

  it("unarchives a proposal", async () => {
    const fetchMock = vi.fn().mockResolvedValue({
      ok: true,
      json: async () => ({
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
        generated_samples: [
          {
            format: "reel",
            asset_type: "video",
            provider: "runway-sim",
            generation_status: "preview_ready",
            asset_url: "https://samplelib.com/lib/preview/mp4/sample-5s.mp4",
            hook: "The AI Tools & Productivity metric high-performing solo founders track before posting",
            angle: "tool teardown for solo founder using a time-saved metric opener",
            visual_prompt: "Create a vertical video for Instagram about AI Tools & Productivity.",
            production_spec: { aspect_ratio: "9:16" },
            editing_notes: ["Place value proposition in first 1-2 seconds."],
            engagement_rationale: ["Early hook improves 3-second hold rate."],
            cover_text: "Tool teardown for AI",
            caption: "AI Tools & Productivity does not need more noise, it needs clearer execution.",
            hashtags: ["aitoolsandproductivity"],
            cta: "save this",
          },
        ],
        posts_per_niche: 2,
      }),
    });
    vi.stubGlobal("fetch", fetchMock);

    const result = await unarchiveAccountProposal("ws_1", "ap_1");
    expect(result.status).toBe("proposed");
    expect(fetchMock).toHaveBeenCalledWith(
      expect.stringContaining("/workspaces/ws_1/agent/account-proposals/ap_1/unarchive"),
      expect.objectContaining({ method: "POST" }),
    );
  });

  it("polls media prediction status", async () => {
    const fetchMock = vi.fn().mockResolvedValue({
      ok: true,
      json: async () => ({
        provider: "replicate",
        generation_status: "succeeded",
        asset_url: "https://replicate.delivery/file.png",
        provider_error: "",
      }),
    });
    vi.stubGlobal("fetch", fetchMock);

    const result = await getMediaPredictionStatus("https://api.replicate.com/v1/predictions/abc123");
    expect(result.generation_status).toBe("succeeded");
    expect(fetchMock).toHaveBeenCalledWith(
      expect.stringContaining(
        "/media/predictions/status?prediction_url=https%3A%2F%2Fapi.replicate.com%2Fv1%2Fpredictions%2Fabc123",
      ),
      expect.any(Object),
    );
  });
});
