import React from "react";
import { fireEvent, render, screen } from "@testing-library/react";

import { AccountsJobsPanel } from "../src/components/accounts-jobs-panel";


describe("AccountsJobsPanel", () => {
  it("renders account and job rows", () => {
    render(
      <AccountsJobsPanel
        accounts={[{ id: "acc_1", handle: "@demo", publishing_mode: "manual_approval", is_enabled: true }]}
        jobs={[{ id: "job_1", account_id: "acc_1", job_type: "publish_job", status: "queued", attempt: 1 }]}
        lastUpdated="2026-05-03T18:00:00Z"
        onCreateAccount={() => {}}
        onToggleMode={() => {}}
        onFailJob={() => {}}
      />,
    );

    expect(screen.getByText("@demo")).toBeInTheDocument();
    expect(screen.getByText("job_1")).toBeInTheDocument();
    expect(screen.getByText(/Last updated:/)).toBeInTheDocument();
  });

  it("invokes fail callback when clicking fail button", () => {
    const onFailJob = vi.fn();
    const onCreateAccount = vi.fn();
    const onToggleMode = vi.fn();
    render(
      <AccountsJobsPanel
        accounts={[{ id: "acc_1", handle: "@demo", publishing_mode: "manual_approval", is_enabled: true }]}
        jobs={[{ id: "job_1", account_id: "acc_1", job_type: "publish_job", status: "queued", attempt: 1 }]}
        lastUpdated="2026-05-03T18:00:00Z"
        onCreateAccount={onCreateAccount}
        onToggleMode={onToggleMode}
        onFailJob={onFailJob}
      />,
    );

    fireEvent.click(screen.getByRole("button", { name: "Fail job_1" }));
    expect(onFailJob).toHaveBeenCalledWith("job_1");

    fireEvent.change(screen.getByLabelText("Account handle"), { target: { value: "@new_demo" } });
    fireEvent.change(screen.getByLabelText("Publishing mode"), { target: { value: "full_autonomous" } });
    fireEvent.click(screen.getByRole("button", { name: "Create account" }));
    expect(onCreateAccount).toHaveBeenCalledWith("@new_demo", "full_autonomous");

    fireEvent.click(screen.getByRole("button", { name: "Toggle acc_1" }));
    expect(onToggleMode).toHaveBeenCalledWith("acc_1", "full_autonomous");
  });

  it("blocks create for invalid handle", () => {
    const onFailJob = vi.fn();
    const onCreateAccount = vi.fn();
    const onToggleMode = vi.fn();
    render(
      <AccountsJobsPanel
        accounts={[{ id: "acc_1", handle: "@demo", publishing_mode: "manual_approval", is_enabled: true }]}
        jobs={[{ id: "job_1", account_id: "acc_1", job_type: "publish_job", status: "queued", attempt: 1 }]}
        lastUpdated="2026-05-03T18:00:00Z"
        onCreateAccount={onCreateAccount}
        onToggleMode={onToggleMode}
        onFailJob={onFailJob}
      />,
    );

    fireEvent.change(screen.getByLabelText("Account handle"), { target: { value: "bad handle" } });
    fireEvent.click(screen.getByRole("button", { name: "Create account" }));

    expect(onCreateAccount).not.toHaveBeenCalled();
    expect(screen.getByText(/Handle must start with @/)).toBeInTheDocument();
  });

  it("shows server error when create account fails", async () => {
    const onFailJob = vi.fn();
    const onCreateAccount = vi.fn().mockRejectedValue(new Error("API 409: handle already exists in workspace"));
    const onToggleMode = vi.fn();
    render(
      <AccountsJobsPanel
        accounts={[{ id: "acc_1", handle: "@demo", publishing_mode: "manual_approval", is_enabled: true }]}
        jobs={[{ id: "job_1", account_id: "acc_1", job_type: "publish_job", status: "queued", attempt: 1 }]}
        lastUpdated="2026-05-03T18:00:00Z"
        onCreateAccount={onCreateAccount}
        onToggleMode={onToggleMode}
        onFailJob={onFailJob}
      />,
    );

    fireEvent.change(screen.getByLabelText("Account handle"), { target: { value: "@demo" } });
    fireEvent.click(screen.getByRole("button", { name: "Create account" }));

    expect(await screen.findByText(/handle already exists/i)).toBeInTheDocument();
  });

  it("filters jobs by selected status", () => {
    render(
      <AccountsJobsPanel
        accounts={[{ id: "acc_1", handle: "@demo", publishing_mode: "manual_approval", is_enabled: true }]}
        jobs={[
          { id: "job_1", account_id: "acc_1", job_type: "publish_job", status: "queued", attempt: 1 },
          { id: "job_2", account_id: "acc_1", job_type: "publish_job", status: "dead_letter", attempt: 2 },
        ]}
        lastUpdated="2026-05-03T18:00:00Z"
        onCreateAccount={() => {}}
        onToggleMode={() => {}}
        onFailJob={() => {}}
      />,
    );

    fireEvent.change(screen.getByLabelText("Job status filter"), { target: { value: "dead_letter" } });

    expect(screen.getByText("job_2")).toBeInTheDocument();
    expect(screen.queryByText("job_1")).not.toBeInTheDocument();
  });

  it("calls status filter change callback when provided", () => {
    const onJobStatusFilterChange = vi.fn();
    render(
      <AccountsJobsPanel
        accounts={[{ id: "acc_1", handle: "@demo", publishing_mode: "manual_approval", is_enabled: true }]}
        jobs={[
          { id: "job_1", account_id: "acc_1", job_type: "publish_job", status: "queued", attempt: 1 },
          { id: "job_2", account_id: "acc_1", job_type: "publish_job", status: "dead_letter", attempt: 2 },
        ]}
        lastUpdated="2026-05-03T18:00:00Z"
        onCreateAccount={() => {}}
        onToggleMode={() => {}}
        onFailJob={() => {}}
        jobStatusFilter="all"
        onJobStatusFilterChange={onJobStatusFilterChange}
      />,
    );

    fireEvent.change(screen.getByLabelText("Job status filter"), { target: { value: "dead_letter" } });

    expect(onJobStatusFilterChange).toHaveBeenCalledWith("dead_letter");
  });

  it("shows empty-state message when no jobs match filter", () => {
    render(
      <AccountsJobsPanel
        accounts={[{ id: "acc_1", handle: "@demo", publishing_mode: "manual_approval", is_enabled: true }]}
        jobs={[
          { id: "job_1", account_id: "acc_1", job_type: "publish_job", status: "queued", attempt: 1 },
        ]}
        lastUpdated="2026-05-03T18:00:00Z"
        onCreateAccount={() => {}}
        onToggleMode={() => {}}
        onFailJob={() => {}}
      />,
    );

    fireEvent.change(screen.getByLabelText("Job status filter"), { target: { value: "dead_letter" } });

    expect(screen.getByText("No jobs match the selected status."))
      .toBeInTheDocument();
  });

  it("shows empty-state when no accounts exist", () => {
    render(
      <AccountsJobsPanel
        accounts={[]}
        jobs={[]}
        lastUpdated="2026-05-03T18:00:00Z"
        onCreateAccount={() => {}}
        onToggleMode={() => {}}
        onFailJob={() => {}}
      />,
    );

    expect(screen.getByText("No accounts found for the selected page."))
      .toBeInTheDocument();
  });

  it("calls pagination and sort callbacks when provided", () => {
    const onAccountSortChange = vi.fn();
    const onAccountPageChange = vi.fn();
    const onJobSortChange = vi.fn();
    const onJobPageChange = vi.fn();

    render(
      <AccountsJobsPanel
        accounts={[{ id: "acc_1", handle: "@demo", publishing_mode: "manual_approval", is_enabled: true }]}
        jobs={[{ id: "job_1", account_id: "acc_1", job_type: "publish_job", status: "queued", attempt: 1 }]}
        lastUpdated="2026-05-03T18:00:00Z"
        onCreateAccount={() => {}}
        onToggleMode={() => {}}
        onFailJob={() => {}}
        accountSort="created_at_desc"
        onAccountSortChange={onAccountSortChange}
        accountPage={2}
        accountPageSize={10}
        accountTotal={35}
        onAccountPageChange={onAccountPageChange}
        jobSort="created_at_desc"
        onJobSortChange={onJobSortChange}
        jobPage={2}
        jobPageSize={10}
        jobTotal={31}
        onJobPageChange={onJobPageChange}
      />,
    );

    fireEvent.change(screen.getByLabelText("Account sort"), { target: { value: "handle_asc" } });
    expect(onAccountSortChange).toHaveBeenCalledWith("handle_asc");

    fireEvent.click(screen.getByRole("button", { name: "Previous accounts page" }));
    expect(onAccountPageChange).toHaveBeenCalledWith(1);

    fireEvent.change(screen.getByLabelText("Job sort"), { target: { value: "job_type_asc" } });
    expect(onJobSortChange).toHaveBeenCalledWith("job_type_asc");

    fireEvent.click(screen.getByRole("button", { name: "Next jobs page" }));
    expect(onJobPageChange).toHaveBeenCalledWith(3);
  });

  it("calls account enabled filter callback when provided", () => {
    const onAccountEnabledFilterChange = vi.fn();

    render(
      <AccountsJobsPanel
        accounts={[{ id: "acc_1", handle: "@demo", publishing_mode: "manual_approval", is_enabled: true }]}
        jobs={[{ id: "job_1", account_id: "acc_1", job_type: "publish_job", status: "queued", attempt: 1 }]}
        lastUpdated="2026-05-03T18:00:00Z"
        onCreateAccount={() => {}}
        onToggleMode={() => {}}
        onFailJob={() => {}}
        accountEnabledFilter="all"
        onAccountEnabledFilterChange={onAccountEnabledFilterChange}
      />,
    );

    fireEvent.change(screen.getByLabelText("Account enabled filter"), { target: { value: "disabled" } });

    expect(onAccountEnabledFilterChange).toHaveBeenCalledWith("disabled");
  });
});
