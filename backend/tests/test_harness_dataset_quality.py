from __future__ import annotations

import json
from pathlib import Path


DATASET_REQUIREMENTS = {
    "proposal_generation.sample.jsonl": {
        "min_cases": 20,
        "required_tags": {"easy", "edge-case", "policy-risk", "ambiguity"},
    },
    "proposal_review_decision.sample.jsonl": {
        "min_cases": 20,
        "required_tags": {"easy", "edge-case", "policy-risk", "ambiguity"},
    },
    "handle_availability_decision.sample.jsonl": {
        "min_cases": 20,
        "required_tags": {"easy", "edge-case", "rate-limit", "provider-fallback"},
    },
}


def _load_jsonl(path: Path) -> list[dict[str, object]]:
    rows: list[dict[str, object]] = []
    for line in path.read_text().splitlines():
        if line.strip():
            rows.append(json.loads(line))
    return rows


def test_phase1_datasets_meet_minimum_case_counts_and_tag_coverage() -> None:
    backend_root = Path(__file__).resolve().parents[1]
    datasets_root = backend_root / "evals" / "datasets"

    for filename, requirement in DATASET_REQUIREMENTS.items():
        dataset_path = datasets_root / filename
        rows = _load_jsonl(dataset_path)
        tags = {
            tag
            for row in rows
            for tag in row.get("tags", [])
            if isinstance(tag, str)
        }

        assert len(rows) >= int(requirement["min_cases"]), filename
        assert set(requirement["required_tags"]).issubset(tags), filename
