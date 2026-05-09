import React from "react";

import { Account, JobRun } from "../lib/api-client";

type AccountsJobsPanelProps = {
  accounts: Account[];
  jobs: JobRun[];
  lastUpdated: string;
  onCreateAccount: (
    handle: string,
    mode: "manual_approval" | "full_autonomous",
  ) => Promise<void> | void;
  onToggleMode: (accountId: string, nextMode: "manual_approval" | "full_autonomous") => void;
  onFailJob: (jobId: string) => void;
  jobStatusFilter?: string;
  onJobStatusFilterChange?: (status: string) => void;
  accountSort?: "created_at_desc" | "created_at_asc" | "handle_asc" | "handle_desc";
  onAccountSortChange?: (sort: "created_at_desc" | "created_at_asc" | "handle_asc" | "handle_desc") => void;
  accountPage?: number;
  accountPageSize?: number;
  accountTotal?: number;
  onAccountPageChange?: (page: number) => void;
  accountEnabledFilter?: "all" | "enabled" | "disabled";
  onAccountEnabledFilterChange?: (filter: "all" | "enabled" | "disabled") => void;
  jobSort?: "created_at_desc" | "created_at_asc" | "job_type_asc" | "job_type_desc";
  onJobSortChange?: (sort: "created_at_desc" | "created_at_asc" | "job_type_asc" | "job_type_desc") => void;
  jobPage?: number;
  jobPageSize?: number;
  jobTotal?: number;
  onJobPageChange?: (page: number) => void;
};

export function AccountsJobsPanel({
  accounts,
  jobs,
  lastUpdated,
  onCreateAccount,
  onToggleMode,
  onFailJob,
  jobStatusFilter: controlledJobStatusFilter,
  onJobStatusFilterChange,
  accountSort: controlledAccountSort,
  onAccountSortChange,
  accountPage: controlledAccountPage,
  accountPageSize = 25,
  accountTotal,
  onAccountPageChange,
  accountEnabledFilter: controlledAccountEnabledFilter,
  onAccountEnabledFilterChange,
  jobSort: controlledJobSort,
  onJobSortChange,
  jobPage: controlledJobPage,
  jobPageSize = 25,
  jobTotal,
  onJobPageChange,
}: AccountsJobsPanelProps) {
  const [handle, setHandle] = React.useState("@new_account");
  const [mode, setMode] = React.useState<"manual_approval" | "full_autonomous">("manual_approval");
  const [localJobStatusFilter, setLocalJobStatusFilter] = React.useState<string>("all");
  const [localAccountSort, setLocalAccountSort] = React.useState<"created_at_desc" | "created_at_asc" | "handle_asc" | "handle_desc">("created_at_desc");
  const [localAccountPage, setLocalAccountPage] = React.useState<number>(1);
  const [localAccountEnabledFilter, setLocalAccountEnabledFilter] = React.useState<"all" | "enabled" | "disabled">("all");
  const [localJobSort, setLocalJobSort] = React.useState<"created_at_desc" | "created_at_asc" | "job_type_asc" | "job_type_desc">("created_at_desc");
  const [localJobPage, setLocalJobPage] = React.useState<number>(1);
  const [createError, setCreateError] = React.useState<string | null>(null);

  const jobStatusFilter = controlledJobStatusFilter ?? localJobStatusFilter;
  const accountSort = controlledAccountSort ?? localAccountSort;
  const accountPage = controlledAccountPage ?? localAccountPage;
  const accountEnabledFilter = controlledAccountEnabledFilter ?? localAccountEnabledFilter;
  const jobsSort = controlledJobSort ?? localJobSort;
  const jobPage = controlledJobPage ?? localJobPage;

  const totalAccounts = accountTotal ?? accounts.length;
  const totalJobs = jobTotal ?? jobs.length;

  const maxAccountPage = Math.max(1, Math.ceil(totalAccounts / accountPageSize));
  const maxJobPage = Math.max(1, Math.ceil(totalJobs / jobPageSize));

  const visibleAccounts = React.useMemo(() => {
    let rows = [...accounts];

    if (accountEnabledFilter === "enabled") rows = rows.filter((account) => account.is_enabled);
    if (accountEnabledFilter === "disabled") rows = rows.filter((account) => !account.is_enabled);

    if (controlledAccountPage !== undefined || controlledAccountSort !== undefined || controlledAccountEnabledFilter !== undefined) {
      return rows;
    }

    if (accountSort === "handle_asc") rows.sort((a, b) => a.handle.localeCompare(b.handle));
    if (accountSort === "handle_desc") rows.sort((a, b) => b.handle.localeCompare(a.handle));
    if (accountSort === "created_at_asc") rows.sort((a, b) => (a.created_at ?? "").localeCompare(b.created_at ?? ""));
    if (accountSort === "created_at_desc") rows.sort((a, b) => (b.created_at ?? "").localeCompare(a.created_at ?? ""));

    const start = (accountPage - 1) * accountPageSize;
    return rows.slice(start, start + accountPageSize);
  }, [
    accounts,
    controlledAccountEnabledFilter,
    controlledAccountPage,
    controlledAccountSort,
    accountEnabledFilter,
    accountSort,
    accountPage,
    accountPageSize,
  ]);

  const visibleJobs = React.useMemo(() => {
    let rows = jobs;
    if (jobStatusFilter === "all") {
      rows = jobs;
    } else {
      rows = jobs.filter((job) => job.status === jobStatusFilter);
    }

    if (controlledJobPage !== undefined || controlledJobSort !== undefined) {
      return rows;
    }

    const sorted = [...rows];
    if (jobsSort === "job_type_asc") sorted.sort((a, b) => a.job_type.localeCompare(b.job_type));
    if (jobsSort === "job_type_desc") sorted.sort((a, b) => b.job_type.localeCompare(a.job_type));
    if (jobsSort === "created_at_asc") sorted.sort((a, b) => (a.created_at ?? "").localeCompare(b.created_at ?? ""));
    if (jobsSort === "created_at_desc") sorted.sort((a, b) => (b.created_at ?? "").localeCompare(a.created_at ?? ""));

    const start = (jobPage - 1) * jobPageSize;
    return sorted.slice(start, start + jobPageSize);
  }, [jobs, jobStatusFilter, controlledJobPage, controlledJobSort, jobsSort, jobPage, jobPageSize]);

  function handleJobStatusFilterChange(next: string): void {
    if (onJobStatusFilterChange) {
      onJobStatusFilterChange(next);
      return;
    }
    setLocalJobStatusFilter(next);
  }

  function handleAccountSortChange(next: "created_at_desc" | "created_at_asc" | "handle_asc" | "handle_desc"): void {
    if (onAccountSortChange) {
      onAccountSortChange(next);
      return;
    }
    setLocalAccountSort(next);
    setLocalAccountPage(1);
  }

  function handleAccountPageChange(next: number): void {
    if (onAccountPageChange) {
      onAccountPageChange(next);
      return;
    }
    setLocalAccountPage(next);
  }

  function handleAccountEnabledFilterChange(next: "all" | "enabled" | "disabled"): void {
    if (onAccountEnabledFilterChange) {
      onAccountEnabledFilterChange(next);
      return;
    }
    setLocalAccountEnabledFilter(next);
    setLocalAccountPage(1);
  }

  function handleJobSortChange(next: "created_at_desc" | "created_at_asc" | "job_type_asc" | "job_type_desc"): void {
    if (onJobSortChange) {
      onJobSortChange(next);
      return;
    }
    setLocalJobSort(next);
    setLocalJobPage(1);
  }

  function handleJobPageChange(next: number): void {
    if (onJobPageChange) {
      onJobPageChange(next);
      return;
    }
    setLocalJobPage(next);
  }

  function validateHandle(value: string): string | null {
    const trimmed = value.trim();
    if (!trimmed.startsWith("@")) {
      return "Handle must start with @ and use only letters, numbers, underscore, or period.";
    }
    if (trimmed.length > 31) {
      return "Handle must be 31 characters or less.";
    }
    if (!/^@[A-Za-z0-9._]+$/.test(trimmed)) {
      return "Handle must start with @ and use only letters, numbers, underscore, or period.";
    }
    return null;
  }

  async function submitCreate(): Promise<void> {
    const error = validateHandle(handle);
    if (error) {
      setCreateError(error);
      return;
    }
    setCreateError(null);
    try {
      await onCreateAccount(handle.trim(), mode);
    } catch (err) {
      const message = err instanceof Error ? err.message : "Unable to create account";
      setCreateError(message);
    }
  }

  return (
    <section style={{ marginTop: "18px" }}>
      <h3>Accounts</h3>
      <p style={{ marginTop: 0 }}>Last updated: {new Date(lastUpdated).toLocaleString()}</p>
      <div className="card" style={{ marginBottom: "8px", display: "grid", gap: "8px" }}>
        <label>
          Account handle
          <input
            aria-label="Account handle"
            value={handle}
            onChange={(event) => setHandle(event.target.value)}
            style={{ marginLeft: "8px" }}
          />
        </label>
        <label>
          Publishing mode
          <select
            aria-label="Publishing mode"
            value={mode}
            onChange={(event) => setMode(event.target.value as "manual_approval" | "full_autonomous")}
            style={{ marginLeft: "8px" }}
          >
            <option value="manual_approval">manual_approval</option>
            <option value="full_autonomous">full_autonomous</option>
          </select>
        </label>
        <div>
          <button onClick={() => void submitCreate()} aria-label="Create account">
            Create account
          </button>
        </div>
        {createError ? <p style={{ color: "#b91c1c", margin: 0 }}>{createError}</p> : null}
      </div>
      <div className="card" style={{ overflowX: "auto" }}>
        <div style={{ display: "flex", gap: "8px", alignItems: "center", marginBottom: "8px" }}>
          <label>
            Account sort
            <select
              aria-label="Account sort"
              value={accountSort}
              onChange={(event) =>
                handleAccountSortChange(
                  event.target.value as "created_at_desc" | "created_at_asc" | "handle_asc" | "handle_desc",
                )
              }
              style={{ marginLeft: "8px" }}
            >
              <option value="created_at_desc">created_at_desc</option>
              <option value="created_at_asc">created_at_asc</option>
              <option value="handle_asc">handle_asc</option>
              <option value="handle_desc">handle_desc</option>
            </select>
          </label>
          <button
            aria-label="Previous accounts page"
            onClick={() => handleAccountPageChange(Math.max(1, accountPage - 1))}
            disabled={accountPage <= 1}
          >
            Prev
          </button>
          <span>Accounts page {accountPage}/{maxAccountPage}</span>
          <button
            aria-label="Next accounts page"
            onClick={() => handleAccountPageChange(Math.min(maxAccountPage, accountPage + 1))}
            disabled={accountPage >= maxAccountPage}
          >
            Next
          </button>
          <label style={{ marginLeft: "8px" }}>
            Account enabled filter
            <select
              aria-label="Account enabled filter"
              value={accountEnabledFilter}
              onChange={(event) =>
                handleAccountEnabledFilterChange(
                  event.target.value as "all" | "enabled" | "disabled",
                )
              }
              style={{ marginLeft: "8px" }}
            >
              <option value="all">all</option>
              <option value="enabled">enabled</option>
              <option value="disabled">disabled</option>
            </select>
          </label>
        </div>
        <table style={{ width: "100%", borderCollapse: "collapse" }}>
          <thead>
            <tr>
              <th align="left">Handle</th>
              <th align="left">Mode</th>
              <th align="left">Enabled</th>
              <th align="left">Actions</th>
            </tr>
          </thead>
          <tbody>
            {visibleAccounts.length ? (
              visibleAccounts.map((account) => (
                <tr key={account.id}>
                  <td>{account.handle}</td>
                  <td>{account.publishing_mode}</td>
                  <td>{String(account.is_enabled)}</td>
                  <td>
                    <button
                      aria-label={`Toggle ${account.id}`}
                      onClick={() =>
                        onToggleMode(
                          account.id,
                          account.publishing_mode === "manual_approval"
                            ? "full_autonomous"
                            : "manual_approval",
                        )
                      }
                    >
                      Toggle {account.id}
                    </button>
                  </td>
                </tr>
              ))
            ) : (
              <tr>
                <td colSpan={4}>No accounts found for the selected page.</td>
              </tr>
            )}
          </tbody>
        </table>
      </div>

      <h3 style={{ marginTop: "14px" }}>Job Runs</h3>
      <div style={{ marginBottom: "8px" }}>
        <label>
          Job status filter
          <select
            aria-label="Job status filter"
            value={jobStatusFilter}
            onChange={(event) => handleJobStatusFilterChange(event.target.value)}
            style={{ marginLeft: "8px" }}
          >
            <option value="all">all</option>
            <option value="queued">queued</option>
            <option value="running">running</option>
            <option value="retry_scheduled">retry_scheduled</option>
            <option value="dead_letter">dead_letter</option>
            <option value="succeeded">succeeded</option>
          </select>
        </label>
        <label style={{ marginLeft: "12px" }}>
          Job sort
          <select
            aria-label="Job sort"
            value={jobsSort}
            onChange={(event) =>
              handleJobSortChange(
                event.target.value as "created_at_desc" | "created_at_asc" | "job_type_asc" | "job_type_desc",
              )
            }
            style={{ marginLeft: "8px" }}
          >
            <option value="created_at_desc">created_at_desc</option>
            <option value="created_at_asc">created_at_asc</option>
            <option value="job_type_asc">job_type_asc</option>
            <option value="job_type_desc">job_type_desc</option>
          </select>
        </label>
        <button
          aria-label="Previous jobs page"
          onClick={() => handleJobPageChange(Math.max(1, jobPage - 1))}
          disabled={jobPage <= 1}
          style={{ marginLeft: "12px" }}
        >
          Prev
        </button>
        <span style={{ marginLeft: "8px" }}>Jobs page {jobPage}/{maxJobPage}</span>
        <button
          aria-label="Next jobs page"
          onClick={() => handleJobPageChange(Math.min(maxJobPage, jobPage + 1))}
          disabled={jobPage >= maxJobPage}
          style={{ marginLeft: "8px" }}
        >
          Next
        </button>
      </div>
      <div className="card" style={{ overflowX: "auto" }}>
        <table style={{ width: "100%", borderCollapse: "collapse" }}>
          <thead>
            <tr>
              <th align="left">Job ID</th>
              <th align="left">Account</th>
              <th align="left">Type</th>
              <th align="left">Status</th>
              <th align="left">Attempt</th>
              <th align="left">Actions</th>
            </tr>
          </thead>
          <tbody>
            {visibleJobs.length ? (
              visibleJobs.map((job) => (
                <tr key={job.id}>
                  <td>{job.id}</td>
                  <td>{job.account_id}</td>
                  <td>{job.job_type}</td>
                  <td>{job.status}</td>
                  <td>{job.attempt}</td>
                  <td>
                    <button onClick={() => onFailJob(job.id)} aria-label={`Fail ${job.id}`}>
                      Fail {job.id}
                    </button>
                  </td>
                </tr>
              ))
            ) : (
              <tr>
                <td colSpan={6}>No jobs match the selected status.</td>
              </tr>
            )}
          </tbody>
        </table>
      </div>
    </section>
  );
}
