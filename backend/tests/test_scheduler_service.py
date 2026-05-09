from app.services.scheduler_service import SchedulerService


def test_scheduler_generates_two_daily_reel_slots():
    service = SchedulerService()
    schedule = service.recommend_slots(
        cadence_policy={"reels_per_day": 2, "carousels_per_3_days": 1},
        days=1,
    )

    reel_slots = [item for item in schedule if item["format"] == "reel"]
    assert len(reel_slots) == 2


def test_scheduler_includes_carousel_every_third_day():
    service = SchedulerService()
    schedule = service.recommend_slots(
        cadence_policy={"reels_per_day": 1, "carousels_per_3_days": 1},
        days=3,
    )

    carousel_slots = [item for item in schedule if item["format"] == "carousel"]
    assert len(carousel_slots) == 1
