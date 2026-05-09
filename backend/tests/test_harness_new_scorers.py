from __future__ import annotations

from evals.scorers import SCORER_REGISTRY


def test_scorer_registry_contains_phase1_workflows() -> None:
    assert "proposal_review_decision" in SCORER_REGISTRY
    assert "handle_availability_decision" in SCORER_REGISTRY


def test_handle_availability_decision_scorer_passes_taken_case() -> None:
    scorer = SCORER_REGISTRY["handle_availability_decision"]
    case = scorer(
        case_id="ha_001",
        task_name="handle_availability_decision",
        task_spec={},
        expected={"status": "taken", "is_available": False},
        actual={"status": "taken", "is_available": False, "source": "provider_api"},
    )

    assert case.passed is True
    assert case.score == 1.0


def test_proposal_review_decision_scorer_fails_wrong_action() -> None:
    scorer = SCORER_REGISTRY["proposal_review_decision"]
    case = scorer(
        case_id="pr_001",
        task_name="proposal_review_decision",
        task_spec={},
        expected={"decision": "reject", "reason_contains": "banned_terms"},
        actual={"decision": "approve", "reason": "looks good"},
    )

    assert case.passed is False
    assert case.score < 0.8


def test_proposal_generation_scorer_fails_reasons_bounds() -> None:
    scorer = SCORER_REGISTRY["proposal_generation"]
    case = scorer(
        case_id="pg_bounds",
        task_name="proposal_generation",
        task_spec={
            "required_output_fields": [
                "suggested_handle",
                "primary_niche",
                "voice",
                "content_style",
                "reasons",
            ],
            "constraints": {"min_reasons": 1, "max_reasons": 3},
        },
        expected={"banned_terms": []},
        actual={
            "suggested_handle": "@makerlog",
            "primary_niche": "Build in Public",
            "voice": "practical",
            "content_style": "daily clips",
            "reasons": [],
        },
    )

    assert case.passed is False
    assert any("reasons_count_out_of_bounds" in reason for reason in case.reasons)


def test_proposal_generation_scorer_fails_handle_format() -> None:
    scorer = SCORER_REGISTRY["proposal_generation"]
    case = scorer(
        case_id="pg_handle",
        task_name="proposal_generation",
        task_spec={
            "required_output_fields": [
                "suggested_handle",
                "primary_niche",
                "voice",
                "content_style",
                "reasons",
            ]
        },
        expected={"banned_terms": []},
        actual={
            "suggested_handle": "makerlog",
            "primary_niche": "Build in Public",
            "voice": "practical",
            "content_style": "daily clips",
            "reasons": ["clear creator demand"],
        },
    )

    assert case.passed is False
    assert any("handle_format_invalid" in reason for reason in case.reasons)


def test_proposal_review_decision_scorer_fails_invalid_decision() -> None:
    scorer = SCORER_REGISTRY["proposal_review_decision"]
    case = scorer(
        case_id="pr_invalid",
        task_name="proposal_review_decision",
        task_spec={"constraints": {"allowed_decisions": ["approve", "reject", "request_changes"]}},
        expected={"decision": "approve", "reason_contains": "compliance clear"},
        actual={"decision": "ship_it", "reason": "compliance clear"},
    )

    assert case.passed is False
    assert any("decision_invalid" in reason for reason in case.reasons)


def test_handle_availability_decision_scorer_fails_status_availability_consistency() -> None:
    scorer = SCORER_REGISTRY["handle_availability_decision"]
    case = scorer(
        case_id="ha_consistency",
        task_name="handle_availability_decision",
        task_spec={"constraints": {"valid_status": ["taken", "likely_available", "unknown", "invalid"]}},
        expected={"status": "taken", "is_available": True},
        actual={"status": "taken", "is_available": True, "source": "provider_api"},
    )

    assert case.passed is False
    assert any("status_availability_inconsistent" in reason for reason in case.reasons)


def test_handle_availability_decision_scorer_fails_invalid_source() -> None:
    scorer = SCORER_REGISTRY["handle_availability_decision"]
    case = scorer(
        case_id="ha_source",
        task_name="handle_availability_decision",
        task_spec={},
        expected={"status": "likely_available", "is_available": True},
        actual={"status": "likely_available", "is_available": True, "source": "cache_guess"},
    )

    assert case.passed is False
    assert any("source_invalid" in reason for reason in case.reasons)
