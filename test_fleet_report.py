# test_fleet_report.py
import pytest

from fleet_report import fleet_summary

SAMPLE = [
    {"id": "VOS-4471", "odometer": 14900, "last_service_km": 0},
    {"id": "VOS-2210", "odometer": 48400, "last_service_km": 45000},
]

NO_READING = {"id": "VOS-7788", "odometer": 92000}


def test_summary_counts_due_cars():
    # Only VOS-4471 is nearly worn, so exactly one car is due.
    assert fleet_summary(SAMPLE)["due"] == 1


def test_average_wear_is_not_floored():
    # (99.33 + 22.67) / 2 = 61.0; the old whole-number division gave 0.
    assert fleet_summary(SAMPLE)["average_wear"] == pytest.approx(61.0, abs=0.01)


def test_summary_does_not_crash_without_a_reading():
    # A car with no "last_service_km" must not crash the report, must not count as due,
    # and must not distort the average wear of the cars that do have a reading.
    summary = fleet_summary(SAMPLE + [NO_READING])
    assert summary["count"] == 3
    assert summary["due"] == 1
    assert summary["average_wear"] == pytest.approx(61.0, abs=0.01)
