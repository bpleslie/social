"use client";

import React, { useEffect, useMemo, useState } from "react";

import { AccountsJobsPanel } from "../../components/accounts-jobs-panel";
import { AppShell } from "../../components/app-shell";
import { CalendarPanel } from "../../components/calendar-panel";
import { ExperimentsPanel } from "../../components/experiments-panel";
import { InsightsPanel } from "../../components/insights-panel";
import { SchedulerPanel } from "../../components/scheduler-panel";
import {
  createAccount,
  createJob,
  failJob,
  getCalendar,
  getExperimentsSummary,
  getInsightsSummary,
  getOptimizerWeights,
  getSchedulerRecommendations,
  listAccounts,
  listJobs,
  updateAccount,
  type Account,
  type CalendarResponse,
  type ExperimentsSummaryResponse,
  type InsightsSummaryResponse,
  type JobRun,
  type OptimizerWeightsResponse,
  type SchedulerRecommendationsResponse,
} from "../../lib/api-client";

const workspaceId = "ws_1";

export default function MonitoringPage() {
  const [accounts, setAccounts] = useState<Account[]>([]);
  const [jobs, setJobs] = useState<JobRun[]>([]);
  const [jobStatusFilter, setJobStatusFilter] = useState<string>("all");
  const [accountPage, setAccountPage] = useState<number>(1);
  const [accountPageSize] = useState<number>(10);
  const [accountSort, setAccountSort] = useState<"created_at_desc" | "created_at_asc" | "handle_asc" | "handle_desc">("created_at_desc");
  const [accountEnabledFilter, setAccountEnabledFilter] = useState<"all" | "enabled" | "disabled">("all");
  const [accountTotal, setAccountTotal] = useState<number>(0);
  const [jobPage, setJobPage] = useState<number>(1);
  const [jobPageSize] = useState<number>(10);
  const [jobSort, setJobSort] = useState<"created_at_desc" | "created_at_asc" | "job_type_asc" | "job_type_desc">("created_at_desc");
  const [jobTotal, setJobTotal] = useState<number>(0);
  const [insightsSummary, setInsightsSummary] = useState<InsightsSummaryResponse | null>(null);
  const [experimentsSummary, setExperimentsSummary] = useState<ExperimentsSummaryResponse | null>(null);
  const [calendarData, setCalendarData] = useState<CalendarResponse | null>(null);
  const [schedulerRecs, setSchedulerRecs] = useState<SchedulerRecommendationsResponse | null>(null);
  const [optimizerWeights, setOptimizerWeights] = useState<OptimizerWeightsResponse | null>(null);
  const [lastUpdated, setLastUpdated] = useState<string>(new Date().toISOString());
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  async function refreshData(
    nextJobStatusFilter: string = jobStatusFilter,
    nextAccountPage: number = accountPage,
    nextAccountSort: "created_at_desc" | "created_at_asc" | "handle_asc" | "handle_desc" = accountSort,
    nextAccountEnabledFilter: "all" | "enabled" | "disabled" = accountEnabledFilter,
    nextJobPage: number = jobPage,
    nextJobSort: "created_at_desc" | "created_at_asc" | "job_type_asc" | "job_type_desc" = jobSort,
  ): Promise<void> {
    setLoading(true);
    setError(null);
    try {
      const accountsRes = await listAccounts(workspaceId, {
        page: nextAccountPage,
        pageSize: accountPageSize,
        sort: nextAccountSort,
        isEnabled:
          nextAccountEnabledFilter === "all"
            ? undefined
            : nextAccountEnabledFilter === "enabled",
      });
      setAccounts(accountsRes.items);
      setAccountTotal(accountsRes.total);

      const listOptions = {
        page: nextJobPage,
        pageSize: jobPageSize,
        sort: nextJobSort,
        status: nextJobStatusFilter === "all" ? undefined : nextJobStatusFilter,
      };
      const jobLists = await Promise.all(accountsRes.items.map((account) => listJobs(account.id, listOptions)));
      const mergedJobs = jobLists.flatMap((item) => item.items);
      const mergedTotal = jobLists.reduce((sum, item) => sum + item.total, 0);
      setJobs(mergedJobs);
      setJobTotal(mergedTotal);

      const insightsAccount = accountsRes.items[0];
      if (insightsAccount) {
        const [summary, experiments, calendar, schedulerData, weights] = await Promise.all([
          getInsightsSummary(insightsAccount.id),
          getExperimentsSummary(insightsAccount.id),
          getCalendar(insightsAccount.id),
          getSchedulerRecommendations(insightsAccount.id),
          getOptimizerWeights(insightsAccount.id),
        ]);
        setInsightsSummary(summary);
        setExperimentsSummary(experiments);
        setCalendarData(calendar);
        setSchedulerRecs(schedulerData);
        setOptimizerWeights(weights);
      } else {
        setInsightsSummary(null);
        setExperimentsSummary(null);
        setCalendarData(null);
        setSchedulerRecs(null);
        setOptimizerWeights(null);
      }

      setLastUpdated(new Date().toISOString());
    } catch (err) {
      setError(err instanceof Error ? err.message : "Unknown error");
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => {
    void refreshData();
    const intervalId = window.setInterval(() => {
      void refreshData();
    }, 15000);

    return () => {
      window.clearInterval(intervalId);
    };
  }, [jobStatusFilter, accountPage, accountSort, accountEnabledFilter, jobPage, jobSort]);

  const summary = useMemo(() => {
    if (!jobs.length) return "No jobs tracked yet.";
    const running = jobs.filter((job) => job.status === "running").length;
    const retry = jobs.filter((job) => job.status === "retry_scheduled").length;
    const failed = jobs.filter((job) => job.status === "dead_letter").length;
    return `Running ${running} | Retry ${retry} | Dead-letter ${failed}`;
  }, [jobs]);

  async function handleCreateSampleJob(): Promise<void> {
    if (!accounts.length) return;
    await createJob({
      account_id: accounts[0].id,
      job_type: "validation_6h_job",
      payload: { post_run_id: `pr_${Date.now()}` },
    });
    await refreshData();
  }

  async function handleFailJob(jobId: string): Promise<void> {
    const job = jobs.find((item) => item.id === jobId);
    if (!job) return;
    await failJob(jobId, {
      error_code: "MANUAL_FAIL",
      retryable: true,
      attempt: job.attempt,
    });
    await refreshData();
  }

  async function handleCreateAccount(
    handle: string,
    mode: "manual_approval" | "full_autonomous",
  ): Promise<void> {
    await createAccount({
      workspace_id: workspaceId,
      platform: "instagram",
      handle,
      publishing_mode: mode,
    });
    await refreshData();
  }

  async function handleToggleMode(
    accountId: string,
    nextMode: "manual_approval" | "full_autonomous",
  ): Promise<void> {
    await updateAccount(accountId, {
      publishing_mode: nextMode,
    });
    await refreshData();
  }

  return (
    <AppShell
      title="Monitoring"
      subtitle="Track generated accounts, jobs, scheduling, and engagement trends"
      focus="Watch account and job stability, then tune cadence, experiments, and schedule quality."
      actions={
        <div style={{ display: "flex", gap: "8px" }}>
          <button onClick={() => void refreshData()}>Refresh</button>
          <button onClick={() => void handleCreateSampleJob()} disabled={!accounts.length}>
            Create Sample Job
          </button>
        </div>
      }
    >
      {error ? <p style={{ color: "#b91c1c" }}>Error: {error}</p> : null}
      {loading ? <p>Loading...</p> : null}

      <section className="card">
        <strong>Job Summary</strong>
        <p style={{ marginBottom: 0 }}>{summary}</p>
      </section>

      <AccountsJobsPanel
        accounts={accounts}
        jobs={jobs}
        lastUpdated={lastUpdated}
        onCreateAccount={(handle, mode) => void handleCreateAccount(handle, mode)}
        onToggleMode={(accountId, nextMode) => void handleToggleMode(accountId, nextMode)}
        onFailJob={(jobId) => void handleFailJob(jobId)}
        jobStatusFilter={jobStatusFilter}
        onJobStatusFilterChange={(next) => setJobStatusFilter(next)}
        accountSort={accountSort}
        onAccountSortChange={(next) => setAccountSort(next)}
        accountPage={accountPage}
        accountPageSize={accountPageSize}
        accountTotal={accountTotal}
        onAccountPageChange={(next) => setAccountPage(next)}
        accountEnabledFilter={accountEnabledFilter}
        onAccountEnabledFilterChange={(next) => setAccountEnabledFilter(next)}
        jobSort={jobSort}
        onJobSortChange={(next) => setJobSort(next)}
        jobPage={jobPage}
        jobPageSize={jobPageSize}
        jobTotal={jobTotal}
        onJobPageChange={(next) => setJobPage(next)}
      />

      <InsightsPanel summary={insightsSummary} />
      <ExperimentsPanel report={experimentsSummary} />
      <SchedulerPanel recommendations={schedulerRecs} weights={optimizerWeights} />
      <CalendarPanel calendar={calendarData} />
    </AppShell>
  );
}
