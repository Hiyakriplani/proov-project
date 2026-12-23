# radar_app.py
# Serves the Breakdown Radar page on your own computer:   python radar_app.py
# Then open http://localhost:8000  (no installs needed: standard library only).

import json
import sys
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse

import radar
from km_wachter import SERVICE_INTERVAL_KM, WARN_AT_PERCENT, needs_service, wear_percent

HERE = Path(__file__).parent
HISTORY = radar.load_history(HERE / radar.HISTORY_FILE)
MODEL = radar.build_model(HISTORY)
RANKED = radar.rank_cars(HISTORY, MODEL)


def radar_payload() -> dict:
    """Everything the page needs: the ranked cars, what the data says, and the headline numbers."""
    hit, base = radar.top_fifth_hit_rate(RANKED)
    flagged = [c for c in RANKED if c["rule_flags"]]
    return {
        "cars": RANKED,
        "effects": MODEL["effects"],
        "used": {c: f["weight"] for c, f in MODEL["features"].items()},
        "min_effect": radar.MIN_EFFECT,
        "risk_alert": radar.RISK_ALERT,
        "top_fifth_hit": hit,
        "base_rate": base,
        "missed": sum(c["missed_by_rule"] for c in RANKED),
        "rule": {"interval_km": SERVICE_INTERVAL_KM, "warn_at_percent": WARN_AT_PERCENT,
                 "flagged": len(flagged), "flagged_broke": sum(c["broke_down"] for c in flagged)},
    }


def what_if(query: dict) -> dict:
    """Score one made-up car with the same model and the real 80% rule."""
    row = {
        "km_since_service": float(query["km_since_service"][0]),
        "avg_daily_km": float(query["avg_daily_km"][0]),
        "load_factor": float(query["load_factor"][0]),
        "odometer_km": 50000.0,
        "age_years": 5.0,
    }
    car = {"id": "what-if", "odometer": 50000, "last_service_km": 50000 - row["km_since_service"]}
    return {
        "risk": radar.risk_score(MODEL, row),
        "wear": round(wear_percent(row["km_since_service"], SERVICE_INTERVAL_KM), 1),
        "rule_flags": needs_service(car),
    }


class Handler(BaseHTTPRequestHandler):
    def _send(self, body: bytes, content_type: str, status: int = 200) -> None:
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self) -> None:
        url = urlparse(self.path)
        if url.path == "/":
            self._send((HERE / "radar.html").read_bytes(), "text/html; charset=utf-8")
        elif url.path == "/api/radar":
            self._send(json.dumps(radar_payload()).encode(), "application/json")
        elif url.path == "/api/whatif":
            try:
                self._send(json.dumps(what_if(parse_qs(url.query))).encode(), "application/json")
            except (KeyError, ValueError):
                self._send(b'{"error": "need km_since_service, avg_daily_km, load_factor"}',
                           "application/json", 400)
        else:
            self._send(b"Not found", "text/plain", 404)

    def log_message(self, format: str, *args) -> None:
        pass                                    # keep the console quiet


if __name__ == "__main__":
    port = int(sys.argv[1]) if len(sys.argv) > 1 else 8000
    print(f"Breakdown Radar running: open http://localhost:{port}   (Ctrl+C to stop)")
    HTTPServer(("127.0.0.1", port), Handler).serve_forever()
