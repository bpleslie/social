from app.schemas.materialization import AccountProposalPayload
from app.services.account_config_materializer_service import AccountConfigMaterializerService


def test_materialize_maps_proposal_into_agent_inputs_and_jobs():
    service = AccountConfigMaterializerService()
    proposal = AccountProposalPayload(
        suggested_handle="@aiprod.playbook",
        primary_niche="AI Tools & Productivity",
        content_style="clean cinematic",
        voice="light practical",
        publishing_mode="manual_approval",
        confidence=0.84,
        risk_level="low",
        cta_preferences=["save this", "share with a friend"],
        banned_terms=["guaranteed"],
        banned_topics=["controversial"],
        preferred_formats=["reel", "carousel"],
        posts_per_niche=2,
    )

    result = service.materialize(
        workspace_id="ws_1",
        account_id="acc_1",
        proposal=proposal,
    )

    assert result["materialized_config"]["workspace_id"] == "ws_1"
    assert result["materialized_config"]["account_id"] == "acc_1"
    assert result["materialized_config"]["niche_defaults"] == ["AI Tools & Productivity"]

    assert result["daily_planning_job"]["job_type"] == "daily_planning_job"
    assert result["generation_job"]["job_type"] == "generation_job"
    assert result["nightly_optimizer_job"]["job_type"] == "nightly_optimizer_job"

    assert result["agent_inputs"]["concept"]["niche"] == "AI Tools & Productivity"
    assert result["agent_inputs"]["media_generation"]["style"] == "clean cinematic"
    assert result["agent_inputs"]["caption"]["voice"] == "light practical"
    assert result["agent_inputs"]["compliance"]["banned_terms"] == ["guaranteed"]
