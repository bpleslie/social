from __future__ import annotations

from dataclasses import dataclass, field
from typing import Dict, List
from uuid import uuid4


@dataclass
class NichePlan:
    id: str
    account_id: str
    planning_date: str
    status: str
    recommended_niches: List[Dict[str, object]]
    approved_niches: List[str] = field(default_factory=list)


class InMemoryStore:
    def __init__(self) -> None:
        self.niche_plans: Dict[str, NichePlan] = {}

    def create_niche_plan(self, account_id: str, planning_date: str, max_niches: int) -> NichePlan:
        canonical = [
            "AI Tools & Productivity",
            "Personal Finance",
            "Fitness & Body Transformation",
            "Food & Recipes",
            "Travel Hacks",
            "Entrepreneurship & Side Hustles",
            "Beauty & Skincare",
            "Home Decor & Interior",
            "Pet Content",
            "Relationships & Psychology",
        ][:max_niches]
        recs = [
            {
                "name": name,
                "score": round(0.9 - i * 0.03, 2),
                "reasons": ["trend velocity", "historical fit", "safe content profile"],
            }
            for i, name in enumerate(canonical)
        ]
        plan = NichePlan(
            id=f"np_{uuid4().hex[:8]}",
            account_id=account_id,
            planning_date=planning_date,
            status="pending_approval",
            recommended_niches=recs,
        )
        self.niche_plans[plan.id] = plan
        return plan

    def approve_niche_plan(self, plan_id: str, approved_niches: List[str]) -> NichePlan:
        plan = self.niche_plans[plan_id]
        plan.status = "approved"
        plan.approved_niches = approved_niches
        return plan


store = InMemoryStore()
