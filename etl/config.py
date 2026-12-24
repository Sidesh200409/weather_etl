"""All settings in one place."""

API_URL = "https://api.open-meteo.com/v1/forecast"

CITIES = {
    "Chennai":   {"latitude": 13.0827, "longitude": 80.2707, "timezone": "Asia/Kolkata"},
    "Bengaluru": {"latitude": 12.9716, "longitude": 77.5946, "timezone": "Asia/Kolkata"},
    "Mumbai":    {"latitude": 19.0760, "longitude": 72.8777, "timezone": "Asia/Kolkata"},
    "Delhi":     {"latitude": 28.6139, "longitude": 77.2090, "timezone": "Asia/Kolkata"},
    "Kolkata":   {"latitude": 22.5726, "longitude": 88.3639, "timezone": "Asia/Kolkata"},
}

HOURLY_VARIABLES = [
    "temperature_2m",        # degrees C
    "relative_humidity_2m",  # %
    "precipitation",         # mm
    "wind_speed_10m",        # km/h
]

PAST_DAYS = 7
FORECAST_DAYS = 1

# Data-quality rules: values outside these ranges are rejected in Silver.
VALID_RANGES = {
    "temperature_2m": (-60, 60),
    "relative_humidity_2m": (0, 100),
    "precipitation": (0, 500),
    "wind_speed_10m": (0, 400),
}
