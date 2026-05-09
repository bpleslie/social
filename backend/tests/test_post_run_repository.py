from __future__ import annotations

import pytest

from app.db.repositories import PostRunRepository


@pytest.fixture()
def repo(tmp_path):
    db_url = f"sqlite+pysqlite:///{tmp_path / 'test.db'}"
    r = PostRunRepository(database_url=db_url)
    r.create_tables()
    return r


def test_create_post_run_returns_dict(repo):
    pr = repo.create_post_run(
        account_id="acc_1",
        draft_id="dr_1",
        niche="AI Tools",
        format="reel",
        hook="Did you know?",
    )
    assert pr["account_id"] == "acc_1"
    assert pr["draft_id"] == "dr_1"
    assert pr["niche"] == "AI Tools"
    assert pr["id"].startswith("pr_")
    assert "published_at" in pr


def test_record_metrics_returns_dict(repo):
    pr = repo.create_post_run(account_id="acc_1")
    m = repo.record_metrics(
        post_run_id=pr["id"],
        account_id="acc_1",
        window="6h",
        engagement_score=0.72,
        label="winner",
        niche="AI Tools",
        template_id="tpl_1",
    )
    assert m["account_id"] == "acc_1"
    assert m["engagement_score"] == 0.72
    assert m["label"] == "winner"
    assert m["window"] == "6h"


def test_list_metrics_for_account(repo):
    pr = repo.create_post_run(account_id="acc_1")
    repo.record_metrics(post_run_id=pr["id"], account_id="acc_1", window="6h", engagement_score=0.65, label="neutral")
    repo.record_metrics(post_run_id=pr["id"], account_id="acc_1", window="24h", engagement_score=0.78, label="winner")
    # Different account — should not appear
    repo.record_metrics(post_run_id=pr["id"], account_id="acc_2", window="6h", engagement_score=0.50, label="underperformer")

    results = repo.list_metrics_for_account("acc_1")
    assert len(results) == 2
    accounts = {m["account_id"] for m in results}
    assert accounts == {"acc_1"}


def test_list_metrics_empty_for_unknown_account(repo):
    results = repo.list_metrics_for_account("unknown_acc")
    assert results == []
