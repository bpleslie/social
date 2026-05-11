from __future__ import annotations

import argparse
import json
from pathlib import Path

from app.db.runtime import agent_observability_repo


def main() -> None:
    parser = argparse.ArgumentParser(description="Export scored shadow-eval records to a JSONL dataset")
    parser.add_argument("--output", required=True, help="Output JSONL path")
    parser.add_argument("--limit", type=int, default=200, help="Max scored records to export")
    args = parser.parse_args()

    records = agent_observability_repo.list_shadow_eval_records(limit=max(1, args.limit), status="scored")

    output_path = Path(args.output)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    lines = []
    for row in records:
        lines.append(
            json.dumps(
                {
                    "case_id": f"shadow_{row['id']}",
                    "task_name": row["task_name"],
                    "trace_id": row["trace_id"],
                    "tags": row.get("tags", []),
                    "expected": row.get("expected_payload", {}),
                    "actual": row.get("output_payload", {}),
                    "meta": {
                        "route_variant": row.get("route_variant", "control"),
                        "tool_calls": row.get("tool_calls", 0),
                        "retries": row.get("retries", 0),
                        "latency_ms": row.get("latency_ms", 0.0),
                        "cost_usd": row.get("cost_usd", 0.0),
                    },
                }
            )
        )
    output_path.write_text("\n".join(lines) + ("\n" if lines else ""))

    print(f"Exported {len(lines)} scored shadow records to {output_path}")


if __name__ == "__main__":
    main()
