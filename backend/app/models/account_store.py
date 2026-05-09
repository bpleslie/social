from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timezone
from typing import Dict, List
from uuid import uuid4


@dataclass
class Account:
    id: str
    workspace_id: str
    platform: str
    handle: str
    publishing_mode: str
    is_enabled: bool
    status: str
    created_at: str


class InMemoryAccountStore:
    def __init__(self) -> None:
        self.accounts: Dict[str, Account] = {}

    def reset(self) -> None:
        self.accounts = {}

    def create_account(
        self,
        workspace_id: str,
        handle: str,
        platform: str,
        publishing_mode: str,
    ) -> Account:
        account = Account(
            id=f"acc_{uuid4().hex[:10]}",
            workspace_id=workspace_id,
            platform=platform,
            handle=handle,
            publishing_mode=publishing_mode,
            is_enabled=True,
            status="active",
            created_at=datetime.now(timezone.utc).isoformat(),
        )
        self.accounts[account.id] = account
        return account

    def has_handle(self, workspace_id: str, handle: str) -> bool:
        return any(
            item.workspace_id == workspace_id and item.handle.lower() == handle.lower()
            for item in self.accounts.values()
        )

    def list_accounts(self, workspace_id: str) -> List[Account]:
        return [item for item in self.accounts.values() if item.workspace_id == workspace_id]

    def update_account(
        self,
        account_id: str,
        publishing_mode: str | None = None,
        is_enabled: bool | None = None,
    ) -> Account:
        account = self.accounts[account_id]
        if publishing_mode is not None:
            account.publishing_mode = publishing_mode
        if is_enabled is not None:
            account.is_enabled = is_enabled
        return account


account_store = InMemoryAccountStore()
