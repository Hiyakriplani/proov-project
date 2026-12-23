# analyze.py
# Summary: distance since the last service (effect +1.06), average km per day (+0.63) and load
# factor (+0.53) separate cars that broke down from the rest; total mileage (+0.01) and age (0.00) do not.
# So the risk score (0-100) is built from those three columns only, and it ranks cars the 80% rule has not flagged yet.
#
# Run:  python analyze.py      (prints every car, riskiest first)
# Uses the same engine as the web page (radar.py), so the two always agree.

import radar

history = radar.load_history()
model = radar.build_model(history)
ranked = radar.rank_cars(history, model)

print("Which columns separate the cars that broke down from the rest?")
for column, effect in model["effects"].items():
    if column in model["features"]:
        verdict = f"used, weight {model['features'][column]['weight']:.0%}"
    else:
        verdict = "ignored (no signal)"
    print(f"  {column:<17} {effect:+.2f}  {verdict}")

print(f"\n{'rank':<6}{'car':<10}{'risk':>6}{'wear%':>8}  {'80% rule':<10}{'later broke down'}")
for place, car in enumerate(ranked, start=1):
    rule = "flags it" if car["rule_flags"] else "fine"
    print(f"{place:<6}{car['id']:<10}{car['risk']:>6}{car['wear']:>8}  {rule:<10}{'yes' if car['broke_down'] else 'no'}")

hit, base = radar.top_fifth_hit_rate(ranked)
print(f"\nThe riskiest 20% of cars: {hit:.0%} broke down, versus {base:.0%} across the whole fleet.")
print(f"High-risk cars the 80% rule has not flagged yet: {sum(c['missed_by_rule'] for c in ranked)}")
