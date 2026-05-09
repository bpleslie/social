export type Account = {
  id: string;
  workspace_id?: string;
  platform?: string;
  handle: string;
  status?: string;
  publishing_mode: "manual_approval" | "full_autonomous";
  is_enabled: boolean;
  created_at?: string;
};

export type JobRun = {
  id: string;
  account_id: string;
  job_type: string;
  status: string;
  payload?: Record<string, unknown>;
  result?: Record<string, unknown> | null;
  attempt: number;
  error_message?: string | null;
  created_at?: string;
};

export type ListAccountsResponse = {
  items: Account[];
  total: number;
  page?: number;
  page_size?: number;
};

export type ListJobsResponse = {
  items: JobRun[];
  total: number;
  page?: number;
  page_size?: number;
};

export type ListQueryOptions = {
  page?: number;
  pageSize?: number;
  sort?: string;
  status?: string;
  isEnabled?: boolean;
};

export type CreateJobInput = {
  account_id: string;
  job_type: string;
  payload: Record<string, unknown>;
};

export type CreateAccountInput = {
  workspace_id: string;
  platform: "instagram";
  handle: string;
  publishing_mode: "manual_approval" | "full_autonomous";
};

export type UpdateAccountInput = {
  publishing_mode?: "manual_approval" | "full_autonomous";
  is_enabled?: boolean;
};

export type FailJobInput = {
  error_code: string;
  retryable: boolean;
  attempt: number;
};

export type FailJobResponse = {
  job_id: string;
  job_type: string;
  status: string;
  attempt: number;
  error_code: string;
  retryable: boolean;
  next_retry_at?: string | null;
};

export type NicheRecommendation = {
  name: string;
  score: number;
  reasons: string[];
};

export type NichePlanResponse = {
  plan_id: string;
  status: string;
  recommended_niches: NicheRecommendation[];
};

export type NichePlanApproveResponse = {
  plan_id: string;
  status: string;
  approved_niches: string[];
};

export type GenerateNichePlanInput = {
  planning_date: string;
  max_niches?: number;
};

export type ApproveNichePlanInput = {
  approved_niches: string[];
  notes?: string;
};

export type ValidatePostRunInput = {
  window: "6h" | "24h";
  metrics: Record<string, number>;
};

export type ValidatePostRunResponse = {
  post_run_id: string;
  window: string;
  engagement_score: number;
  label: "winner" | "neutral" | "underperformer";
};

export type InsightsSummaryResponse = {
  period: string;
  engagement_score_trend: number[];
  top_niches: Array<{ name: string; avg_score: number }>;
  top_templates: Array<{ template_id: string; win_rate: number }>;
};

export type ExperimentSummaryItem = {
  experiment_id: string;
  axis: string;
  variant_a: string;
  variant_b: string;
  status: "active" | "completed";
  confidence: number;
  recommendation: string;
};

export type ExperimentsSummaryResponse = {
  items: ExperimentSummaryItem[];
  total_active: number;
  total_completed: number;
};

export type DraftItem = {
  draft_id: string;
  niche: string;
  format: string;
  hook: string;
  status: "pending_review" | "approved" | "rejected";
  compliance_status: "clear" | "needs_review" | "blocked";
  created_at: string;
};

export type DraftQueueResponse = {
  items: DraftItem[];
  total: number;
};

export type ApproveDraftResponse = {
  draft_id: string;
  status: "approved";
};

export type RejectDraftResponse = {
  draft_id: string;
  status: "rejected";
  reason: string;
};

export type ComplianceCheckResponse = {
  draft_id: string;
  compliance_status: "clear" | "needs_review" | "blocked";
  violations: string[];
  reason: string;
};

export type CalendarSlot = {
  slot_id: string;
  draft_id: string;
  scheduled_at: string;
  status: "scheduled" | "published" | "cancelled";
  niche: string;
  format: string;
};

export type CalendarResponse = {
  items: CalendarSlot[];
  total: number;
};

export type SchedulerSlot = {
  format: string;
  scheduled_at: string;
};

export type SchedulerRecommendationsResponse = {
  slots: SchedulerSlot[];
  generated_at: string;
};

export type OptimizerWeightsResponse = {
  niches: Record<string, number>;
  formats: Record<string, number>;
  hook_styles: Record<string, number>;
  updated_at: string;
};

const API_BASE = process.env.NEXT_PUBLIC_API_BASE_URL ?? "http://127.0.0.1:8000/api/v1";

async function requestJson<T>(path: string, init?: RequestInit): Promise<T> {
  const response = await fetch(`${API_BASE}${path}`, {
    headers: {
      "Content-Type": "application/json",
      ...(init?.headers ?? {}),
    },
    ...init,
  });

  if (!response.ok) {
    const text = await response.text();
    throw new Error(`API ${response.status}: ${text}`);
  }

  return (await response.json()) as T;
}

export async function listAccounts(workspaceId: string, options?: ListQueryOptions): Promise<ListAccountsResponse> {
  const query = new URLSearchParams({ workspace_id: workspaceId });
  if (options?.page !== undefined) query.set("page", String(options.page));
  if (options?.pageSize !== undefined) query.set("page_size", String(options.pageSize));
  if (options?.sort) query.set("sort", options.sort);
  if (options?.isEnabled !== undefined) query.set("is_enabled", String(options.isEnabled));

  return requestJson<ListAccountsResponse>(`/accounts?${query.toString()}`);
}

export async function listJobs(accountId: string, options?: ListQueryOptions): Promise<ListJobsResponse> {
  const query = new URLSearchParams({ account_id: accountId });
  if (options?.page !== undefined) query.set("page", String(options.page));
  if (options?.pageSize !== undefined) query.set("page_size", String(options.pageSize));
  if (options?.sort) query.set("sort", options.sort);
  if (options?.status) query.set("status", options.status);

  return requestJson<ListJobsResponse>(`/jobs?${query.toString()}`);
}

export async function createJob(input: CreateJobInput): Promise<JobRun> {
  return requestJson<JobRun>("/jobs", {
    method: "POST",
    body: JSON.stringify(input),
  });
}

export async function createAccount(input: CreateAccountInput): Promise<Account> {
  return requestJson<Account>("/accounts", {
    method: "POST",
    body: JSON.stringify(input),
  });
}

export async function updateAccount(accountId: string, input: UpdateAccountInput): Promise<Account> {
  return requestJson<Account>(`/accounts/${encodeURIComponent(accountId)}`, {
    method: "PATCH",
    body: JSON.stringify(input),
  });
}

export async function failJob(jobId: string, input: FailJobInput): Promise<FailJobResponse> {
  return requestJson<FailJobResponse>(`/jobs/${encodeURIComponent(jobId)}/fail`, {
    method: "POST",
    body: JSON.stringify(input),
  });
}

export async function generateNichePlan(
  accountId: string,
  input: GenerateNichePlanInput,
): Promise<NichePlanResponse> {
  return requestJson<NichePlanResponse>(`/accounts/${encodeURIComponent(accountId)}/niche-plan:generate`, {
    method: "POST",
    body: JSON.stringify(input),
  });
}

export async function approveNichePlan(
  planId: string,
  input: ApproveNichePlanInput,
): Promise<NichePlanApproveResponse> {
  return requestJson<NichePlanApproveResponse>(`/niche-plans/${encodeURIComponent(planId)}/approve`, {
    method: "POST",
    body: JSON.stringify(input),
  });
}

export async function validatePostRun(
  postRunId: string,
  input: ValidatePostRunInput,
): Promise<ValidatePostRunResponse> {
  return requestJson<ValidatePostRunResponse>(`/post-runs/${encodeURIComponent(postRunId)}/validate`, {
    method: "POST",
    body: JSON.stringify(input),
  });
}

export async function getInsightsSummary(accountId: string): Promise<InsightsSummaryResponse> {
  return requestJson<InsightsSummaryResponse>(`/accounts/${encodeURIComponent(accountId)}/insights/summary`);
}

export async function getExperimentsSummary(accountId: string): Promise<ExperimentsSummaryResponse> {
  return requestJson<ExperimentsSummaryResponse>(`/accounts/${encodeURIComponent(accountId)}/experiments`);
}

export async function getDraftQueue(accountId: string): Promise<DraftQueueResponse> {
  return requestJson<DraftQueueResponse>(`/accounts/${encodeURIComponent(accountId)}/drafts`);
}

export async function approveDraft(draftId: string): Promise<ApproveDraftResponse> {
  return requestJson<ApproveDraftResponse>(`/drafts/${encodeURIComponent(draftId)}/approve`, {
    method: "POST",
  });
}

export async function rejectDraft(draftId: string, reason: string): Promise<RejectDraftResponse> {
  return requestJson<RejectDraftResponse>(`/drafts/${encodeURIComponent(draftId)}/reject`, {
    method: "POST",
    body: JSON.stringify({ reason }),
  });
}

export async function checkDraftCompliance(draftId: string): Promise<ComplianceCheckResponse> {
  return requestJson<ComplianceCheckResponse>(`/drafts/${encodeURIComponent(draftId)}/compliance-check`, {
    method: "POST",
  });
}

export async function getCalendar(accountId: string): Promise<CalendarResponse> {
  return requestJson<CalendarResponse>(`/accounts/${encodeURIComponent(accountId)}/calendar`);
}

export async function getSchedulerRecommendations(accountId: string): Promise<SchedulerRecommendationsResponse> {
  return requestJson<SchedulerRecommendationsResponse>(`/accounts/${encodeURIComponent(accountId)}/scheduler/recommendations`);
}

export async function getOptimizerWeights(accountId: string): Promise<OptimizerWeightsResponse> {
  return requestJson<OptimizerWeightsResponse>(`/accounts/${encodeURIComponent(accountId)}/optimizer/weights`);
}

// ── Workspace / RBAC ──────────────────────────────────────────────────────────

export type WorkspaceResponse = {
  id: string;
  name: string;
  created_at: string;
};

export type WorkspaceMember = {
  id: number;
  workspace_id: string;
  user_id: string;
  role: "owner" | "editor" | "approver" | "analyst";
  added_at: string;
};

export type ListMembersResponse = {
  items: WorkspaceMember[];
  total: number;
};

export type AccountProposal = {
  proposal_id: string;
  created_at: string;
  archived_at?: string | null;
  suggested_handle: string;
  primary_niche: string;
  content_style: string;
  voice: string;
  publishing_mode: "manual_approval" | "full_autonomous";
  confidence: number;
  risk_level: "low" | "medium" | "high";
  status: "proposed" | "approved" | "archived";
  reasons: string[];
  cta_preferences: string[];
  banned_terms: string[];
  banned_topics: string[];
  preferred_formats: Array<"reel" | "carousel">;
  content_types: string[];
  hook_styles: string[];
  audience_personas: string[];
  example_posts: string[];
  example_captions: string[];
  generated_samples: Array<{
    asset_type: "image" | "video";
    provider: string;
    generation_status: string;
    asset_url: string;
    provider_error: string;
    rate_limited?: boolean;
    retry_count?: number;
    continuity_key: string;
    recurring_characters: string[];
    theme_message: string;
    visual_motif: string;
    voice_guardrail: string;
    format: string;
    hook: string;
    angle: string;
    visual_prompt: string;
    production_spec: Record<string, unknown>;
    editing_notes: string[];
    engagement_rationale: string[];
    cover_text: string;
    caption: string;
    hashtags: string[];
    cta: string;
  }>;
  posts_per_niche: number;
};

export type GenerateAccountProposalsResponse = {
  items: AccountProposal[];
  total: number;
};

export type MaterializeAccountConfigResponse = {
  account: {
    id: string;
    workspace_id: string;
    platform: string;
    handle: string;
    publishing_mode: "manual_approval" | "full_autonomous";
  } | null;
  materialized_config: Record<string, unknown>;
  daily_planning_job: Record<string, unknown>;
  generation_job: Record<string, unknown>;
  nightly_optimizer_job: Record<string, unknown>;
  agent_inputs: Record<string, unknown>;
};

export type MediaPredictionStatusResponse = {
  provider: string;
  generation_status: string;
  asset_url: string;
  provider_error: string;
};

export async function createWorkspace(name: string): Promise<WorkspaceResponse> {
  return requestJson<WorkspaceResponse>("/workspaces", {
    method: "POST",
    body: JSON.stringify({ name }),
  });
}

export async function getWorkspace(workspaceId: string): Promise<WorkspaceResponse> {
  return requestJson<WorkspaceResponse>(`/workspaces/${encodeURIComponent(workspaceId)}`);
}

export async function addWorkspaceMember(
  workspaceId: string,
  userId: string,
  role: WorkspaceMember["role"],
): Promise<WorkspaceMember> {
  return requestJson<WorkspaceMember>(`/workspaces/${encodeURIComponent(workspaceId)}/members`, {
    method: "POST",
    body: JSON.stringify({ user_id: userId, role }),
  });
}

export async function listWorkspaceMembers(workspaceId: string): Promise<ListMembersResponse> {
  return requestJson<ListMembersResponse>(`/workspaces/${encodeURIComponent(workspaceId)}/members`);
}

export async function generateAccountProposals(
  workspaceId: string,
  count: number,
): Promise<GenerateAccountProposalsResponse> {
  return requestJson<GenerateAccountProposalsResponse>(
    `/workspaces/${encodeURIComponent(workspaceId)}/agent/account-proposals:generate?count=${count}`,
    { method: "POST" },
  );
}

export async function archiveAccountProposal(
  workspaceId: string,
  proposalId: string,
): Promise<AccountProposal> {
  return requestJson<AccountProposal>(
    `/workspaces/${encodeURIComponent(workspaceId)}/agent/account-proposals/${encodeURIComponent(proposalId)}/archive`,
    { method: "POST" },
  );
}

export async function approveAccountProposal(
  workspaceId: string,
  proposalId: string,
): Promise<AccountProposal> {
  return requestJson<AccountProposal>(
    `/workspaces/${encodeURIComponent(workspaceId)}/agent/account-proposals/${encodeURIComponent(proposalId)}/approve`,
    { method: "POST" },
  );
}

export async function listAccountProposals(
  workspaceId: string,
  status?: "proposed" | "approved" | "archived",
): Promise<GenerateAccountProposalsResponse> {
  const suffix = status ? `?status=${encodeURIComponent(status)}` : "";
  return requestJson<GenerateAccountProposalsResponse>(
    `/workspaces/${encodeURIComponent(workspaceId)}/agent/account-proposals${suffix}`,
  );
}

export async function getAccountProposal(
  workspaceId: string,
  proposalId: string,
): Promise<AccountProposal> {
  return requestJson<AccountProposal>(
    `/workspaces/${encodeURIComponent(workspaceId)}/agent/account-proposals/${encodeURIComponent(proposalId)}`,
  );
}

export async function unarchiveAccountProposal(
  workspaceId: string,
  proposalId: string,
): Promise<AccountProposal> {
  return requestJson<AccountProposal>(
    `/workspaces/${encodeURIComponent(workspaceId)}/agent/account-proposals/${encodeURIComponent(proposalId)}/unarchive`,
    { method: "POST" },
  );
}

export async function getMediaPredictionStatus(
  predictionUrl: string,
): Promise<MediaPredictionStatusResponse> {
  return requestJson<MediaPredictionStatusResponse>(
    `/media/predictions/status?prediction_url=${encodeURIComponent(predictionUrl)}`,
  );
}

export async function materializeAccountConfigFromProposal(
  workspaceId: string,
  proposal: AccountProposal,
  createAccount: boolean,
): Promise<MaterializeAccountConfigResponse> {
  return requestJson<MaterializeAccountConfigResponse>(
    `/workspaces/${encodeURIComponent(workspaceId)}/agent/account-config:materialize`,
    {
      method: "POST",
      body: JSON.stringify({
        proposal: {
          suggested_handle: proposal.suggested_handle,
          primary_niche: proposal.primary_niche,
          content_style: proposal.content_style,
          voice: proposal.voice,
          publishing_mode: proposal.publishing_mode,
          confidence: proposal.confidence,
          risk_level: proposal.risk_level,
          cta_preferences: proposal.cta_preferences,
          banned_terms: proposal.banned_terms,
          banned_topics: proposal.banned_topics,
          preferred_formats: proposal.preferred_formats,
          posts_per_niche: proposal.posts_per_niche,
        },
        create_account: createAccount,
      }),
    },
  );
}
