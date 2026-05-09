"use client";

import Link from "next/link";
import { useParams } from "next/navigation";
import React, { useEffect, useState } from "react";

import { AppShell } from "../../../components/app-shell";
import {
  approveAccountProposal,
  archiveAccountProposal,
  getAccountProposal,
  materializeAccountConfigFromProposal,
  unarchiveAccountProposal,
  type AccountProposal,
} from "../../../lib/api-client";

const workspaceId = "ws_1";

function formatDate(value?: string | null): string {
  if (!value) return "Not available";
  const parsed = new Date(value);
  if (Number.isNaN(parsed.getTime())) return value;
  return parsed.toLocaleString();
}

export default function ProposalDetailPage() {
  const params = useParams<{ proposalId: string }>();
  const proposalId = params?.proposalId ?? "";

  const [proposal, setProposal] = useState<AccountProposal | null>(null);
  const [loading, setLoading] = useState<boolean>(true);
  const [error, setError] = useState<string | null>(null);

  async function refreshProposal(): Promise<void> {
    if (!proposalId) return;
    try {
      setError(null);
      setLoading(true);
      const detail = await getAccountProposal(workspaceId, proposalId);
      setProposal(detail);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed loading proposal details");
      setProposal(null);
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => {
    void refreshProposal();
  }, [proposalId]);

  async function handleApprove(): Promise<void> {
    if (!proposal) return;
    try {
      setError(null);
      await materializeAccountConfigFromProposal(workspaceId, proposal, true);
      const approved = await approveAccountProposal(workspaceId, proposal.proposal_id);
      setProposal(approved);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed approving proposal");
    }
  }

  async function handleArchive(): Promise<void> {
    if (!proposal) return;
    try {
      setError(null);
      const archived = await archiveAccountProposal(workspaceId, proposal.proposal_id);
      setProposal(archived);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed archiving proposal");
    }
  }

  async function handleRestore(): Promise<void> {
    if (!proposal) return;
    try {
      setError(null);
      const restored = await unarchiveAccountProposal(workspaceId, proposal.proposal_id);
      setProposal(restored);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed restoring proposal");
    }
  }

  return (
    <AppShell
      title="Proposal Detail"
      subtitle="Review and manage one proposal at a unique URL"
      focus="Inspect full proposal details, media output, and take approval actions."
      actions={
        <Link href="/proposals">
          <button type="button">Back to list</button>
        </Link>
      }
    >
      {error ? <p style={{ color: "#b91c1c" }}>Error: {error}</p> : null}
      {loading ? <p>Loading proposal details...</p> : null}

      {!loading && !proposal ? <p>Proposal not found.</p> : null}

      {proposal ? (
        <section className="proposal-detail card" aria-label="proposal detail view">
          <div className="proposal-detail-header">
            <div>
              <h3>{proposal.suggested_handle}</h3>
              <p>
                {proposal.primary_niche} | {proposal.content_style} | {proposal.voice}
              </p>
              <p className="proposal-meta-line">Proposal ID: {proposal.proposal_id}</p>
            </div>
            <div className="proposal-actions-row">
              {proposal.status === "archived" ? (
                <button type="button" onClick={() => void handleRestore()}>
                  Restore
                </button>
              ) : (
                <>
                  <button type="button" onClick={() => void handleApprove()} disabled={proposal.status === "approved"}>
                    {proposal.status === "approved" ? "Approved" : "Approve"}
                  </button>
                  <button type="button" onClick={() => void handleArchive()}>
                    Archive
                  </button>
                </>
              )}
            </div>
          </div>

          <div className="proposal-detail-grid">
            <div className="card">
              <strong>Overview</strong>
              <p>Confidence: {Math.round(proposal.confidence * 100)}%</p>
              <p>Risk: {proposal.risk_level}</p>
              <p>Status: {proposal.status}</p>
              <p>Publishing mode: {proposal.publishing_mode}</p>
              <p>Preferred formats: {proposal.preferred_formats.join(", ")}</p>
              <p>Posts per niche: {proposal.posts_per_niche}</p>
              <p>Created: {formatDate(proposal.created_at)}</p>
              {proposal.archived_at ? <p>Archived: {formatDate(proposal.archived_at)}</p> : null}
            </div>
            <div className="card">
              <strong>Reasons</strong>
              <ul>
                {proposal.reasons.map((reason) => (
                  <li key={reason}>{reason}</li>
                ))}
              </ul>
            </div>
          </div>

          <div className="proposal-detail-grid">
            <div className="card">
              <strong>Audience And Hooks</strong>
              <p>Content types: {proposal.content_types.join(", ")}</p>
              <p>Hook styles: {proposal.hook_styles.join(", ")}</p>
              <p>Audience personas: {proposal.audience_personas.join(", ")}</p>
            </div>
            <div className="card">
              <strong>Compliance And CTA</strong>
              <p>CTA preferences: {proposal.cta_preferences.join(", ")}</p>
              <p>Banned terms: {proposal.banned_terms.join(", ")}</p>
              <p>Banned topics: {proposal.banned_topics.join(", ")}</p>
            </div>
          </div>

          <div className="proposal-detail-grid">
            <div className="card">
              <strong>Example Posts</strong>
              <ul>
                {proposal.example_posts.map((post) => (
                  <li key={post}>{post}</li>
                ))}
              </ul>
            </div>
            <div className="card">
              <strong>Example Captions</strong>
              <ul>
                {proposal.example_captions.map((caption) => (
                  <li key={caption}>{caption}</li>
                ))}
              </ul>
            </div>
          </div>

          <div className="card" style={{ marginTop: "12px" }}>
            <strong>Generated Samples</strong>
            <div className="proposal-sample-grid" aria-label={`generated samples ${proposal.proposal_id}`}>
              {proposal.generated_samples.map((sample, index) => {
                const isReplicatePending =
                  sample.provider === "replicate" &&
                  (sample.generation_status === "starting" || sample.generation_status === "processing");
                const canRenderMedia = !isReplicatePending && Boolean(sample.asset_url);

                return (
                  <article key={`${proposal.proposal_id}-sample-${index}`} className="proposal-sample-card">
                    <div className="proposal-list-item-header">
                      <strong>{sample.asset_type.toUpperCase()} / {sample.format}</strong>
                      <span>{sample.provider} ({sample.generation_status})</span>
                    </div>
                    <p><strong>Hook:</strong> {sample.hook}</p>
                    <p><strong>Angle:</strong> {sample.angle}</p>
                    <p><strong>Cover:</strong> {sample.cover_text}</p>
                    <p><strong>Prompt:</strong> {sample.visual_prompt}</p>
                    <p><strong>Caption:</strong> {sample.caption}</p>
                    <p><strong>Theme:</strong> {sample.theme_message}</p>
                    <p><strong>Recurring characters:</strong> {sample.recurring_characters.join(", ")}</p>
                    <p><strong>Voice guardrail:</strong> {sample.voice_guardrail}</p>
                    <p><strong>CTA:</strong> {sample.cta}</p>
                    <p><strong>Hashtags:</strong> {sample.hashtags.join(", ")}</p>
                    {sample.provider_error ? (
                      <div className="proposal-alert-inline" role="alert">
                        <strong>Media provider error:</strong> {sample.provider_error}
                      </div>
                    ) : null}
                    {sample.rate_limited ? (
                      <div className="proposal-status-banner" role="status">
                        Replicate throttled this sample. Retried with backoff {sample.retry_count ?? 0} time
                        {(sample.retry_count ?? 0) === 1 ? "" : "s"} to stay within API limits.
                      </div>
                    ) : null}
                    {canRenderMedia ? (
                      sample.asset_type === "video" ? (
                        <video
                          aria-label={`Video sample ${proposal.proposal_id}-${index}`}
                          src={sample.asset_url}
                          controls
                          muted
                          playsInline
                          preload="metadata"
                          style={{ width: "100%", borderRadius: "8px" }}
                        />
                      ) : (
                        <img
                          aria-label={`Image sample ${proposal.proposal_id}-${index}`}
                          src={sample.asset_url}
                          alt={`${proposal.suggested_handle} generated sample ${index + 1}`}
                          loading="lazy"
                          style={{ width: "100%", borderRadius: "8px" }}
                        />
                      )
                    ) : isReplicatePending ? (
                      <div>Asset is still generating with Replicate. Refresh later to check status.</div>
                    ) : (
                      <div>Asset is still generating. Refresh shortly.</div>
                    )}
                  </article>
                );
              })}
            </div>
            {proposal.generated_samples.length === 0 ? <p>No generated samples available for this proposal.</p> : null}
          </div>
        </section>
      ) : null}
    </AppShell>
  );
}
