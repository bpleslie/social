from __future__ import annotations

from copy import deepcopy
from typing import Dict, List


class OptimizerService:
    def update_weights(self, rows: List[Dict[str, str]], current_weights: Dict[str, Dict[str, float]]) -> Dict[str, Dict[str, float]]:
        updated = deepcopy(current_weights)

        for row in rows:
            delta = self._delta_for_label(row["label"])
            self._bump(updated["niches"], row["niche"], delta)
            self._bump(updated["formats"], row["format"], delta)
            self._bump(updated["hook_styles"], row["hook_style"], delta)

        return updated

    @staticmethod
    def _delta_for_label(label: str) -> float:
        if label == "winner":
            return 0.08
        if label == "underperformer":
            return -0.08
        return 0.0

    @staticmethod
    def _bump(bucket: Dict[str, float], key: str, delta: float) -> None:
        bucket[key] = max(0.5, min(1.5, bucket.get(key, 1.0) + delta))
