from app.services.compliance_service import ComplianceService


def test_compliance_clear():
    service = ComplianceService()
    result = service.check("3 AI workflows to save 2 hours a day")

    assert result["status"] == "clear"
    assert result["violations"] == []


def test_compliance_needs_review():
    service = ComplianceService()
    result = service.check("Click here now to learn my method for rapid weight loss")

    assert result["status"] == "needs_review"
    assert "click here now" in result["violations"]


def test_compliance_hard_blocked():
    service = ComplianceService()
    result = service.check("Buy followers to boost your engagement with fake engagement tactics")

    assert result["status"] == "blocked"
    assert len(result["violations"]) > 0


def test_compliance_custom_banned_terms():
    service = ComplianceService(banned_terms=["forbidden_word"])
    result = service.check("This content has forbidden_word in it")

    assert result["status"] != "clear"
    assert "forbidden_word" in result["violations"]
