from __future__ import annotations

from typing import Sequence


BANNED_TERMS: tuple[str, ...] = (
    "guaranteed results",
    "100% success",
    "lose weight fast",
    "get rich quick",
    "limited time scam",
    "click here now",
    "buy followers",
    "fake engagement",
    "miracle cure",
    "doctor recommended",
)


class ComplianceService:
    """Light-touch policy check against banned terms and claim patterns."""

    def __init__(self, banned_terms: Sequence[str] | None = None) -> None:
        self._banned = [t.lower() for t in (banned_terms if banned_terms is not None else BANNED_TERMS)]

    def check(self, text: str) -> dict[str, object]:
        """
        Returns a dict with:
          - status: "clear" | "needs_review" | "blocked"
          - violations: list of matched terms
          - reason: human-readable summary
        """
        lower = text.lower()
        violations = [term for term in self._banned if term in lower]

        if not violations:
            return {"status": "clear", "violations": [], "reason": "No policy issues detected."}

        # Hard-block if any term is unambiguously disallowed (contains scam/fake/miracle/guarantee)
        hard_block_signals = ("scam", "fake", "miracle", "guaranteed results", "buy followers")
        if any(sig in v for v in violations for sig in hard_block_signals):
            return {
                "status": "blocked",
                "violations": violations,
                "reason": f"Hard-blocked: contains disallowed claims: {', '.join(violations)}",
            }

        return {
            "status": "needs_review",
            "violations": violations,
            "reason": f"Flagged for review: contains potentially problematic content: {', '.join(violations)}",
        }
