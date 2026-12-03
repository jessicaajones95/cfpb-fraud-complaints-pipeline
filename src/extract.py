# imports (requests, date and timedelta from datetime, Path from pathlib)
import requests
import time
from datetime import date, timedelta
from pathlib import Path

# SETTINGS (variables at the top, easy to change later)
BASE_URL = "https://www.consumerfinance.gov/data-research/consumer-complaints/search/api/v1/"
START_DAY =  date(2026 , 11, 1)
NUM_DAYS = 3
MAX_RETRIES = 3
OUTPUT_DIR = Path("data")/"raw"

def download_day(day):
    next_day = day + timedelta(days=1) 
    api_params = {
        "format": "csv",
        "no_aggs": "true",
        "date_received_min": str(day),
        "date_received_max": str(next_day)
    }
    for attempt in range(1, MAX_RETRIES + 1):
        try:
            response = requests.get(BASE_URL, params=api_params, timeout=120)
            response.raise_for_status()
            break
        except requests.RequestException as error:
            print(f"{day}: attempt {attempt} failed: {error}")
            if attempt == MAX_RETRIES:
                raise
            time.sleep(3 * attempt)
    file_path = OUTPUT_DIR / f"complaints_{day}.csv"
    with open(file_path, "wb") as f:
        f.write(response.content)
    return file_path

def main():
    for i in range(NUM_DAYS):
        day = START_DAY + timedelta(days=i)
        saved = download_day(day)
        print(day, saved)
        time.sleep(1)
main()

