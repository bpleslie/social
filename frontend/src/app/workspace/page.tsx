"use client";

import React, { useEffect, useState } from "react";

import { AppShell } from "../../components/app-shell";
import WorkspacePanel from "../../components/workspace-panel";
import {
  addWorkspaceMember,
  createWorkspace,
  getWorkspace,
  listWorkspaceMembers,
  type WorkspaceMember,
  type WorkspaceResponse,
} from "../../lib/api-client";

const workspaceId = "ws_1";

export default function WorkspacePage() {
  const [workspace, setWorkspace] = useState<WorkspaceResponse | null>(null);
  const [workspaceMembers, setWorkspaceMembers] = useState<WorkspaceMember[]>([]);
  const [error, setError] = useState<string | null>(null);

  async function refresh(): Promise<void> {
    setError(null);
    try {
      const ws = await getWorkspace(workspaceId);
      setWorkspace(ws);
      const membersRes = await listWorkspaceMembers(ws.id);
      setWorkspaceMembers(membersRes.items);
    } catch {
      setWorkspace(null);
      setWorkspaceMembers([]);
    }
  }

  useEffect(() => {
    void refresh();
  }, []);

  async function handleCreateWorkspace(name: string): Promise<void> {
    setError(null);
    try {
      const ws = await createWorkspace(name);
      setWorkspace(ws);
      const membersRes = await listWorkspaceMembers(ws.id);
      setWorkspaceMembers(membersRes.items);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed creating workspace");
    }
  }

  async function handleAddMember(userId: string, role: WorkspaceMember["role"]): Promise<void> {
    if (!workspace) return;
    setError(null);
    try {
      await addWorkspaceMember(workspace.id, userId, role);
      const membersRes = await listWorkspaceMembers(workspace.id);
      setWorkspaceMembers(membersRes.items);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed adding member");
    }
  }

  return (
    <AppShell
      title="Workspace"
      subtitle="Manage workspace identity and role-based member access"
      focus="Keep workspace ownership clear and member roles aligned with publishing responsibilities."
      actions={<button onClick={() => void refresh()}>Refresh</button>}
    >
      {error ? <p style={{ color: "#b91c1c" }}>Error: {error}</p> : null}
      <WorkspacePanel
        workspace={workspace}
        members={workspaceMembers}
        onCreateWorkspace={(name) => void handleCreateWorkspace(name)}
        onAddMember={(userId, role) => void handleAddMember(userId, role)}
      />
    </AppShell>
  );
}
