# test_km_wachter.py
import pytest

from km_wachter import check_fleet, needs_service, wear_percent


def test_almost_due_car_is_flagged():
    # A car at 14,900 of its 15,000 km window is about 99% worn and MUST be flagged.
    assert needs_service({"id": "VOS-4471", "odometer": 14900, "last_service_km": 0}) is True


def test_missing_reading_is_not_treated_as_zero():
    # A car with NO last-service reading must not be treated as fully worn.
    assert needs_service({"id": "VOS-7788", "odometer": 92000}) is False


def test_wear_percent_is_not_floored():
    assert wear_percent(14900, 15000) == pytest.approx(99.33, abs=0.01)
    assert wear_percent(7500, 15000) == pytest.approx(50.0)
    assert wear_percent(0, 15000) == 0


def test_warning_starts_exactly_at_80_percent():
    # 12,000 km is exactly 80% of 15,000 km.
    assert needs_service({"id": "A", "odometer": 12000, "last_service_km": 0}) is True
    assert needs_service({"id": "B", "odometer": 11999, "last_service_km": 0}) is False


def test_recently_serviced_car_is_not_flagged():
    assert needs_service({"id": "VOS-2210", "odometer": 48400, "last_service_km": 45000}) is False


def test_check_fleet_returns_only_flagged_ids():
    fleet = [
        {"id": "VOS-4471", "odometer": 14900, "last_service_km": 0},
        {"id": "VOS-2210", "odometer": 48400, "last_service_km": 45000},
        {"id": "VOS-7788", "odometer": 92000},
    ]
    assert check_fleet(fleet) == ["VOS-4471"]
