from __future__ import annotations

from typing import Dict, Tuple


class ValidationService:
    def evaluate(
        self,
        metrics: Dict[str, float],
        baseline: Dict[str, float],
        hours_since_post: int,
    ) -> Tuple[float, str]:
        reach = max(float(metrics.get("reach", 0)), 1.0)
        starts = max(float(metrics.get("video_starts", 0)), 1.0)

        save_rate = float(metrics.get("saves", 0)) / reach
        share_rate = float(metrics.get("shares", 0)) / reach
        watch_through = float(metrics.get("video_completions", 0)) / starts

        comments = float(metrics.get("comments", 0))
        likes = float(metrics.get("likes", 0))
        comment_rate = comments / reach

        # Normalize each signal to a bounded [0, 1] scale for stable cross-account scoring.
        save_score = min(1.0, save_rate / 0.07)
        share_score = min(1.0, share_rate / 0.035)
        watch_score = min(1.0, watch_through)
        comment_quality = min(1.0, comment_rate / 0.02)

        avg_like_velocity = max(float(baseline.get("avg_like_velocity", 1.0)), 0.01)
        likes_per_hour = (likes / max(hours_since_post, 1)) / 160.0
        velocity_vs_baseline = likes_per_hour / avg_like_velocity
        like_velocity = min(1.0, velocity_vs_baseline)

        score = (
            0.30 * save_score
            + 0.25 * share_score
            + 0.20 * watch_score
            + 0.15 * comment_quality
            + 0.10 * like_velocity
        )

        p40 = float(baseline.get("p40", 0.4))
        p75 = float(baseline.get("p75", 0.7))

        if score >= p75:
            label = "winner"
        elif score < p40:
            label = "underperformer"
        else:
            label = "neutral"

        return score, label
