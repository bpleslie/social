from __future__ import annotations

from evals.release_gate import CheckResult, build_markdown_report, summarize_results


def test_summarize_results_fails_when_any_check_fails() -> None:
    results = [
        CheckResult(name="harness-run", command="cmd1", passed=True, exit_code=0, duration_seconds=1.2, output="ok"),
        CheckResult(name="harness-compare", command="cmd2", passed=False, exit_code=1, duration_seconds=0.8, output="fail"),
    ]

    summary = summarize_results(results)

    assert summary["passed"] is False
    assert summary["total_checks"] == 2
    assert summary["failed_checks"] == 1


def test_build_markdown_report_contains_gate_table_and_status() -> None:
    results = [
        CheckResult(name="tests", command="pytest -q", passed=True, exit_code=0, duration_seconds=2.5, output="ok")
    ]
    summary = summarize_results(results)

    report = build_markdown_report(summary=summary, results=results)

    assert "# Release Gate Report" in report
    assert "| Check | Status | Exit | Duration (s) |" in report
    assert "tests" in report
    assert "PASS" in report
