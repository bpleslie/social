"use client";

import React, { useState } from "react";
import type { WorkspaceMember, WorkspaceResponse } from "../lib/api-client";

type Props = {
  workspace: WorkspaceResponse | null;
  members: WorkspaceMember[];
  onCreateWorkspace?: (name: string) => void;
  onAddMember?: (userId: string, role: WorkspaceMember["role"]) => void;
};

const ROLE_LABELS: Record<WorkspaceMember["role"], string> = {
  owner: "Owner",
  editor: "Editor",
  approver: "Approver",
  analyst: "Analyst",
};

export default function WorkspacePanel({
  workspace,
  members,
  onCreateWorkspace,
  onAddMember,
}: Props) {
  const [newName, setNewName] = useState("");
  const [newUserId, setNewUserId] = useState("");
  const [newRole, setNewRole] = useState<WorkspaceMember["role"]>("editor");

  return (
    <section aria-label="Workspace panel">
      <h2>Workspace</h2>

      {workspace ? (
        <div aria-label="workspace info">
          <p>
            <strong>{workspace.name}</strong>{" "}
            <span style={{ color: "#888", fontSize: "0.8em" }}>{workspace.id}</span>
          </p>
        </div>
      ) : (
        <div aria-label="create workspace form">
          <input
            aria-label="Workspace name"
            value={newName}
            onChange={(e) => setNewName(e.target.value)}
            placeholder="Workspace name"
          />
          <button
            aria-label="Create workspace"
            disabled={!newName.trim()}
            onClick={() => {
              onCreateWorkspace?.(newName.trim());
              setNewName("");
            }}
          >
            Create
          </button>
        </div>
      )}

      <h3>Members ({members.length})</h3>
      <ul aria-label="member list">
        {members.map((m) => (
          <li key={m.id} aria-label={`member ${m.user_id}`}>
            {m.user_id} — {ROLE_LABELS[m.role] ?? m.role}
          </li>
        ))}
      </ul>

      {workspace && (
        <div aria-label="add member form">
          <input
            aria-label="User ID"
            value={newUserId}
            onChange={(e) => setNewUserId(e.target.value)}
            placeholder="user_id"
          />
          <select
            aria-label="Role"
            value={newRole}
            onChange={(e) => setNewRole(e.target.value as WorkspaceMember["role"])}
          >
            {(["owner", "editor", "approver", "analyst"] as const).map((r) => (
              <option key={r} value={r}>
                {ROLE_LABELS[r]}
              </option>
            ))}
          </select>
          <button
            aria-label="Add member"
            disabled={!newUserId.trim()}
            onClick={() => {
              onAddMember?.(newUserId.trim(), newRole);
              setNewUserId("");
            }}
          >
            Add
          </button>
        </div>
      )}
    </section>
  );
}
