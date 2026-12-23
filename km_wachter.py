# km_wachter.py
# KM-Waechter decides when a Vossberg Mobility car needs a service.
# Written in 2013. Modernized afterwards.

SERVICE_INTERVAL_KM = 15000
WARN_AT_PERCENT = 80


def wear_percent(km_since_service: float, interval: float) -> float:
    """Return how much of the service interval is used up, in percent."""
    ratio = km_since_service / interval    # fraction of the service interval used up
    return ratio * 100


def needs_service(car: dict) -> bool:
    """Return True when the car has reached the warning threshold since its last service."""
    last = car.get("last_service_km")
    if last is None:                       # no reading: wear is unknown, do not flag
        return False
    km_since = car["odometer"] - last
    pct = wear_percent(km_since, SERVICE_INTERVAL_KM)
    return pct >= WARN_AT_PERCENT


def check_fleet(fleet: list[dict]) -> list[str]:
    """Print and return the ids of all cars that need service."""
    flagged = []
    for car in fleet:
        if needs_service(car):
            flagged.append(car["id"])
            print(f"SERVICE DUE: {car['id']}")
    return flagged
