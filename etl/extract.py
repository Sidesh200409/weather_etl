"""EXTRACT: get raw JSON from Open-Meteo. No cleaning happens here."""
import logging
import time

import requests

from . import config

log = logging.getLogger(__name__)


def fetch_city(city: str, retries: int = 3) -> str:
    """Return the response body for one city, exactly as the API sent it."""
    place = config.CITIES[city]
    params = {
        "latitude": place["latitude"],
        "longitude": place["longitude"],
        "hourly": ",".join(config.HOURLY_VARIABLES),
        "past_days": config.PAST_DAYS,
        "forecast_days": config.FORECAST_DAYS,
        "timezone": "GMT",  # store UTC, convert to local time in Silver
    }
    for attempt in range(1, retries + 1):
        try:
            response = requests.get(config.API_URL, params=params, timeout=30)
            response.raise_for_status()
            return response.text
        except requests.RequestException as error:
            status = getattr(error.response, "status_code", None)
            # A 4xx (except 429 "too many requests") will not fix itself.
            permanent = status is not None and 400 <= status < 500 and status != 429
            if permanent or attempt == retries:
                raise
            wait = 2 ** attempt  # exponential backoff: 2s, 4s, ...
            log.warning("%s: attempt %d failed (%s); retrying in %ds", city, attempt, error, wait)
            time.sleep(wait)
