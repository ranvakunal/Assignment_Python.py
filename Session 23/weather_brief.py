import csv
import requests

FORECAST_URL = 'https://api.open-meteo.com/v1/forecast'


def fetch_forecast(lat, lon, base_url=FORECAST_URL, forecast_days=7, timezone='Asia/Kolkata'):
    params = {
        'latitude': lat,
        'longitude': lon,
        'daily': 'temperature_2m_max,temperature_2m_min,precipitation_sum',
        'forecast_days': forecast_days,
        'timezone': timezone,
    }
    try:
        response = requests.get(base_url, params=params, timeout=10)
        response.raise_for_status()
        return response.json()
    except requests.exceptions.RequestException as exc:
        print(f'Forecast request failed for ({lat}, {lon}): {exc}')
        return None


def summarize_gujarat_forecast(csv_path='gujarat_forecast.csv'):
    rows = []
    with open(csv_path, mode='r', newline='', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        for r in reader:
            rows.append({
                'city': r['city'],
                'date': r['date'],
                'temp_max_c': float(r['temp_max_c']),
                'temp_min_c': float(r['temp_min_c']),
                'rain_mm': float(r['rain_mm']),
            })

    if not rows:
        print('No rows found in forecast CSV.')
        return

    hottest = max(rows, key=lambda item: item['temp_max_c'])
    print(
        f"Hottest city-day: {hottest['city']} on {hottest['date']} "
        f"(max={hottest['temp_max_c']} C, min={hottest['temp_min_c']} C)"
    )

    rain_by_city = {}
    for item in rows:
        rain_by_city[item['city']] = round(rain_by_city.get(item['city'], 0.0) + item['rain_mm'], 2)

    rainiest_city, max_rain = max(rain_by_city.items(), key=lambda kv: kv[1])
    print(f"City with most total rain: {rainiest_city} ({max_rain} mm)")


if __name__ == '__main__':
    summarize_gujarat_forecast('gujarat_forecast.csv')

    bhuj_data = fetch_forecast(23.25, 69.67)
    if bhuj_data and 'daily' in bhuj_data:
        print('Bhuj fetch_forecast test succeeded; days returned:', len(bhuj_data['daily'].get('time', [])))
    else:
        print('Bhuj fetch_forecast test fell back in offline environment (returned None).')

    bad_host_data = fetch_forecast(23.25, 69.67, base_url='https://unreachable.invalid.local/v1/forecast')
    print('Unreachable host test return value:', bad_host_data)
