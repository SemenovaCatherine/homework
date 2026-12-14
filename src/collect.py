import requests
import pandas as pd
import time
from pathlib import Path
from datetime import datetime

def get_json(url, params=None, timeout=10):
    """GET-запрос с таймаутом и проверкой статуса."""
    try:
        response = requests.get(url, params=params, timeout=timeout)
        response.raise_for_status()
        return response.json()
    except requests.RequestException as e:
        print(f"Ошибка запроса: {e}")
        return None

def collect_weather(cities):
    all_rows = []
    base_url = "https://archive-api.open-meteo.com/v1/archive"

    for city in cities:
        print(f"Собираем данные для {city['name']}...")
        params = {
            "latitude": city["lat"],
            "longitude": city["lon"],
            "start_date": "2024-01-01",
            "end_date": "2024-12-31",
            "daily": "precipitation_sum",
            "timezone": "Europe/London"
        }
        data = get_json(base_url, params=params)
        if not data:
            continue

        dates = data["daily"]["time"]
        precip = data["daily"]["precipitation_sum"]

        for date, p in zip(dates, precip):
            all_rows.append({
                "date": date,
                "city": city["name"],
                "precipitation_sum": p
            })
        time.sleep(1)

    return pd.DataFrame(all_rows)

def save_raw(df, output_path):
    df.to_csv(output_path, index=False)
    print(f"Снимок сохранен: {output_path}, строк: {len(df)}")

if __name__ == "__main__":
    cities = [
        {"name": "London", "lat": 51.5074, "lon": -0.1278},
        {"name": "Paris", "lat": 48.8566, "lon": 2.3522}
    ]

    df = collect_weather(cities)

    today = datetime.now().strftime("%Y-%m-%d")
    output_path = Path("data/raw") / f"weather_snapshot_{today}.csv"
    save_raw(df, output_path)

