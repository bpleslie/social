"use client";

import React, { useEffect, useState } from "react";

import { AppShell } from "../../components/app-shell";
import { DraftQueuePanel } from "../../components/draft-queue-panel";
import { NichePlannerPanel } from "../../components/niche-planner-panel";
import { ValidationPanel } from "../../components/validation-panel";
import {
  approveDraft,
  approveNichePlan,
  checkDraftCompliance,
  generateNichePlan,
  getDraftQueue,
  listAccounts,
  rejectDraft,
  type Account,
  type DraftQueueResponse,
  type NichePlanResponse,
  type ValidatePostRunResponse,
  validatePostRun,
} from "../../lib/api-client";

const workspaceId = "ws_1";

export default function PlanningPage() {
  const [accounts, setAccounts] = useState<Account[]>([]);
  const [selectedNicheAccountId, setSelectedNicheAccountId] = useState<string>("");
  const [nichePlan, setNichePlan] = useState<NichePlanResponse | null>(null);
  const [validationResults, setValidationResults] = useState<ValidatePostRunResponse[]>([]);
  const [draftQueue, setDraftQueue] = useState<DraftQueueResponse | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  async function refreshData(): Promise<void> {
    setLoading(true);
    setError(null);
    try {
      const accountsRes = await listAccounts(workspaceId, { page: 1, pageSize: 50 });
      setAccounts(accountsRes.items);
      const chosen = selectedNicheAccountId || accountsRes.items[0]?.id || "";
      if (!selectedNicheAccountId && chosen) {
        setSelectedNicheAccountId(chosen);
      }
      if (chosen) {
        setDraftQueue(await getDraftQueue(chosen));
      } else {
        setDraftQueue(null);
      }
    } catch (err) {
      setError(err instanceof Error ? err.message : "Unknown error");
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => {
    void refreshData();
  }, []);

  async function handleGenerateNichePlan(): Promise<void> {
    if (!selectedNicheAccountId) return;
    const generated = await generateNichePlan(selectedNicheAccountId, {
      planning_date: new Date().toISOString().slice(0, 10),
      max_niches: 10,
    });
    setNichePlan(generated);
  }

  async function handleApproveNichePlan(approvedNiches: string[]): Promise<void> {
    if (!nichePlan) return;
    const approved = await approveNichePlan(nichePlan.plan_id, {
      approved_niches: approvedNiches,
    });
    setNichePlan({
      ...nichePlan,
      status: approved.status,
      recommended_niches: nichePlan.recommended_niches,
    });
  }

  async function handleValidatePostRun(postRunId: string, window: "6h" | "24h"): Promise<void> {
    const result = await validatePostRun(postRunId, {
      window,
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

    setValidationResults((current) => {
      const next = current.filter(
        (item) => !(item.post_run_id === result.post_run_id && item.window === result.window),
      );
      return [result, ...next];
    });
  }

  async function handleApproveDraft(draftId: string): Promise<void> {
    await approveDraft(draftId);
    await refreshData();
  }

  async function handleRejectDraft(draftId: string): Promise<void> {
    await rejectDraft(draftId, "Rejected from planning page");
    await refreshData();
  }

  async function handleComplianceCheck(draftId: string): Promise<void> {
    await checkDraftCompliance(draftId);
    await refreshData();
  }

  return (
    <AppShell
      title="Planning"
      subtitle="Generate niches, review drafts, and validate performance checkpoints"
      focus="Shape niche strategy, clear draft queue blockers, and validate performance assumptions early."
      actions={<button onClick={() => void refreshData()}>Refresh</button>}
    >
      {error ? <p style={{ color: "#b91c1c" }}>Error: {error}</p> : null}
      {loading ? <p>Loading...</p> : null}

      <NichePlannerPanel
        accounts={accounts.map((account) => ({ id: account.id, handle: account.handle }))}
        selectedAccountId={selectedNicheAccountId}
        onAccountChange={(accountId) => setSelectedNicheAccountId(accountId)}
        plan={nichePlan}
        onGenerate={() => void handleGenerateNichePlan()}
        onApprove={(approvedNiches) => void handleApproveNichePlan(approvedNiches)}
      />

      <DraftQueuePanel
        queue={draftQueue}
        onApprove={(draftId) => void handleApproveDraft(draftId)}
        onReject={(draftId) => void handleRejectDraft(draftId)}
        onComplianceCheck={(draftId) => void handleComplianceCheck(draftId)}
      />

      <ValidationPanel
        onValidate={(postRunId, window) => void handleValidatePostRun(postRunId, window)}
        results={validationResults}
      />
    </AppShell>
  );
}
