from app.db.repositories import SqlAccountRepository


def test_sql_repository_create_and_list_accounts():
    repo = SqlAccountRepository(database_url="sqlite+pysqlite:///:memory:")
    repo.create_tables()

    created = repo.create_account(
        workspace_id="ws_sql",
        platform="instagram",
        handle="@sql_growth",
        publishing_mode="manual_approval",
    )

    assert created["workspace_id"] == "ws_sql"
    rows = repo.list_accounts("ws_sql")
    assert len(rows) == 1
    assert rows[0]["id"] == created["id"]


def test_sql_repository_update_account():
    repo = SqlAccountRepository(database_url="sqlite+pysqlite:///:memory:")
    repo.create_tables()
    created = repo.create_account(
        workspace_id="ws_sql",
        platform="instagram",
        handle="@sql_fit",
        publishing_mode="manual_approval",
    )

    updated = repo.update_account(
        account_id=created["id"],
        publishing_mode="full_autonomous",
        is_enabled=False,
    )

    assert updated["publishing_mode"] == "full_autonomous"
    assert updated["is_enabled"] is False
