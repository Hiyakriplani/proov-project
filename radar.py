# radar.py
# Breakdown Radar: ranks cars by breakdown risk (0-100), learned from fleet_history.csv.
# It sits next to KM-Waechter's 80% rule and uses its real code (wear_percent, needs_service),
# so it can show the cars the rule still calls "fine" but the history says are about to fail.

import csv
from statistics import mean, variance

from km_wachter import SERVICE_INTERVAL_KM, needs_service, wear_percent

HISTORY_FILE = "fleet_history.csv"
CANDIDATES = ["odometer_km", "km_since_service", "avg_daily_km", "load_factor", "age_years"]
MIN_EFFECT = 0.3        # a column must separate the two groups by this many standard deviations
RISK_ALERT = 60         # risk score at or above this is "high risk"


def load_history(path: str = HISTORY_FILE) -> list[dict]:
    """Read the labelled cars; numeric columns become floats, broke_down becomes 0/1."""
    with open(path, newline="") as f:
        rows = list(csv.DictReader(f))
    for row in rows:
        for column in CANDIDATES:
            row[column] = float(row[column])
        row["broke_down"] = int(row["broke_down"])
    return rows


def effect_size(rows: list[dict], column: str) -> float:
    """How far apart the broke-down and fine groups are in this column, in standard deviations."""
    broke = [r[column] for r in rows if r["broke_down"] == 1]
    fine = [r[column] for r in rows if r["broke_down"] == 0]
    pooled = (((len(broke) - 1) * variance(broke) + (len(fine) - 1) * variance(fine))
              / (len(broke) + len(fine) - 2)) ** 0.5
    return (mean(broke) - mean(fine)) / pooled


def effect_sizes(rows: list[dict]) -> dict[str, float]:
    """Effect size of every candidate column."""
    return {column: effect_size(rows, column) for column in CANDIDATES}


def build_model(rows: list[dict]) -> dict:
    """Keep the columns that really separate the groups; weight them by how strongly."""
    effects = effect_sizes(rows)
    chosen = {c: d for c, d in effects.items() if d >= MIN_EFFECT}
    total = sum(chosen.values())
    features = {}
    for column, d in chosen.items():
        values = [r[column] for r in rows]
        features[column] = {"weight": d / total, "low": min(values), "high": max(values)}
    return {"effects": effects, "features": features}


def risk_score(model: dict, row: dict) -> float:
    """Weighted 0-100 score: each chosen column is scaled to 0-1 across the fleet."""
    score = 0.0
    for column, f in model["features"].items():
        scaled = (row[column] - f["low"]) / (f["high"] - f["low"])
        score += f["weight"] * min(max(scaled, 0.0), 1.0)
    return round(score * 100, 1)


def rank_cars(rows: list[dict], model: dict | None = None) -> list[dict]:
    """Every car with its wear, the 80% rule's verdict, and its risk score, riskiest first."""
    model = model or build_model(rows)
    ranked = []
    for row in rows:
        car = {"id": row["car_id"], "odometer": row["odometer_km"],
               "last_service_km": row["odometer_km"] - row["km_since_service"]}
        wear = wear_percent(row["km_since_service"], SERVICE_INTERVAL_KM)
        risk = risk_score(model, row)
        flagged = needs_service(car)
        ranked.append({
            "id": row["car_id"],
            "risk": risk,
            "wear": round(wear, 1),
            "rule_flags": flagged,
            "missed_by_rule": risk >= RISK_ALERT and not flagged,
            "broke_down": row["broke_down"],
            "odometer_km": row["odometer_km"],
            "km_since_service": row["km_since_service"],
            "avg_daily_km": row["avg_daily_km"],
            "load_factor": row["load_factor"],
            "age_years": row["age_years"],
        })
    ranked.sort(key=lambda c: c["risk"], reverse=True)
    return ranked


def top_fifth_hit_rate(ranked: list[dict]) -> tuple[float, float]:
    """Share of the riskiest 20% that really broke down, versus the whole fleet's share."""
    top = ranked[: len(ranked) // 5]
    return (sum(c["broke_down"] for c in top) / len(top),
            sum(c["broke_down"] for c in ranked) / len(ranked))


if __name__ == "__main__":
    history = load_history()
    model = build_model(history)
    print("What the data says (effect size; 0 = no signal, 1+ = strong):")
    for column, d in model["effects"].items():
        used = f"used, weight {model['features'][column]['weight']:.0%}" if column in model["features"] else "ignored"
        print(f"  {column:<17} {d:+.2f}  {used}")
    ranked = rank_cars(history, model)
    print(f"\n{'car':<10}{'risk':>6}{'wear%':>8}  80% rule                later broke down")
    for c in ranked[:10]:
        verdict = "flags it" if c["rule_flags"] else "says fine  <-- missed" if c["missed_by_rule"] else "says fine"
        print(f"{c['id']:<10}{c['risk']:>6}{c['wear']:>8}  {verdict:<24}{'yes' if c['broke_down'] else 'no'}")
    hit, base = top_fifth_hit_rate(ranked)
    print(f"\nRiskiest 20%: {hit:.0%} broke down, versus {base:.0%} across the whole fleet.")
    print(f"High-risk cars the 80% rule has not flagged yet: {sum(c['missed_by_rule'] for c in ranked)}")
