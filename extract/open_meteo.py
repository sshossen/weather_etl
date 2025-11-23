import pandas as pd
import requests
from config import TIMEZONE, START_DATE, CITIES
from datetime import datetime, date, timedelta

FORECAST = "https://api.open-meteo.com/v1/forecast"
ARCHIVE = "https://archive-api.open-meteo.com/v1/era5"

def fetch_block (lat, lon, start, end, city, tz, base) -> pd.DataFrame:
    params ={
        "latitude" : lat,
        "longitude" : lon,
        "start_date" : start,
        "end_date" : end,
        "timezone" : tz,
        "daily" : "temperature_2m_max,temperature_2m_min,precipitation_sum"
    }

    r = requests.get(url=base, params=params, timeout=20)
    data = r.json()
    if "daily" not in data:
        print("API response had no 'daily':", data)  # debug
    daily = data.get('daily',{})
    df = pd.DataFrame(daily)
    if not df.empty:
        df.insert(loc=0, column='city', value=city)
    return df

def fetch_daily(lat, lon, start, end, city, tz):
    s = datetime.strptime(start, "%Y-%m-%d").date()
    e = datetime.strptime(end, "%Y-%m-%d").date()
    today = date.today()

    # Case 1: Entire range is past → ARCHIVE only
    if e < today:
        return fetch_block(lat, lon, start, end, city, tz, ARCHIVE)

    # Case 2: Entire range is future → FORECAST only
    if s >= today:
        return fetch_block(lat, lon, start, end, city, tz, FORECAST)

    # Case 3: Overlaps yesterday/today → Split
    yday = (today - timedelta(days=1)).isoformat()
    
    part1 = fetch_block(lat, lon, start, yday, city, tz, ARCHIVE)
    part2 = fetch_block(lat, lon, today.isoformat(), end, city, tz, FORECAST)

    return pd.concat([part1, part2], ignore_index=True)

def extract_all(cities, start, end, tz):
    frames =[]
    for lat, lon, name in cities:
        frames.append(fetch_daily(lat, lon, start, end, name, tz))
    return pd.concat(frames, ignore_index=True) if frames else pd.DataFrame()
