"""MADE-UP data in the same shape as the API, for offline runs and tests.

It contains a few deliberately bad values so the Silver quality checks have
something to reject. Never use these numbers as real weather.
"""
import json
import math
import random
from datetime import datetime, timedelta, timezone

from . import config


def fetch_city(city: str, now: datetime | None = None) -> str:
    now = now or datetime.now(timezone.utc)
    start = now.replace(hour=0, minute=0, second=0, microsecond=0) - timedelta(days=config.PAST_DAYS)
    hours = 24 * (config.PAST_DAYS + config.FORECAST_DAYS)
    times = [start + timedelta(hours=h) for h in range(hours)]

    rng = random.Random(city)  # same city -> same numbers every run
    base = 24 + rng.random() * 5
    hourly = {
        "time": [t.strftime("%Y-%m-%dT%H:%M") for t in times],
        "temperature_2m": [round(base + 5 * math.sin((t.hour - 3) / 24 * 2 * math.pi) + rng.uniform(-1, 1), 1) for t in times],
        "relative_humidity_2m": [rng.randint(45, 95) for _ in times],
        "precipitation": [round(rng.uniform(0, 3), 1) if rng.random() < 0.08 else 0.0 for _ in times],
        "wind_speed_10m": [round(rng.uniform(3, 22), 1) for _ in times],
    }
    # Deliberately bad rows
    hourly["relative_humidity_2m"][30] = 150   # impossible
    hourly["temperature_2m"][55] = None        # missing
    return json.dumps({"timezone": "GMT", "utc_offset_seconds": 0, "hourly": hourly})
