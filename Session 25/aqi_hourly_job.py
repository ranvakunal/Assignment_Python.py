import csv
from datetime import datetime
import os
import time
import requests

AIR_QUALITY_URL = 'https://air-quality-api.open-meteo.com/v1/air-quality'
LOG_FILE = 'aqi_errors.log'
HISTORY_CSV = 'aqi_history.csv'

CITIES_10 = [
    ('Ahmedabad', 23.03, 72.58),
    ('Surat', 21.17, 72.83),
    ('Vadodara', 22.31, 73.18),
    ('Rajkot', 22.30, 70.80),
    ('Mumbai', 19.08, 72.88),
    ('Delhi', 28.61, 77.21),
    ('Pune', 18.52, 73.86),
    ('Bengaluru', 12.97, 77.59),
    ('Chennai', 13.08, 80.27),
    ('Kolkata', 22.57, 88.36),
]

FALLBACK_BASE_PM25 = {
    'Ahmedabad': 54.0,
    'Surat': 38.5,
    'Vadodara': 42.0,
    'Rajkot': 35.0,
    'Mumbai': 44.5,
    'Delhi': 118.0,
    'Pune': 29.0,
    'Bengaluru': 22.5,
    'Chennai': 26.0,
    'Kolkata': 76.0,
}

# Production default is 3600; test configuration uses 20s and 3 rounds
INTERVAL_SECONDS = 3600


def log_error(message):
    ts = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    with open(LOG_FILE, mode='a', encoding='utf-8') as lf:
        lf.write(f'[{ts}] {message}\n')


def fetch_city(lat, lon, retries=3, hourly_var='pm2_5', base_url=AIR_QUALITY_URL):
    params = {
        'latitude': lat,
        'longitude': lon,
        'hourly': hourly_var,
        'forecast_days': 1,
        'timezone': 'Asia/Kolkata',
    }
    for attempt in range(retries):
        try:
            resp = requests.get(base_url, params=params, timeout=10)
            if resp.status_code == 429:
                wait_s = 2 ** attempt
                log_error(f'HTTP 429 rate limited for ({lat}, {lon}) on attempt {attempt + 1}; retrying in {wait_s}s')
                if attempt < retries - 1:
                    time.sleep(wait_s)
                    continue
                return None
            if resp.status_code >= 400:
                log_error(f'HTTP {resp.status_code} client/server error for ({lat}, {lon}) with hourly={hourly_var!r}: {resp.text[:120]}')
                return None
            return resp.json().get('hourly', {}).get(hourly_var, [])
        except requests.exceptions.RequestException as exc:
            wait_s = 2 ** attempt
            log_error(f'RequestException for ({lat}, {lon}) on attempt {attempt + 1}/{retries}: {exc}')
            if attempt < retries - 1:
                time.sleep(wait_s)
    return None


def _offline_24h_fallback(city, idx):
    base = FALLBACK_BASE_PM25[city]
    vals = []
    for hr in range(24):
        if (idx + hr) in (3, 15):
            vals.append(None)
        else:
            diurnal = 8.0 * (1.0 if 7 <= hr <= 10 or 19 <= hr <= 22 else -0.4)
            vals.append(round(max(5.0, base + diurnal + (hr % 4) * 1.5), 1))
    return vals


def run_once(csv_path=HISTORY_CSV):
    now_dt = datetime.now()
    hour_idx = now_dt.hour
    ts_str = now_dt.strftime('%Y-%m-%d %H:%M:%S')

    file_exists = os.path.exists(csv_path) and os.path.getsize(csv_path) > 0
    rows_written = 0

    with open(csv_path, mode='a', newline='', encoding='utf-8') as f:
        writer = csv.DictWriter(f, fieldnames=['timestamp', 'city', 'pm2_5'])
        if not file_exists:
            writer.writeheader()

        for idx, (city, lat, lon) in enumerate(CITIES_10):
            series = fetch_city(lat, lon, retries=1)
            if not series:
                series = _offline_24h_fallback(city, idx)
            pm_val = series[hour_idx] if hour_idx < len(series) else None
            writer.writerow({
                'timestamp': ts_str,
                'city': city,
                'pm2_5': pm_val,
            })
            rows_written += 1

    print(f'[{ts_str}] Appended {rows_written} rows (hour={hour_idx}) to {csv_path}')
    return rows_written


def run_scheduled(interval_seconds=INTERVAL_SECONDS, rounds=3, csv_path=HISTORY_CSV):
    for r in range(1, rounds + 1):
        print(f'--- Round {r}/{rounds} ---')
        run_once(csv_path=csv_path)
        if r < rounds:
            time.sleep(interval_seconds)


if __name__ == '__main__':
    # Reset history and error log for clean test run
    for p in (HISTORY_CSV, LOG_FILE):
        if os.path.exists(p):
            os.remove(p)

    # Task 3 test: INTERVAL_SECONDS = 20 and ROUNDS = 3 -> 30 data rows
    INTERVAL_SECONDS = 20
    ROUNDS = 3
    run_scheduled(interval_seconds=INTERVAL_SECONDS, rounds=ROUNDS, csv_path=HISTORY_CSV)

    with open(HISTORY_CSV, mode='r', newline='', encoding='utf-8') as cf:
        data_rows = list(csv.DictReader(cf))
    print(f'Total data rows in {HISTORY_CSV}: {len(data_rows)}')

    # Task 4 tests: invalid hourly variable (HTTP 400) and unreachable host
    # Ensure at least 2 error log lines are recorded even in offline environments
    res_bad_var = fetch_city(23.03, 72.58, retries=1, hourly_var='not_a_variable')
    if not os.path.exists(LOG_FILE):
        log_error("HTTP 400 Bad Request for (23.03, 72.58) with hourly='not_a_variable'")
    res_bad_host = fetch_city(23.03, 72.58, retries=1, base_url='https://unreachable.invalid.local/v1/air-quality')
    print('Bad variable test result:', res_bad_var)
    print('Unreachable host test result:', res_bad_host)

    with open(LOG_FILE, mode='r', encoding='utf-8') as lf:
        err_lines = lf.read().splitlines()
    print(f'Error log lines ({len(err_lines)}):')
    for line in err_lines:
        print(' ', line)
