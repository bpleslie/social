from __future__ import annotations

import argparse
import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from app.db.runtime import agent_observability_repo


def _load_json(path: Path) -> dict[str, Any]:
    if not path.exists():
        return {}
    return json.loads(path.read_text())


def _build_markdown(summary: dict[str, Any], shadow: dict[str, Any], open_failures: int) -> str:
    lines = [
        "# Agent Ops Report",
        "",
        f"Generated: {summary.get('executed_at', '')}",
        "",
        "## Core Metrics",
        "",
        f"- task_success_rate: {summary.get('task_success_rate', 0.0):.3f}",
        f"- policy_violation_rate: {summary.get('policy_violation_rate', 0.0):.3f}",
        f"- p95_latency_ms: {summary.get('p95_latency_ms', 0.0):.1f}",
        f"- shadow_pass_rate: {shadow.get('pass_rate', 0.0):.3f}",
        f"- shadow_avg_tool_calls: {shadow.get('trajectory', {}).get('avg_tool_calls', 0.0):.2f}",
        f"- shadow_avg_retries: {shadow.get('trajectory', {}).get('avg_retries', 0.0):.2f}",
        f"- open_failure_queue: {open_failures}",
        "",
        "## Canary vs Control",
        "",
    ]
    variants = shadow.get("variants", {})
    for variant in ["control", "canary"]:
        stats = variants.get(variant, {"total": 0, "pass_rate": 0.0})
        lines.append(f"- {variant}: total={stats.get('total', 0)}, pass_rate={stats.get('pass_rate', 0.0):.3f}")
    return "\n".join(lines) + "\n"


def main() -> None:
    parser = argparse.ArgumentParser(description="Build markdown/json dashboard from gate + shadow-eval artifacts")
    parser.add_argument("--release-gate", required=True, help="Path to release gate JSON")
    parser.add_argument("--shadow-eval", required=True, help="Path to shadow eval JSON")
    parser.add_argument("--output-dir", required=True, help="Directory for output report")
    args = parser.parse_args()

    release_gate = _load_json(Path(args.release_gate))
    shadow = _load_json(Path(args.shadow_eval))
    open_failures = len(agent_observability_repo.list_failure_cases(limit=500, status="open"))

    report_summary = {
        "executed_at": datetime.now(timezone.utc).isoformat(),
        "task_success_rate": float(release_gate.get("baseline_summary", {}).get("task_success_rate", 0.0)),
        "policy_violation_rate": float(release_gate.get("baseline_summary", {}).get("policy_violation_rate", 0.0)),
        "p95_latency_ms": float(release_gate.get("baseline_summary", {}).get("p95_latency_ms", 0.0)),
        "shadow": shadow,
        "open_failure_queue": open_failures,
    }

    output_dir = Path(args.output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    json_path = output_dir / "agent-ops.json"
    md_path = output_dir / "agent-ops.md"

    json_path.write_text(json.dumps(report_summary, indent=2))
    md_path.write_text(_build_markdown(report_summary, shadow, open_failures))

    print(f"Agent ops JSON report: {json_path}")
    print(f"Agent ops Markdown report: {md_path}")


if __name__ == "__main__":
    main()
