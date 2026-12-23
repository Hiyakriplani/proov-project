# Breakdown Radar - a second opinion for KM-Waechter

*A portfolio project built on a legacy fleet-maintenance service. Vossberg Mobility is a fictional company.*

## The problem
KM-Waechter flags a car for service once it has used 80% of its 15,000 km interval. That is a good,
simple rule, but it only looks at one number. Some cars wear out faster than the odometer suggests:
they are driven harder and carry heavier loads. The rule cannot see that, so those cars break down
while it still says "fine".

## What it does
Breakdown Radar learns from 120 labelled cars which factors really precede a breakdown, then scores
every car from 0 to 100 and puts it next to the 80% rule's verdict, on one web page.

- **Ranked list** of every car, with a risk bar, the rule's verdict and a "missed it" tag for high-risk
  cars the rule has not flagged yet.
- **What the data says:** the obvious suspects, total mileage and age, show no signal (effect size 0.01
  and 0.00). Distance since the last service (+1.06), average km per day (+0.63) and load (+0.53) do.
- **Try a car:** three sliders score a made-up car live, using the same model and the real rule code.

## Who it is for
Fleet and operations managers at rental, leasing and delivery companies, and the leasing and
insurance firms behind them. They already pay for breakdowns: tow-truck callouts, replacement cars,
cancelled bookings. The radar tells them which cars to pull in *before* the 80% rule would.

## What it is worth to them
On the 120 example cars (26 broke down):

| | Cars flagged | Breakdowns caught |
|---|---|---|
| 80% rule alone | 32 | 17 of 26 |
| Radar alone (risk 60+) | 26 | 16 of 26 |
| Rule **or** radar | 40 | 20 of 26 |

- Running both catches **3 more breakdowns** that the rule alone misses.
- The riskiest 20% of cars broke down **67%** of the time, against 22% across the whole fleet.
- The radar is a second opinion, not a replacement: it does not beat the rule on its own, and a
  fleet should keep both.

The value for a customer is one calculation: *(breakdowns avoided) x (what a breakdown costs them)*
minus the cost of the extra services. With 3 of 26 breakdowns avoided in this sample, a fleet only
needs a breakdown to cost more than a few extra services for this to pay back.

## Honest limits
- The score is learned from, and tested on, the same 120 cars. The numbers show the idea works; they
  are not a forecast. The next step is to hold back some cars and test on cars the model has not seen.
- It is a simple weighted score, not machine learning. That is deliberate: a fleet manager can read it.
- The 15,000 km interval and the 80% limit are untouched. The radar adds a view, it does not change
  what the service decides.

## Run it
```
python radar_app.py     # then open http://localhost:8000
python analyze.py       # the same ranking as text
python -m pytest        # 14 tests
python verify.py        # the acceptance check
```
No installs are needed: Python's standard library only. The engine is [`radar.py`](radar.py), the
page is [`radar.html`](radar.html), and the rules come from the repo's real
[`km_wachter.py`](km_wachter.py).
