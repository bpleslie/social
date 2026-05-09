import React from "react";
import { describe, expect, it, vi } from "vitest";
import { render, screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import WorkspacePanel from "../src/components/workspace-panel";
import type { WorkspaceMember, WorkspaceResponse } from "../src/lib/api-client";

const mockWorkspace: WorkspaceResponse = {
  id: "ws_abc123",
  name: "Acme Corp",
  created_at: "2026-01-01T00:00:00Z",
};

const mockMembers: WorkspaceMember[] = [
  { id: 1, workspace_id: "ws_abc123", user_id: "u_owner", role: "owner", added_at: "2026-01-01T00:00:00Z" },
  { id: 2, workspace_id: "ws_abc123", user_id: "u_editor", role: "editor", added_at: "2026-01-01T00:00:00Z" },
];

describe("WorkspacePanel", () => {
  it("renders workspace name when workspace is provided", () => {
    render(<WorkspacePanel workspace={mockWorkspace} members={[]} />);
    expect(screen.getByText("Acme Corp")).toBeDefined();
  });

  it("shows create form when no workspace", () => {
    render(<WorkspacePanel workspace={null} members={[]} />);
    expect(screen.getByLabelText("Workspace name")).toBeDefined();
    expect(screen.getByLabelText("Create workspace")).toBeDefined();
  });

  it("calls onCreateWorkspace with trimmed name", async () => {
    const user = userEvent.setup();
    const onCreateWorkspace = vi.fn();
    render(<WorkspacePanel workspace={null} members={[]} onCreateWorkspace={onCreateWorkspace} />);
    await user.type(screen.getByLabelText("Workspace name"), "New Brand  ");
    await user.click(screen.getByLabelText("Create workspace"));
    expect(onCreateWorkspace).toHaveBeenCalledWith("New Brand");
  });

  it("renders member list", () => {
    render(<WorkspacePanel workspace={mockWorkspace} members={mockMembers} />);
    expect(screen.getByLabelText("member u_owner")).toBeDefined();
    expect(screen.getByLabelText("member u_editor")).toBeDefined();
  });

  it("calls onAddMember with userId and role", async () => {
    const user = userEvent.setup();
    const onAddMember = vi.fn();
    render(<WorkspacePanel workspace={mockWorkspace} members={[]} onAddMember={onAddMember} />);
    await user.type(screen.getByLabelText("User ID"), "u_new");
    await user.selectOptions(screen.getByLabelText("Role"), "approver");
    await user.click(screen.getByLabelText("Add member"));
    expect(onAddMember).toHaveBeenCalledWith("u_new", "approver");
  });
});
