from __future__ import annotations

from typing import Literal

from pydantic import BaseModel


class CreateWorkspaceRequest(BaseModel):
    name: str


class WorkspaceResponse(BaseModel):
    id: str
    name: str
    created_at: str


class AddMemberRequest(BaseModel):
    user_id: str
    role: Literal["owner", "editor", "approver", "analyst"]


class WorkspaceMemberResponse(BaseModel):
    id: int
    workspace_id: str
    user_id: str
    role: str
    added_at: str


class ListMembersResponse(BaseModel):
    items: list[WorkspaceMemberResponse]
    total: int
