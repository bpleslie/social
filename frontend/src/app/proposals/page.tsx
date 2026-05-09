"use client";

import React, { useEffect, useMemo, useState } from "react";

import { AccountProposalsPanel } from "../../components/account-proposals-panel";
import { AppShell } from "../../components/app-shell";
import {
  approveAccountProposal,
  archiveAccountProposal,
  generateAccountProposals,
  listAccountProposals,
  materializeAccountConfigFromProposal,
  type AccountProposal,
  unarchiveAccountProposal,
} from "../../lib/api-client";

const workspaceId = "ws_1";

export default function ProposalsPage() {
  const [accountProposalCount, setAccountProposalCount] = useState<number>(10);
  const [allAccountProposals, setAllAccountProposals] = useState<AccountProposal[]>([]);
  const [isGeneratingProposals, setIsGeneratingProposals] = useState<boolean>(false);
  const [proposalGenerationStartedAtMs, setProposalGenerationStartedAtMs] = useState<number | null>(null);
  const [proposalGenerationNowMs, setProposalGenerationNowMs] = useState<number>(Date.now());
  const [error, setError] = useState<string | null>(null);

  function mergeProposalLists(
    nextItems: AccountProposal[],
    preservedItems: AccountProposal[] = allAccountProposals,
  ): AccountProposal[] {
    const preservedById = new Map(
      preservedItems
        .filter((proposal) => proposal.generated_samples.length > 0)
        .map((proposal) => [proposal.proposal_id, proposal]),
    );

    return nextItems.map((proposal) => preservedById.get(proposal.proposal_id) ?? proposal);
  }

  const proposalGenerationStatus = useMemo(() => {
    const startedAt = proposalGenerationStartedAtMs ?? proposalGenerationNowMs;
    const elapsedSeconds = Math.max(0, Math.floor((proposalGenerationNowMs - startedAt) / 1000));

    if (isGeneratingProposals && allAccountProposals.length === 0) {
      const estimatedSeconds = Math.max(30, accountProposalCount * 6);
      const etaSeconds = Math.max(0, estimatedSeconds - elapsedSeconds);
      return {
        isActive: true,
        label: "Generating proposal set...",
        completed: 0,
        total: 1,
        failed: 0,
        etaSeconds,
        elapsedSeconds,
      };
    }

    const activeProposals = allAccountProposals.filter((proposal) => proposal.status !== "archived");

    if (!activeProposals.length) {
      return null;
    }

    const samples = activeProposals.flatMap((proposal) => proposal.generated_samples);
    const total = samples.length;
    const completed = samples.filter((sample) =>
      ["succeeded", "preview_ready", "failed", "canceled"].includes(sample.generation_status),
    ).length;
    const failed = samples.filter((sample) => ["failed", "canceled"].includes(sample.generation_status)).length;
    const pending = Math.max(0, total - completed);
    const defaultSecondsPerSample = 20;
    const estimatedTotalSeconds =
      completed > 0
        ? Math.ceil((elapsedSeconds / Math.max(completed, 1)) * total)
        : total * defaultSecondsPerSample;
    const etaSeconds = pending > 0 ? Math.max(0, estimatedTotalSeconds - elapsedSeconds) : 0;

    return {
      isActive: pending > 0 || isGeneratingProposals,
      label: pending > 0 ? "Generating proposal media..." : "Proposal media generation complete",
      completed,
      total,
      failed,
      etaSeconds,
      elapsedSeconds,
    };
  }, [
    allAccountProposals,
    accountProposalCount,
    isGeneratingProposals,
    proposalGenerationNowMs,
    proposalGenerationStartedAtMs,
  ]);

  useEffect(() => {
    if (!proposalGenerationStatus?.isActive) {
      return;
    }

    const timerId = window.setInterval(() => {
      setProposalGenerationNowMs(Date.now());
    }, 1000);

    return () => {
      window.clearInterval(timerId);
    };
  }, [proposalGenerationStatus?.isActive]);

  async function refreshLists(seedItems?: AccountProposal[]): Promise<void> {
    try {
      setError(null);
      const result = await listAccountProposals(workspaceId);
      setAllAccountProposals(mergeProposalLists(result.items, seedItems ? [...seedItems, ...allAccountProposals] : allAccountProposals));
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed loading proposals");
    }
  }

  useEffect(() => {
    void refreshLists();
  }, []);

  async function handleGenerateAccountProposals(): Promise<void> {
    setError(null);
    setIsGeneratingProposals(true);
    setProposalGenerationStartedAtMs(Date.now());
    setProposalGenerationNowMs(Date.now());
    try {
      const generated = await generateAccountProposals(workspaceId, accountProposalCount);
      await refreshLists(generated.items);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed generating proposals");
    } finally {
      setIsGeneratingProposals(false);
    }
  }

  async function handleApproveAccountProposal(proposalId: string): Promise<void> {
    const proposal = allAccountProposals.find((item) => item.proposal_id === proposalId);
    if (!proposal) return;

    try {
      setError(null);
      await materializeAccountConfigFromProposal(workspaceId, proposal, true);
      const approved = await approveAccountProposal(workspaceId, proposalId);
      setAllAccountProposals((current) =>
        current.map((item) => (item.proposal_id === proposalId ? approved : item)),
      );
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed approving proposal");
    }
  }

  async function handleRejectAccountProposal(proposalId: string): Promise<void> {
    try {
      setError(null);
      const archived = await archiveAccountProposal(workspaceId, proposalId);
      setAllAccountProposals((current) =>
        current.map((item) => (item.proposal_id === proposalId ? archived : item)),
      );
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed archiving proposal");
    }
  }

  async function handleUnarchiveAccountProposal(proposalId: string): Promise<void> {
    try {
      setError(null);
      const proposal = await unarchiveAccountProposal(workspaceId, proposalId);
      setAllAccountProposals((current) =>
        current.map((item) => (item.proposal_id === proposalId ? proposal : item)),
      );
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed restoring proposal");
    }
  }

  return (
    <AppShell
      title="Proposal Studio"
      subtitle="Generate, review, approve, and archive account proposals with live media progress"
      focus="Generate quality proposals, review media output, and move winners into production accounts."
      actions={<button onClick={() => void refreshLists()}>Refresh proposals</button>}
    >
      {error ? <p style={{ color: "#b91c1c" }}>Error: {error}</p> : null}
      <AccountProposalsPanel
        proposals={allAccountProposals}
        count={accountProposalCount}
        loading={isGeneratingProposals}
        generationStatus={proposalGenerationStatus ?? undefined}
        onCountChange={(count: number) => setAccountProposalCount(count)}
        onGenerate={() => void handleGenerateAccountProposals()}
        onApprove={(proposalId: string) => void handleApproveAccountProposal(proposalId)}
        onReject={(proposalId: string) => void handleRejectAccountProposal(proposalId)}
        onUnarchive={(proposalId: string) => void handleUnarchiveAccountProposal(proposalId)}
      />
    </AppShell>
  );
}
