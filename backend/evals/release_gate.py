from __future__ import annotations

import argparse
from dataclasses import asdict, dataclass
from datetime import datetime, timezone
import json
from pathlib import Path
import shlex
import subprocess
import time
from typing import Any


@dataclass
class CheckResult:
    name: str
    command: str
    passed: bool
    exit_code: int
    duration_seconds: float
    output: str


def summarize_results(results: list[CheckResult]) -> dict[str, Any]:
    total_checks = len(results)
    failed_checks = sum(1 for result in results if not result.passed)
    return {
        "passed": failed_checks == 0,
        "total_checks": total_checks,
        "failed_checks": failed_checks,
        "executed_at": datetime.now(timezone.utc).isoformat(),
    }


def build_markdown_report(*, summary: dict[str, Any], results: list[CheckResult]) -> str:
    lines = [
        "# Release Gate Report",
        "",
        f"- Executed at: `{summary['executed_at']}`",
        f"- Overall status: `{'PASS' if summary['passed'] else 'FAIL'}`",
        f"- Total checks: `{summary['total_checks']}`",
        f"- Failed checks: `{summary['failed_checks']}`",
        "",
        "| Check | Status | Exit | Duration (s) |",
        "|---|---|---:|---:|",
    ]

    for result in results:
        lines.append(
            "| "
            f"{result.name} | {'PASS' if result.passed else 'FAIL'} | {result.exit_code} | {result.duration_seconds:.2f} |"
        )

    lines.extend(["", "## Command Output", ""])
    for result in results:
        lines.extend(
            [
                f"### {result.name}",
                "",
                f"`{result.command}`",
                "",
                "```text",
                result.output.strip() or "(no output)",
                "```",
                "",
            ]
        )

    return "\n".join(lines)


def run_check(*, name: str, command: str, cwd: Path) -> CheckResult:
    start = time.perf_counter()
    completed = subprocess.run(  # noqa: S603,S607
        command,
        shell=True,
        cwd=str(cwd),
        capture_output=True,
        text=True,
    )
    duration = time.perf_counter() - start
    output = "\n".join(part for part in [completed.stdout, completed.stderr] if part)

    return CheckResult(
        name=name,
        command=command,
        passed=completed.returncode == 0,
        exit_code=completed.returncode,
        duration_seconds=duration,
        output=output,
    )


def run_release_gate(config_path: Path) -> tuple[dict[str, Any], list[CheckResult]]:
    cfg = json.loads(config_path.read_text())
    backend_root = Path(__file__).resolve().parents[1]

    results: list[CheckResult] = []
    for check in cfg.get("checks", []):
        name = str(check["name"])
        command = str(check["command"])
        cwd = backend_root / str(check.get("cwd", "."))
        result = run_check(name=name, command=command, cwd=cwd)
        results.append(result)

        if not result.passed and bool(check.get("stop_on_failure", True)):
            break

    summary = summarize_results(results)
    return summary, results


def _safe_timestamp(value: str) -> str:
    return value.replace(":", "-").replace("+", "_")


def write_reports(*, summary: dict[str, Any], results: list[CheckResult], output_dir: Path) -> tuple[Path, Path]:
    output_dir.mkdir(parents=True, exist_ok=True)

    payload = {
        "summary": summary,
        "results": [asdict(result) for result in results],
    }
    json_path = output_dir / "release-gate.json"
    json_path.write_text(json.dumps(payload, indent=2))

    markdown = build_markdown_report(summary=summary, results=results)
    md_path = output_dir / "release-gate.md"
    md_path.write_text(markdown)

    return json_path, md_path


def main() -> None:
    parser = argparse.ArgumentParser(description="Run local release quality gate")
    parser.add_argument("--config", required=True, help="Path to release gate config JSON")
    parser.add_argument(
        "--output-dir",
        required=False,
        default="evals/runs/reports/latest",
        help="Directory where gate reports are written",
    )
    args = parser.parse_args()

    config_path = Path(args.config)
    output_dir = Path(args.output_dir)

    summary, results = run_release_gate(config_path=config_path)
    json_path, md_path = write_reports(summary=summary, results=results, output_dir=output_dir)

    print(f"Release gate JSON report: {json_path}")
    print(f"Release gate Markdown report: {md_path}")
    print(json.dumps(summary, indent=2))

    if not summary["passed"]:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
