#Importing the tools needed in the script

import requests
import time
import pandas as pd
from datetime import date, timedelta
from pathlib import Path

#variables that may be changed later
BASE_URL = "https://www.consumerfinance.gov/data-research/consumer-complaints/search/api/v1/"
START_DAY =  date(2026 , 11, 1)
NUM_DAYS = 3
MAX_RETRIES = 3
OUTPUT_DIR = Path("data")/"raw"

#download day downloads one file a day as a CSV file and saves it
#It will retry up to 3 times (MAX_RETRIES) with a max wait time
#if all 3 tries fail then an error will be raised so its documented on the day it failed 
#it also provides the file path that the file is saved on 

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

#returns the count of the saved csv file 

def count_rows(file_path):
    return len(pd.read_csv(file_path, dtype=str))

#ask the API how many complaints for the day, checks the download againist the source

def get_source_count(day):
    next_day = day + timedelta(days=1)
    api_params = {
        "size": 1,
        "no_aggs": "true",
        "date_received_min": str(day),
        "date_received_max": str(next_day)
    }
    response = requests.get(BASE_URL, params=api_params, timeout=120)
    response.raise_for_status()
    data = response.json()
    return data["hits"]["total"]["value"]

#runs the job
#it loops over each day, downloads it, counts it, and records the results
#when there is a failure happens it's logged and skipped so it doesn't break the run

def main():
    results = []
    for i in range(NUM_DAYS):
        day = START_DAY + timedelta(days=i)
        try:
            saved = download_day(day)
            rows = count_rows(saved)
            source = get_source_count(day)
            results.append({"day": day, "rows": rows, "source_count": source, "match": rows == source, "status": "ok"})
            print(f"{day} row={rows} source={source}")
        except requests.RequestException as error:
            print(f"{day}: failed: {error}")
            results.append({"day": day, "rows": 0, "status": "failed"})
            print(f"{day}: FAILED after {MAX_RETRIES} attempts")
        time.sleep(1)

#the successful count vs the failed days along with the total rows
    ok_count = 0
    failed_count = 0
    total_rows = 0
    matched_count = 0
    mismatched_count = 0
    for result in results:
        if result["status"] == "ok":
            ok_count += 1
            if result["match"]:
                matched_count += 1
            else:
                mismatched_count += 1
        else:
            failed_count += 1
        total_rows += result["rows"]
    print(f"Summary: {ok_count} ok, {failed_count} failed, {total_rows} total rows, {matched_count} match count, {mismatched_count} mismatched count")

#entry point to run the job
main()

