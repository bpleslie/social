from __future__ import annotations

from datetime import date, timedelta

from app.schemas.materialization import AccountProposalPayload


class AccountConfigMaterializerService:
    def materialize(
        self,
        *,
        workspace_id: str,
        account_id: str,
        proposal: AccountProposalPayload,
    ) -> dict[str, object]:
        planning_date = (date.today() + timedelta(days=1)).isoformat()
        optimizer_date = (date.today() + timedelta(days=1)).isoformat()

        materialized_config = {
            "workspace_id": workspace_id,
            "account_id": account_id,
            "niche_defaults": [proposal.primary_niche],
            "brand_profile": {
                "voice": proposal.voice,
                "visual_style": proposal.content_style,
                "cta_preferences": proposal.cta_preferences,
                "preferred_formats": proposal.preferred_formats,
                "confidence": proposal.confidence,
            },
            "policy_profile": {
                "banned_terms": proposal.banned_terms,
                "banned_topics": proposal.banned_topics,
                "risk_level": proposal.risk_level,
            },
            "publishing_mode": proposal.publishing_mode,
        }

        daily_planning_job = {
            "job_type": "daily_planning_job",
            "workspace_id": workspace_id,
            "account_id": account_id,
            "planning_date": planning_date,
        }
        generation_job = {
            "job_type": "generation_job",
            "workspace_id": workspace_id,
            "account_id": account_id,
            "plan_id": "np_pending_approval",
            "posts_per_niche": proposal.posts_per_niche,
        }
        nightly_optimizer_job = {
            "job_type": "nightly_optimizer_job",
            "workspace_id": workspace_id,
            "account_id": account_id,
            "effective_date": optimizer_date,
        }

        agent_inputs = {
            "niche_selection": {
                "planning_date": planning_date,
                "candidate_niches": [proposal.primary_niche],
                "historical_scores": {},
                "max_niches": 10,
            },
            "concept": {
                "niche": proposal.primary_niche,
                "trend_signals": [],
                "formats": proposal.preferred_formats,
                "variants_per_niche": proposal.posts_per_niche,
            },
            "media_generation": {
                "format": proposal.preferred_formats[0],
                "style": proposal.content_style,
                "variant_count": 3,
            },
            "caption": {
                "voice": proposal.voice,
                "cta_preferences": proposal.cta_preferences,
                "variant_count": 3,
            },
            "compliance": {
                "banned_topics": proposal.banned_topics,
                "banned_terms": proposal.banned_terms,
            },
            "scheduler": {
                "account_id": account_id,
                "cadence_policy": {
                    "reels_per_day": 2,
                    "carousels_per_3_days": 1,
                },
            },
        }

        return {
            "materialized_config": materialized_config,
            "daily_planning_job": daily_planning_job,
            "generation_job": generation_job,
            "nightly_optimizer_job": nightly_optimizer_job,
            "agent_inputs": agent_inputs,
        }
