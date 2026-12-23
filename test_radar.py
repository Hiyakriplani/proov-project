# test_radar.py
import pytest

import radar


def test_mileage_and_age_carry_no_signal():
    # The obvious-looking columns do not separate broken-down cars from the rest.
    effects = radar.effect_sizes(radar.load_history())
    assert abs(effects["odometer_km"]) < 0.1
    assert abs(effects["age_years"]) < 0.1


def test_model_uses_only_columns_that_separate():
    model = radar.build_model(radar.load_history())
    assert set(model["features"]) == {"km_since_service", "avg_daily_km", "load_factor"}
    assert sum(f["weight"] for f in model["features"].values()) == pytest.approx(1.0)


def test_scores_stay_between_0_and_100():
    ranked = radar.rank_cars(radar.load_history())
    assert all(0 <= car["risk"] <= 100 for car in ranked)
    assert [c["risk"] for c in ranked] == sorted((c["risk"] for c in ranked), reverse=True)


def test_rule_verdict_comes_from_the_real_80_percent_rule():
    ranked = {car["id"]: car for car in radar.rank_cars(radar.load_history())}
    assert ranked["VOS-1822"]["rule_flags"] is True       # 93% worn
    assert ranked["VOS-1162"]["rule_flags"] is False      # 74% worn, but high risk
    assert ranked["VOS-1162"]["missed_by_rule"] is True


def test_riskiest_fifth_beats_the_fleet_average():
    hit, base = radar.top_fifth_hit_rate(radar.rank_cars(radar.load_history()))
    assert hit > 2 * base
