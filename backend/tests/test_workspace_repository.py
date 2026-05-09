from __future__ import annotations

import pytest
from fastapi.testclient import TestClient

from app.db.repositories import WorkspaceRepository
from app.main import app


@pytest.fixture()
def repo(tmp_path):
    db_url = f"sqlite+pysqlite:///{tmp_path / 'test.db'}"
    r = WorkspaceRepository(database_url=db_url)
    r.create_tables()
    return r


def test_create_workspace_returns_dict(repo):
    ws = repo.create_workspace(name="Acme Corp")
    assert ws["name"] == "Acme Corp"
    assert ws["id"].startswith("ws_")
    assert "created_at" in ws


def test_get_workspace(repo):
    ws = repo.create_workspace(name="Test Corp")
    fetched = repo.get_workspace(ws["id"])
    assert fetched["id"] == ws["id"]
    assert fetched["name"] == "Test Corp"


def test_get_workspace_not_found(repo):
    with pytest.raises(KeyError):
        repo.get_workspace("unknown")


def test_add_and_list_members(repo):
    ws = repo.create_workspace(name="Team Corp")
    repo.add_member(workspace_id=ws["id"], user_id="user_1", role="owner")
    repo.add_member(workspace_id=ws["id"], user_id="user_2", role="editor")
    members = repo.list_members(ws["id"])
    assert len(members) == 2
    roles = {m["role"] for m in members}
    assert roles == {"owner", "editor"}


def test_add_member_workspace_not_found(repo):
    with pytest.raises(KeyError):
        repo.add_member(workspace_id="no_ws", user_id="u1", role="analyst")
