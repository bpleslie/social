from app.services.optimizer_service import OptimizerService


def test_optimizer_promotes_winners_and_penalizes_underperformers():
    service = OptimizerService()
    current = {
        "niches": {"AI Tools & Productivity": 1.0, "Personal Finance": 1.0},
        "formats": {"reel": 1.0, "carousel": 1.0},
        "hook_styles": {"list": 1.0, "question": 1.0},
    }

    rows = [
        {"niche": "AI Tools & Productivity", "format": "reel", "hook_style": "list", "label": "winner"},
        {"niche": "AI Tools & Productivity", "format": "reel", "hook_style": "list", "label": "winner"},
        {"niche": "Personal Finance", "format": "carousel", "hook_style": "question", "label": "underperformer"},
    ]

    updated = service.update_weights(rows, current)

    assert updated["niches"]["AI Tools & Productivity"] > 1.0
    assert updated["niches"]["Personal Finance"] < 1.0
    assert updated["formats"]["reel"] > updated["formats"]["carousel"]
