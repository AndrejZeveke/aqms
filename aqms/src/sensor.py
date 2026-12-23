import requests
from config import API_URL, LAT, LON, POLLUTANT, PAST_DAYS

def fetch_pm25():
    params = {
        "latitude": LAT,
        "longitude": LON,
        "hourly": POLLUTANT,
        "past_days": PAST_DAYS,
        "forecast_days": 0,
    }
    r = requests.get(API_URL, params=params, timeout=15)
    r.raise_for_status()
    data = r.json()
    times = data["hourly"]["time"]
    values = data["hourly"][POLLUTANT]
    return [(t, v) for t, v in zip(times, values) if v is not None]