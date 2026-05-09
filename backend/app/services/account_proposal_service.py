from __future__ import annotations

from uuid import uuid4


class AccountProposalService:
    """Generate candidate account proposals for manual review and approval."""

    _NICHE_BLUEPRINTS: tuple[dict[str, object], ...] = (
        {
            "niche": "AI Tools & Productivity",
            "slug": "aiprod",
            "style": "clean cinematic",
            "voice": "light practical",
            "risk": "low",
            "reasons": ["High trend velocity", "Strong historical fit", "Low compliance risk"],
            "content_types": ["tool teardown", "workflow comparison", "before-after automation"],
            "hook_styles": ["time-saved metric", "mistake-first", "stack ranking"],
            "audience_personas": ["solo founder", "operations lead", "creator entrepreneur"],
            "example_posts": [
                "3 automations that saved our ops team 11 hours this week",
                "Notion AI vs ChatGPT Projects: which workflow actually ships faster?",
                "The exact SOP we used to turn briefs into publish-ready reels in 40 minutes",
            ],
            "example_captions": [
                "Most AI setups fail because the handoff step is vague. Here is the 4-step template we use daily.",
                "If your team is still copy-pasting prompts, steal this workflow map and adapt it in 15 minutes.",
            ],
        },
        {
            "niche": "Personal Finance",
            "slug": "moneymoves",
            "style": "editorial minimal",
            "voice": "clear educational",
            "risk": "low",
            "reasons": ["Evergreen demand", "High save/share potential", "Strong carousel performance"],
            "content_types": ["myth debunk", "framework carousel", "scenario breakdown"],
            "hook_styles": ["counterintuitive stat", "cost-of-delay", "step-by-step"],
            "audience_personas": ["early-career professional", "new parent", "freelancer"],
            "example_posts": [
                "The hidden 2% raise most people miss every year (and how to claim it)",
                "Emergency fund math for freelancers: 3 buckets that absorb bad months",
                "Index fund or debt payoff first? A fast decision tree",
            ],
            "example_captions": [
                "Budgeting is not about tracking every coffee. It is about protecting your cashflow from volatility.",
                "Try this 48-hour rule before any purchase over $150 and watch impulse spend drop.",
            ],
        },
        {
            "niche": "Career Growth",
            "slug": "careerlift",
            "style": "bold practical",
            "voice": "mentor direct",
            "risk": "low",
            "reasons": ["High repeat engagement", "Strong hook variety", "Good comment quality"],
            "content_types": ["script template", "promotion case study", "manager psychology"],
            "hook_styles": ["what-to-say", "mistake-to-avoid", "career leverage"],
            "audience_personas": ["mid-level IC", "new manager", "career switcher"],
            "example_posts": [
                "A 20-second update script that gets leadership attention without sounding pushy",
                "What hiring managers infer from your portfolio intro line",
                "How to ask for scope before title and get both",
            ],
            "example_captions": [
                "Promotion conversations are won before review season. Document outcomes, not effort.",
                "Swap vague impact claims for one measurable before-after line.",
            ],
        },
        {
            "niche": "Fitness Habits",
            "slug": "habitfit",
            "style": "energetic modern",
            "voice": "motivational concise",
            "risk": "medium",
            "reasons": ["Strong reel suitability", "Daily content cadence", "High short-form retention"],
            "content_types": ["habit stack", "form cue", "progression challenge"],
            "hook_styles": ["tiny change", "do-this-not-that", "7-day experiment"],
            "audience_personas": ["busy parent", "desk worker", "beginner lifter"],
            "example_posts": [
                "The 6-minute mobility reset for people who sit all day",
                "One dumbbell progression that fixes inconsistent workouts",
                "How to build a no-zero-days streak with 10-minute sessions",
            ],
            "example_captions": [
                "Consistency beats intensity. Start with a floor routine so you can win on low-energy days.",
                "Your workout plan is only good if it survives your busiest week.",
            ],
        },
        {
            "niche": "Healthy Recipes",
            "slug": "platebetter",
            "style": "bright lifestyle",
            "voice": "friendly practical",
            "risk": "low",
            "reasons": ["Visual-first content", "Strong save behavior", "Broad audience appeal"],
            "content_types": ["meal prep batch", "ingredient swap", "high-protein quick meal"],
            "hook_styles": ["30-minute promise", "fridge cleanout", "macro-friendly"],
            "audience_personas": ["time-constrained professional", "college student", "family meal planner"],
            "example_posts": [
                "5 high-protein lunches from one grocery bag",
                "The easiest sauce upgrade that makes meal prep feel new",
                "Budget pantry dinner with 35g protein in 20 minutes",
            ],
            "example_captions": [
                "Good nutrition gets easier when your defaults are prepped, not perfect.",
                "Use one base recipe, then rotate seasonings for variety without extra effort.",
            ],
        },
    )

    _HANDLE_SUFFIXES: tuple[str, ...] = (
        "playbook",
        "lab",
        "daily",
        "academy",
        "insider",
        "hq",
        "studio",
        "growth",
        "systems",
        "digest",
    )

    def generate(
        self,
        workspace_id: str,
        count: int = 10,
        min_confidence: float = 0.80,
        excluded_signatures: set[str] | None = None,
    ) -> list[dict]:
        floor = max(0.8, min(min_confidence, 0.99))
        start = max(floor, 0.95)
        step = (start - floor) / max(count - 1, 1)
        excluded = excluded_signatures or set()
        proposals: list[dict] = []
        idx = 0
        cursor = 0
        # Hard ceiling avoids infinite loops if exclusions are large.
        max_attempts = max(count * 20, 100)
        while len(proposals) < count and cursor < max_attempts:
            niche_idx = idx % len(self._NICHE_BLUEPRINTS)
            blueprint = self._NICHE_BLUEPRINTS[niche_idx]
            suffix = self._HANDLE_SUFFIXES[idx % len(self._HANDLE_SUFFIXES)]
            confidence = max(floor, round(start - (idx * step), 2))

            handle = f"@{blueprint['slug']}.{suffix}"
            proposal_signature = f"{str(blueprint['niche']).lower()}|{handle.lower()}"
            idx += 1
            cursor += 1
            if proposal_signature in excluded:
                continue

            proposals.append(
                {
                    "proposal_id": f"ap_{uuid4().hex[:10]}",
                    "workspace_id": workspace_id,
                    "proposal_signature": proposal_signature,
                    "suggested_handle": handle,
                    "primary_niche": str(blueprint["niche"]),
                    "content_style": str(blueprint["style"]),
                    "voice": str(blueprint["voice"]),
                    "publishing_mode": "manual_approval",
                    "confidence": confidence,
                    "risk_level": str(blueprint["risk"]),
                    "reasons": list(blueprint["reasons"]),
                    "cta_preferences": ["save this", "share with a friend"],
                    "banned_terms": ["guaranteed", "overnight", "get rich quick"],
                    "banned_topics": ["controversial", "deceptive claims"],
                    "preferred_formats": ["reel", "carousel"],
                    "content_types": [str(v) for v in blueprint["content_types"]],
                    "hook_styles": [str(v) for v in blueprint["hook_styles"]],
                    "audience_personas": [str(v) for v in blueprint["audience_personas"]],
                    "example_posts": [str(v) for v in blueprint["example_posts"]],
                    "example_captions": [str(v) for v in blueprint["example_captions"]],
                    "posts_per_niche": 2,
                }
            )
        return proposals
