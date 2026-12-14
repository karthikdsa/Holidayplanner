from datetime import date, timedelta
from math import isfinite

import requests

START = date(2026, 12, 14)
HIGHS = (70, 71, 72, 73, 72, 71, 70, 64, 64, 63, 63, 64, 63, 64, 61, 62, 64, 65, 66, 64, 62)
LOWS = (51, 52, 53, 54, 53, 52, 51, 50, 49, 48, 46, 47, 48, 49, 46, 47, 48, 49, 50, 48, 47)
DAYS = {
    START + timedelta(days=i): (hi, lo, {10: 30, 11: 35}.get(i))
    for i, (hi, lo) in enumerate(zip(HIGHS, LOWS))
}
URL = "https://api.open-meteo.com/v1/forecast"
PARAMS = {
    "latitude": 32.7157, "longitude": -117.1611,
    "daily": "temperature_2m_max,temperature_2m_min,precipitation_probability_max",
    "current": "temperature_2m,precipitation",
    "temperature_unit": "fahrenheit", "precipitation_unit": "inch",
    "timezone": "America/Los_Angeles", "forecast_days": 16,
}


def number(value):
    return type(value) in (int, float) and isfinite(value)


def parse(payload):
    live = {}
    current = None
    if not isinstance(payload, dict):
        return current, live
    now = payload.get("current")
    if (isinstance(now, dict) and isinstance(now.get("time"), str)
            and number(now.get("temperature_2m")) and number(now.get("precipitation"))):
        current = (now["time"].replace("T", " "), now["temperature_2m"], now["precipitation"])
    daily = payload.get("daily")
    if isinstance(daily, dict):
        columns = [daily.get(k) for k in ["time", *PARAMS["daily"].split(",")]]
        if all(isinstance(c, list) for c in columns):
            for stamp, high, low, chance in zip(*columns):
                try:
                    day = date.fromisoformat(stamp)
                except (ValueError, TypeError):
                    continue
                if day in DAYS and number(high) and number(low) and low <= high:
                    live[day] = (high, low, chance if number(chance) and 0 <= chance <= 100 else None)
    return current, live


def fetch():
    try:
        response = requests.get(URL, params=PARAMS, timeout=(3, 6))
        response.raise_for_status()
        return parse(response.json())
    except (requests.RequestException, ValueError):
        return None, {}
