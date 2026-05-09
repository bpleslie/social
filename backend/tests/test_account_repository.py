from app.models.account_store import account_store


def test_create_and_list_accounts():
    account_store.reset()

    created = account_store.create_account(
        workspace_id="ws_1",
        handle="@growth_lab",
        platform="instagram",
        publishing_mode="manual_approval",
    )

    assert created.workspace_id == "ws_1"
    assert created.handle == "@growth_lab"

    items = account_store.list_accounts(workspace_id="ws_1")
    assert len(items) == 1
    assert items[0].id == created.id


def test_update_account_mode():
    account_store.reset()
    created = account_store.create_account(
        workspace_id="ws_1",
        handle="@fit_lab",
        platform="instagram",
        publishing_mode="manual_approval",
    )

    updated = account_store.update_account(
        account_id=created.id,
        publishing_mode="full_autonomous",
        is_enabled=False,
    )

    assert updated.publishing_mode == "full_autonomous"
    assert updated.is_enabled is False
