from __future__ import annotations

from datetime import datetime, timedelta, timezone
from typing import Dict, List


class SchedulerService:
    def recommend_slots(self, cadence_policy: Dict[str, int], days: int = 1) -> List[Dict[str, str]]:
        reels_per_day = max(0, cadence_policy.get("reels_per_day", 1))
        carousel_per_3_days = max(0, cadence_policy.get("carousels_per_3_days", 0))

        now = datetime.now(timezone.utc).replace(minute=0, second=0, microsecond=0)
        slots: List[Dict[str, str]] = []

        for day in range(days):
            base = now + timedelta(days=day)
            for reel_idx in range(reels_per_day):
                hour_offset = 10 + reel_idx * 6
                slots.append(
                    {
                        "format": "reel",
                        "scheduled_at": (base + timedelta(hours=hour_offset)).isoformat(),
                    }
                )

            if carousel_per_3_days > 0 and day % 3 == 2:
                slots.append(
                    {
                        "format": "carousel",
                        "scheduled_at": (base + timedelta(hours=15)).isoformat(),
                    }
                )

        return slots
