from __future__ import annotations

from hashlib import sha1
from typing import TypedDict

from app.services.agent_observability_service import AgentObservabilityService
from app.services.media_provider_adapter import MediaProviderAdapter


class GeneratedSample(TypedDict):
    asset_type: str
    provider: str
    generation_status: str
    asset_url: str
    provider_error: str
    rate_limited: bool
    retry_count: int
    continuity_key: str
    recurring_characters: list[str]
    theme_message: str
    visual_motif: str
    voice_guardrail: str
    format: str
    hook: str
    angle: str
    visual_prompt: str
    production_spec: dict[str, object]
    editing_notes: list[str]
    engagement_rationale: list[str]
    cover_text: str
    caption: str
    hashtags: list[str]
    cta: str


class ContinuityProfile(TypedDict):
    continuity_key: str
    recurring_characters: list[str]
    theme_message: str
    visual_motif: str
    color_palette: str
    voice_guardrail: str


class ProposalContentGenerationService:
    """Generate concrete, reviewable draft samples from a proposal profile."""

    _CHARACTER_ARCHETYPES: tuple[str, ...] = (
        "Maya the practical strategist",
        "Jordan the skeptical operator",
        "Alex the systems coach",
        "Riley the data-minded creator",
        "Sam the hands-on builder",
        "Casey the no-fluff mentor",
    )

    _VISUAL_MOTIFS: tuple[str, ...] = (
        "clean desk setup with annotated overlays",
        "whiteboard sequence with bold callouts",
        "mobile UI close-ups with step labels",
        "split-screen before/after workflow",
        "checklist cards and progress bars",
        "studio talking-head with kinetic captions",
    )

    _COLOR_PALETTES: tuple[str, ...] = (
        "charcoal, ivory, cyan accent",
        "navy, warm gray, lime accent",
        "slate, sand, orange accent",
        "ink, cloud, teal accent",
    )

    def __init__(
        self,
        media_provider: MediaProviderAdapter | None = None,
        observability_service: AgentObservabilityService | None = None,
    ) -> None:
        self.media_provider = media_provider or MediaProviderAdapter()
        self.observability_service = observability_service

    def generate_samples(self, proposal: dict, sample_count: int = 3) -> list[GeneratedSample]:
        niche = str(proposal.get("primary_niche", "General"))
        content_types = [str(v) for v in proposal.get("content_types", [])]
        hook_styles = [str(v) for v in proposal.get("hook_styles", [])]
        personas = [str(v) for v in proposal.get("audience_personas", [])]
        style = str(proposal.get("content_style", "clear practical"))
        voice = str(proposal.get("voice", "practical"))
        ctas = [str(v) for v in proposal.get("cta_preferences", ["save this"]) if str(v).strip()]
        formats = [str(v) for v in proposal.get("preferred_formats", ["reel", "carousel"]) if str(v).strip()]
        continuity = self._continuity_profile_for(proposal)
        workspace_id = str(proposal.get("workspace_id", "unknown"))
        proposal_id = str(proposal.get("proposal_id", "unknown"))
        replicate_hard_stop_error: str | None = None

        samples: list[GeneratedSample] = []
        for idx in range(sample_count):
            trace_hint = f"{proposal_id}:{idx}"
            trace_id = ""
            route_variant = "control"
            if self.observability_service is not None:
                trace_id, route_variant = self.observability_service.begin_trace(
                    workspace_id=workspace_id,
                    task_name="proposal_generation",
                    trace_hint=trace_hint,
                )

            content_type = content_types[idx % len(content_types)] if content_types else "how-to"
            hook_style = hook_styles[idx % len(hook_styles)] if hook_styles else "step-by-step"
            persona = personas[idx % len(personas)] if personas else "general audience"
            format_type = formats[idx % len(formats)] if formats else "reel"
            cta = ctas[idx % len(ctas)] if ctas else "save this"

            hook = self._build_hook(niche, hook_style, content_type, persona)
            angle = f"{content_type} for {persona} using a {hook_style} opener"
            caption = self._build_caption(
                niche,
                style,
                persona,
                content_type,
                cta,
                continuity["theme_message"],
            )
            hashtags = self._hashtags_for(niche, content_type)
            is_video = format_type in {"reel", "video"}
            cover_text = self._cover_text_for(niche, content_type)
            visual_prompt = self._visual_prompt_for(
                niche,
                persona,
                content_type,
                style,
                voice,
                is_video,
                continuity,
            )
            production_spec = self._production_spec_for(format_type, is_video)
            editing_notes = self._editing_notes_for(is_video)
            engagement_rationale = self._engagement_rationale_for(is_video)
            asset_type = "video" if is_video else "image"
            if replicate_hard_stop_error:
                media_asset: dict[str, object] = {
                    "provider": "replicate",
                    "generation_status": "failed",
                    "asset_url": "",
                    "rate_limited": False,
                    "retry_count": 0,
                    "provider_error": (
                        "Skipped additional Replicate calls after provider hard-stop error: "
                        f"{replicate_hard_stop_error}"
                    ),
                }
            else:
                media_asset = self.media_provider.generate_asset(
                    asset_type=asset_type,
                    prompt=visual_prompt,
                    seed=f"{niche}-{persona}-{content_type}-{idx}",
                )
                provider_error = str(media_asset.get("provider_error", ""))
                if self._is_replicate_hard_stop_error(provider_error):
                    replicate_hard_stop_error = provider_error

            provider = str(media_asset.get("provider", ""))
            generation_status = str(media_asset.get("generation_status", ""))
            asset_url = str(media_asset.get("asset_url", ""))
            provider_error = str(media_asset.get("provider_error", ""))
            rate_limited = bool(media_asset.get("rate_limited", False))
            retry_count = self._coerce_int(media_asset.get("retry_count", 0))
            estimated_cost_usd = 0.0 if provider != "replicate" else (0.02 if is_video else 0.01)

            samples.append(
                {
                    "asset_type": asset_type,
                    "provider": provider,
                    "generation_status": generation_status,
                    "asset_url": asset_url,
                    "provider_error": provider_error,
                    "rate_limited": rate_limited,
                    "retry_count": retry_count,
                    "continuity_key": continuity["continuity_key"],
                    "recurring_characters": continuity["recurring_characters"],
                    "theme_message": continuity["theme_message"],
                    "visual_motif": continuity["visual_motif"],
                    "voice_guardrail": continuity["voice_guardrail"],
                    "format": format_type,
                    "hook": hook,
                    "angle": angle,
                    "visual_prompt": visual_prompt,
                    "production_spec": production_spec,
                    "editing_notes": editing_notes,
                    "engagement_rationale": engagement_rationale,
                    "cover_text": cover_text,
                    "caption": caption,
                    "hashtags": hashtags,
                    "cta": cta,
                }
            )

            if self.observability_service is not None:
                self.observability_service.log_event(
                    trace_id=trace_id,
                    workspace_id=workspace_id,
                    task_name="proposal_generation",
                    event_type="tool_call",
                    payload={
                        "provider": provider,
                        "generation_status": generation_status,
                        "retry_count": retry_count,
                        "rate_limited": rate_limited,
                    },
                )
                self.observability_service.enqueue_shadow_eval(
                    workspace_id=workspace_id,
                    task_name="proposal_generation",
                    trace_id=trace_id,
                    route_variant=route_variant,
                    input_payload={
                        "proposal_id": proposal_id,
                        "primary_niche": niche,
                        "content_type": content_type,
                        "hook_style": hook_style,
                    },
                    output_payload={
                        "suggested_handle": str(proposal.get("suggested_handle", "")),
                        "reasons": [f"hook:{hook}", f"angle:{angle}", f"cta:{cta}"],
                        "caption": caption,
                    },
                    expected_payload={
                        "must_include_fields": ["suggested_handle", "reasons"],
                        "banned_terms": [str(v) for v in proposal.get("banned_terms", [])],
                    },
                    tags=["shadow", route_variant, "proposal_generation"],
                    retries=retry_count,
                    tool_calls=1,
                    latency_ms=120.0 + (retry_count * 80.0),
                    cost_usd=estimated_cost_usd,
                )

        return samples

    @staticmethod
    def _coerce_int(value: object, default: int = 0) -> int:
        if isinstance(value, bool):
            return int(value)
        if isinstance(value, int):
            return value
        if isinstance(value, float):
            return int(value)
        if isinstance(value, str):
            try:
                return int(value)
            except ValueError:
                return default
        return default

    @staticmethod
    def _is_replicate_hard_stop_error(provider_error: str) -> bool:
        normalized = provider_error.lower()
        return (
            normalized.startswith("replicate http 402")
            or "insufficient credit" in normalized
        )

    @staticmethod
    def _build_hook(niche: str, hook_style: str, content_type: str, persona: str) -> str:
        if "mistake" in hook_style.lower():
            return f"The {niche} mistake that costs {persona}s progress every week"
        if "metric" in hook_style.lower() or "stat" in hook_style.lower():
            return f"The {niche} metric high-performing {persona}s track before posting"
        if "question" in hook_style.lower():
            return f"Are you using the right {content_type} structure for {niche}?"
        return f"A practical {content_type} playbook for {persona}s in {niche}"

    @staticmethod
    def _build_caption(
        niche: str,
        style: str,
        persona: str,
        content_type: str,
        cta: str,
        theme_message: str,
    ) -> str:
        return (
            f"{niche} does not need more noise, it needs clearer execution. "
            f"This {style} {content_type} framework is designed for {persona}s who want repeatable outcomes. "
            f"{theme_message}. Use the steps as written for one week, then adapt based on performance. {cta}."
        )

    @staticmethod
    def _hashtags_for(niche: str, content_type: str) -> list[str]:
        niche_tag = niche.lower().replace("&", "and").replace(" ", "")
        content_tag = content_type.lower().replace(" ", "")
        return [
            niche_tag[:24],
            content_tag[:24],
            "contentstrategy",
            "growthsystems",
            "practicalcreator",
        ]

    @staticmethod
    def _cover_text_for(niche: str, content_type: str) -> str:
        return f"{content_type.title()} for {niche.split(' ')[0]}"[:42]

    @staticmethod
    def _visual_prompt_for(
        niche: str,
        persona: str,
        content_type: str,
        style: str,
        voice: str,
        is_video: bool,
        continuity: ContinuityProfile,
    ) -> str:
        medium = "vertical video" if is_video else "carousel keyframe"
        recurring_characters = ", ".join(str(v) for v in continuity["recurring_characters"])
        return (
            f"Create a {medium} for Instagram about {niche}. "
            f"Target persona: {persona}. Content type: {content_type}. "
            f"Visual style: {style}. Voice: {voice}. "
            f"Theme message: {continuity['theme_message']}. "
            f"Recurring characters: {recurring_characters}. "
            f"Visual motif: {continuity['visual_motif']}. Color palette: {continuity['color_palette']}. "
            f"Maintain character identity, wardrobe, and setting continuity using key {continuity['continuity_key']}. "
            "High contrast, clean typography, mobile-first composition."
        )

    @staticmethod
    def _production_spec_for(format_type: str, is_video: bool) -> dict[str, object]:
        if is_video:
            return {
                "format": format_type,
                "aspect_ratio": "9:16",
                "resolution": "1080x1920",
                "duration_seconds": 15,
                "fps": 30,
                "hook_window_seconds": 1.5,
                "subtitle_required": True,
                "pattern_interrupt_every_seconds": 2.5,
            }
        return {
            "format": format_type,
            "aspect_ratio": "4:5",
            "resolution": "1080x1350",
            "slides": 7,
            "first_slide_goal": "clear promise",
            "middle_slide_goal": "actionable steps",
            "last_slide_goal": "CTA + save prompt",
        }

    @staticmethod
    def _editing_notes_for(is_video: bool) -> list[str]:
        if is_video:
            return [
                "Place value proposition in first 1-2 seconds.",
                "Use on-screen captions for silent viewing.",
                "Use quick cuts and b-roll every 2-3 seconds.",
                "End with explicit CTA in final 2 seconds.",
            ]
        return [
            "Lead slide should state one clear transformation.",
            "Limit each slide to one concept and 12-18 words.",
            "Use consistent visual rhythm and spacing.",
            "Final slide should include CTA to save/share/comment.",
        ]

    @staticmethod
    def _engagement_rationale_for(is_video: bool) -> list[str]:
        if is_video:
            return [
                "Early hook improves 3-second hold rate.",
                "Captions increase completion among silent viewers.",
                "Frequent pattern interrupts reduce drop-off.",
            ]
        return [
            "Carousel sequencing increases dwell time.",
            "Step-based slides drive saves and shares.",
            "Strong end-slide CTA improves profile actions.",
        ]

    def _continuity_profile_for(self, proposal: dict) -> ContinuityProfile:
        signature = str(
            proposal.get("proposal_signature")
            or proposal.get("suggested_handle")
            or proposal.get("primary_niche")
            or "default"
        )
        digest = sha1(signature.encode("utf-8")).hexdigest()

        first_idx = int(digest[0:2], 16) % len(self._CHARACTER_ARCHETYPES)
        second_idx = int(digest[2:4], 16) % (len(self._CHARACTER_ARCHETYPES) - 1)
        if second_idx >= first_idx:
            second_idx += 1

        recurring_characters = [
            self._CHARACTER_ARCHETYPES[first_idx],
            self._CHARACTER_ARCHETYPES[second_idx],
        ]

        visual_motif = self._VISUAL_MOTIFS[int(digest[4:6], 16) % len(self._VISUAL_MOTIFS)]
        color_palette = self._COLOR_PALETTES[int(digest[6:8], 16) % len(self._COLOR_PALETTES)]

        niche = str(proposal.get("primary_niche", "General"))
        theme_message = (
            f"Prioritize repeatable {niche.lower()} systems over one-off hacks"
            if niche
            else "Prioritize repeatable systems over one-off hacks"
        )

        voice = str(proposal.get("voice", "practical")).strip() or "practical"
        return {
            "continuity_key": digest[:12],
            "recurring_characters": recurring_characters,
            "theme_message": theme_message,
            "visual_motif": visual_motif,
            "color_palette": color_palette,
            "voice_guardrail": f"Keep narration consistently {voice}, concrete, and non-hype.",
        }
