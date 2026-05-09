"use client";

import Link from "next/link";
import React from "react";
import type { AccountProposal } from "../lib/api-client";

type ProposalFilter = "all" | "proposed" | "approved" | "archived";

type Props = {
  proposals: AccountProposal[];
  count: number;
  loading?: boolean;
  onCountChange: (count: number) => void;
  onGenerate: () => void;
  onApprove: (proposalId: string) => void;
  onReject: (proposalId: string) => void;
  onUnarchive: (proposalId: string) => void;
  generationStatus?: {
    isActive: boolean;
    label: string;
    completed: number;
    total: number;
    failed: number;
    etaSeconds: number;
    elapsedSeconds: number;
  };
};

function formatClock(totalSeconds: number): string {
  const safe = Math.max(0, Math.floor(totalSeconds));
  const mins = Math.floor(safe / 60);
  const secs = safe % 60;
  return `${String(mins).padStart(2, "0")}:${String(secs).padStart(2, "0")}`;
}

function formatDate(value?: string | null): string {
  if (!value) return "Not available";
  const parsed = new Date(value);
  if (Number.isNaN(parsed.getTime())) return value;
  return parsed.toLocaleString();
}

function getProposalStats(proposals: AccountProposal[]) {
  return {
    all: proposals.length,
    proposed: proposals.filter((proposal) => proposal.status === "proposed").length,
    approved: proposals.filter((proposal) => proposal.status === "approved").length,
    archived: proposals.filter((proposal) => proposal.status === "archived").length,
  };
}

function ProposalStatusBadge({ status }: { status: AccountProposal["status"] }) {
  const className =
    status === "approved"
      ? "proposal-badge proposal-badge-approved"
      : status === "archived"
        ? "proposal-badge proposal-badge-archived"
        : "proposal-badge proposal-badge-proposed";

  return <span className={className}>{status}</span>;
}

function ProposalActionButtons({
  proposal,
  onApprove,
  onReject,
  onUnarchive,
}: {
  proposal: AccountProposal;
  onApprove: (proposalId: string) => void;
  onReject: (proposalId: string) => void;
  onUnarchive: (proposalId: string) => void;
}) {
  if (proposal.status === "archived") {
    return (
      <button
        aria-label={`Restore proposal ${proposal.proposal_id}`}
        onClick={() => onUnarchive(proposal.proposal_id)}
      >
        Restore
      </button>
    );
  }

  if (proposal.status === "approved") {
    return (
      <div className="proposal-actions-row">
        <button disabled>Approved</button>
        <button
          aria-label={`Archive proposal ${proposal.proposal_id}`}
          onClick={() => onReject(proposal.proposal_id)}
        >
          Archive
        </button>
      </div>
    );
  }

  return (
    <div className="proposal-actions-row">
      <button
        aria-label={`Approve proposal ${proposal.proposal_id}`}
        onClick={() => onApprove(proposal.proposal_id)}
      >
        Approve
      </button>
      <button
        aria-label={`Reject proposal ${proposal.proposal_id}`}
        onClick={() => onReject(proposal.proposal_id)}
      >
        Reject
      </button>
    </div>
  );
}

export function AccountProposalsPanel({
  proposals,
  count,
  loading = false,
  onCountChange,
  onGenerate,
  onApprove,
  onReject,
  onUnarchive,
  generationStatus,
}: Props) {
  const PAGE_SIZE = 12;
  const [filter, setFilter] = React.useState<ProposalFilter>("all");
  const [currentPage, setCurrentPage] = React.useState<number>(1);

  const billingErrorCount = proposals
    .flatMap((proposal) => proposal.generated_samples)
    .filter((sample) => sample.provider_error.includes("Replicate HTTP 402")).length;

  const timerTone = generationStatus
    ? generationStatus.failed > 0
      ? "#991b1b"
      : generationStatus.isActive
        ? "#1e3a8a"
        : "#166534"
    : "inherit";

  const stats = React.useMemo(() => getProposalStats(proposals), [proposals]);

  const filteredProposals = React.useMemo(() => {
    if (filter === "all") {
      return proposals;
    }
    return proposals.filter((proposal) => proposal.status === filter);
  }, [filter, proposals]);

  const totalPages = Math.max(1, Math.ceil(filteredProposals.length / PAGE_SIZE));

  const paginatedProposals = React.useMemo(() => {
    const start = (currentPage - 1) * PAGE_SIZE;
    return filteredProposals.slice(start, start + PAGE_SIZE);
  }, [currentPage, filteredProposals]);

  React.useEffect(() => {
    setCurrentPage(1);
  }, [filter]);

  React.useEffect(() => {
    if (currentPage > totalPages) {
      setCurrentPage(totalPages);
    }
  }, [currentPage, totalPages]);

  return (
    <section aria-label="Account proposals panel">
      <div className="proposal-toolbar">
        <div>
          <h2>Account Proposals</h2>
          <p>Browse all generated proposals, review essentials, and open detail pages for full inspection.</p>
        </div>
        <div className="proposal-generate-controls">
          <label htmlFor="proposal-count">Generate batch</label>
          <select
            id="proposal-count"
            aria-label="Number of accounts"
            value={count}
            onChange={(event) => onCountChange(Number(event.target.value))}
          >
            {Array.from({ length: 20 }, (_, index) => index + 1).map((value) => (
              <option key={value} value={value}>
                {value}
              </option>
            ))}
          </select>
          <button aria-label="Generate account proposals" onClick={onGenerate} disabled={loading}>
            {loading ? "Generating..." : `Generate ${count}`}
          </button>
        </div>
      </div>

      {billingErrorCount > 0 ? (
        <div className="proposal-alert" role="alert">
          <strong>Billing issue detected:</strong> Replicate returned insufficient credit on {billingErrorCount} sample
          {billingErrorCount === 1 ? "" : "s"}. Add billing credit to enable live media generation.
        </div>
      ) : null}

      {generationStatus ? (
        <div className="proposal-status-banner" aria-label="proposal generation status">
          <div className="proposal-status-header">
            <strong>{generationStatus.label}</strong>
            <span>
              {generationStatus.completed}/{generationStatus.total}
              {generationStatus.failed > 0 ? ` (${generationStatus.failed} failed)` : ""}
            </span>
          </div>
          <div style={{ marginTop: "6px", fontSize: "0.9em", color: timerTone }}>
            Time remaining: {formatClock(generationStatus.etaSeconds)} | Elapsed: {formatClock(generationStatus.elapsedSeconds)}
          </div>
          <progress
            aria-label="Proposal generation progress"
            value={generationStatus.completed}
            max={Math.max(generationStatus.total, 1)}
            style={{ width: "100%", marginTop: "8px", height: "10px" }}
          />
        </div>
      ) : null}

      <div className="proposal-summary-grid" aria-label="proposal summary grid">
        <div className="card">
          <strong>All Proposals</strong>
          <div>{stats.all}</div>
        </div>
        <div className="card">
          <strong>Ready For Review</strong>
          <div>{stats.proposed}</div>
        </div>
        <div className="card">
          <strong>Approved</strong>
          <div>{stats.approved}</div>
        </div>
        <div className="card">
          <strong>Archived</strong>
          <div>{stats.archived}</div>
        </div>
      </div>

      <div className="proposal-filter-row" role="tablist" aria-label="Proposal status filters">
        {([
          ["all", `All (${stats.all})`],
          ["proposed", `Proposed (${stats.proposed})`],
          ["approved", `Approved (${stats.approved})`],
          ["archived", `Archived (${stats.archived})`],
        ] as Array<[ProposalFilter, string]>).map(([value, label]) => (
          <button
            key={value}
            type="button"
            className={filter === value ? "proposal-filter active" : "proposal-filter"}
            aria-pressed={filter === value}
            onClick={() => setFilter(value)}
          >
            {label}
          </button>
        ))}
      </div>

      <div className="proposal-list card">
        <div className="proposal-list-header">
          <h3>List View</h3>
          <span>{paginatedProposals.length} visible ({filteredProposals.length} total)</span>
        </div>
        <p className="proposal-meta-line">Open a proposal to view full details on its own page.</p>

        {!filteredProposals.length ? (
          <p>No proposals match this filter yet.</p>
        ) : (
          <ul className="proposal-list-items" aria-label="account proposal list">
            {paginatedProposals.map((proposal) => {
              const pendingSamples = proposal.generated_samples.filter((sample) =>
                ["starting", "processing"].includes(sample.generation_status),
              ).length;

              return (
                <li key={proposal.proposal_id}>
                  <div className="proposal-list-item">
                    <div className="proposal-list-item-header">
                      <div>
                        <strong>{proposal.suggested_handle}</strong>
                        <div className="proposal-meta-line">{proposal.primary_niche}</div>
                      </div>
                      <ProposalStatusBadge status={proposal.status} />
                    </div>
                    <div className="proposal-index-grid">
                      <span>Confidence {Math.round(proposal.confidence * 100)}%</span>
                      <span>Risk {proposal.risk_level}</span>
                      <span>Voice {proposal.voice}</span>
                      <span>{proposal.preferred_formats.join(" / ")}</span>
                    </div>
                    <div className="proposal-meta-line">
                      Created {formatDate(proposal.created_at)}
                      {pendingSamples > 0 ? ` | ${pendingSamples} media pending` : ""}
                    </div>
                    <div className="proposal-inline-actions">
                      <Link
                        href={`/proposals/${proposal.proposal_id}`}
                        aria-label={`View proposal details ${proposal.proposal_id}`}
                      >
                        View details
                      </Link>
                      <ProposalActionButtons
                        proposal={proposal}
                        onApprove={onApprove}
                        onReject={onReject}
                        onUnarchive={onUnarchive}
                      />
                    </div>
                  </div>
                </li>
              );
            })}
          </ul>
        )}

        {filteredProposals.length > PAGE_SIZE ? (
          <div className="proposal-pagination" aria-label="proposal list pagination">
            <button
              type="button"
              onClick={() => setCurrentPage((page) => Math.max(1, page - 1))}
              disabled={currentPage === 1}
              aria-label="Previous proposals page"
            >
              Previous
            </button>
            <span>Page {currentPage} of {totalPages}</span>
            <button
              type="button"
              onClick={() => setCurrentPage((page) => Math.min(totalPages, page + 1))}
              disabled={currentPage === totalPages}
              aria-label="Next proposals page"
            >
              Next
            </button>
          </div>
        ) : null}
      </div>
    </section>
  );
}
