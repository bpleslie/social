from __future__ import annotations

import argparse
import json
from datetime import datetime, timezone
from pathlib import Path

from app.db.runtime import agent_observability_repo
from evals.shadow_pipeline import score_shadow_records


def main() -> None:
    parser = argparse.ArgumentParser(description="Score pending shadow-eval records from the app DB")
    parser.add_argument("--limit", type=int, default=200, help="Max pending records to score")
    parser.add_argument("--output", required=True, help="Path to JSON output report")
    args = parser.parse_args()

    records = agent_observability_repo.list_shadow_eval_records(limit=max(1, args.limit), status="pending")
    summary = score_shadow_records(records)
    summary["executed_at"] = datetime.now(timezone.utc).isoformat()

    for row in records:
        agent_observability_repo.mark_shadow_eval_status(shadow_id=str(row["id"]), status="scored")

    for failure in summary.get("failures", []):
        if failure.get("failure_type") != "score_failed":
            continue
        agent_observability_repo.enqueue_failure_case(
            source="shadow_eval",
            task_name=str(failure.get("task_name", "unknown")),
            trace_id=str(failure.get("trace_id", "unknown")),
            failure_type="score_failed",
            payload={"reasons": list(failure.get("reasons", [])), "shadow_id": str(failure.get("shadow_id", ""))},
        )

    output_path = Path(args.output)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(json.dumps(summary, indent=2))
    print(f"Shadow eval report: {output_path}")


if __name__ == "__main__":
    main()
