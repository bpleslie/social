from __future__ import annotations

import argparse
import json
from pathlib import Path

from app.db.runtime import agent_observability_repo


def main() -> None:
    parser = argparse.ArgumentParser(description="Promote open failure cases into curated dataset queue")
    parser.add_argument("--output", required=True, help="Path to JSONL curation queue output")
    parser.add_argument("--limit", type=int, default=100, help="Max open failures to promote")
    args = parser.parse_args()

    failures = agent_observability_repo.list_failure_cases(limit=max(1, args.limit), status="open")

    output_path = Path(args.output)
    output_path.parent.mkdir(parents=True, exist_ok=True)

    lines: list[str] = []
    for failure in failures:
        lines.append(
            json.dumps(
                {
                    "failure_id": failure["id"],
                    "source": failure["source"],
                    "task_name": failure["task_name"],
                    "trace_id": failure["trace_id"],
                    "failure_type": failure["failure_type"],
                    "payload": failure["payload"],
                }
            )
        )
        agent_observability_repo.mark_failure_case_status(failure_id=str(failure["id"]), status="promoted")

    output_path.write_text("\n".join(lines) + ("\n" if lines else ""))
    print(f"Promoted {len(lines)} failure cases to {output_path}")


if __name__ == "__main__":
    main()
