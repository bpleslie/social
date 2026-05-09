"use client";

import Link from "next/link";
import React, { useEffect, useMemo, useState } from "react";

import { AppShell } from "../components/app-shell";
import { StatusBadge } from "../components/status-badge";
import {
  getInsightsSummary,
  listAccountProposals,
  listAccounts,
  listJobs,
  type InsightsSummaryResponse,
} from "../lib/api-client";

const workspaceId = "ws_1";

export default function DashboardPage() {
  const [activeAccounts, setActiveAccounts] = useState(0);
  const [trackedJobs, setTrackedJobs] = useState(0);
  const [pipelineStatus, setPipelineStatus] = useState<"winner" | "neutral" | "underperformer">("neutral");
  const [proposedCount, setProposedCount] = useState(0);
  const [archivedCount, setArchivedCount] = useState(0);
  const [pendingMediaCount, setPendingMediaCount] = useState(0);
  const [insights, setInsights] = useState<InsightsSummaryResponse | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [lastUpdated, setLastUpdated] = useState<string>(new Date().toISOString());

  async function refresh(): Promise<void> {
    setLoading(true);
    setError(null);
    try {
      const accountsRes = await listAccounts(workspaceId, { page: 1, pageSize: 25 });
      setActiveAccounts(accountsRes.total);

      const jobLists = await Promise.all(accountsRes.items.map((account) => listJobs(account.id, { page: 1, pageSize: 25 })));
      const jobs = jobLists.flatMap((result) => result.items);
      setTrackedJobs(jobs.length);

      if (!jobs.length) {
        setPipelineStatus("neutral");
      } else if (jobs.some((job) => job.status === "dead_letter")) {
        setPipelineStatus("underperformer");
      } else if (jobs.some((job) => job.status === "retry_scheduled" || job.status === "running")) {
        setPipelineStatus("neutral");
      } else {
        setPipelineStatus("winner");
      }

      const [proposed, archived] = await Promise.all([
        listAccountProposals(workspaceId, "proposed"),
        listAccountProposals(workspaceId, "archived"),
      ]);
      setProposedCount(proposed.total);
      setArchivedCount(archived.total);

      const pending = proposed.items
        .flatMap((proposal) => proposal.generated_samples)
        .filter((sample) => ["starting", "processing"].includes(sample.generation_status)).length;
      setPendingMediaCount(pending);

      if (accountsRes.items.length) {
        setInsights(await getInsightsSummary(accountsRes.items[0].id));
      } else {
        setInsights(null);
      }

      setLastUpdated(new Date().toISOString());
    } catch (err) {
      setError(err instanceof Error ? err.message : "Unknown error");
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => {
    void refresh();
    const intervalId = window.setInterval(() => {
      void refresh();
    }, 15000);

    return () => {
      window.clearInterval(intervalId);
    };
  }, []);

  const topNiche = useMemo(() => insights?.top_niches?.[0]?.name ?? "No data yet", [insights]);

  return (
    <AppShell
      title="Operations Dashboard"
      subtitle="Proposal generation and review first, account monitoring second"
      focus="Triage proposal volume, pending media, and pipeline health before diving into details."
      actions={<button onClick={() => void refresh()}>Refresh</button>}
    >
      {error ? <p style={{ color: "#b91c1c" }}>Error: {error}</p> : null}
      {loading ? <p>Loading...</p> : null}

      <section className="kpi-grid" aria-label="dashboard-kpi-grid">
        <div className="card">
          <strong>Open Proposals</strong>
          <div>{proposedCount}</div>
        </div>
        <div className="card">
          <strong>Media In Progress</strong>
          <div>{pendingMediaCount}</div>
        </div>
        <div className="card">
          <strong>Active Accounts</strong>
          <div>{activeAccounts}</div>
        </div>
        <div className="card">
          <strong>Pipeline Health</strong>
          <div>
            <StatusBadge label={pipelineStatus} />
          </div>
        </div>
      </section>

      <section className="card" style={{ marginTop: "14px" }}>
        <h3>Quick Actions</h3>
        <div style={{ display: "flex", gap: "8px", flexWrap: "wrap" }}>
          <Link href="/proposals">
            <button>Go to Proposal Studio</button>
          </Link>
          <Link href="/monitoring">
            <button>Go to Monitoring</button>
          </Link>
          <Link href="/planning">
            <button>Go to Planning</button>
          </Link>
        </div>
      </section>

      <section className="card" style={{ marginTop: "14px" }}>
        <h3>Snapshot</h3>
        <p>
          Tracked jobs: {trackedJobs} | Archived proposals: {archivedCount}
        </p>
        <p>
          Top niche signal: {topNiche}
        </p>
        <p style={{ marginBottom: 0 }}>Last updated: {new Date(lastUpdated).toLocaleString()}</p>
      </section>
    </AppShell>
  );
}
