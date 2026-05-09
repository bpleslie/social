from app.services.validation_service import ValidationService


def test_compute_score_and_winner_label():
    service = ValidationService()

    score, label = service.evaluate(
        metrics={
            "reach": 10000,
            "saves": 700,
            "shares": 350,
            "video_starts": 8000,
            "video_completions": 3600,
            "likes": 2000,
            "comments": 260,
        },
        baseline={"p40": 0.45, "p75": 0.70, "avg_like_velocity": 1.0},
        hours_since_post=6,
    )

    assert score > 0.70
    assert label == "winner"


def test_underperformer_label():
    service = ValidationService()

    score, label = service.evaluate(
        metrics={
            "reach": 10000,
            "saves": 50,
            "shares": 20,
            "video_starts": 8000,
            "video_completions": 1200,
            "likes": 300,
            "comments": 20,
        },
        baseline={"p40": 0.45, "p75": 0.70, "avg_like_velocity": 1.0},
        hours_since_post=6,
    )

    assert score < 0.45
    assert label == "underperformer"
