# load.py
# Loads downloaded CFPB CSVs from data/raw into Postgres (raw.complaints),and records every load in audit.load_log.

import os
import pandas as pd
from dotenv import load_dotenv
from sqlalchemy import create_engine, text
from sqlalchemy.engine import URL
from pathlib import Path

# Read database settings from the .env file
load_dotenv()

def get_engine():
    url = URL.create(
        "postgresql+psycopg2",
        username=os.getenv("DB_USER"),
        password=os.getenv("DB_PASSWORD"),
        host=os.getenv("DB_HOST"),
        port=int(os.getenv("DB_PORT")),
        database=os.getenv("DB_NAME"),
    )
    return create_engine(url)


def read_and_shape(file_path):
    df = pd.read_csv(file_path, dtype=str)

    # 1. Make the column names match raw.complaints:
    #    lowercase, spaces and hyphens become underscores, drop the "?"

    df.columns = (
        df.columns
        .str .lower()
        .str .replace(" ", "_")
        .str .replace("-", "_")
        .str .replace("?", "", regex=False)

    )

    # 2. Add the metadata columns the table expects
    df["source_file"] = file_path.name
    df["source_day"] = file_path.stem.replace("complaints_","")

    return df

def load_day(engine, file_path):
    df = read_and_shape(file_path)
    rows_in_file = len(df)

    with engine.begin() as conn:
        # 1. Remove any rows already loaded from this file (makes re-runs safe)
        conn.execute(
            text("DELETE FROM raw.complaints WHERE source_file = :f"),
            {"f": file_path.name},
        )

        # 2. Insert this file's rows into raw.complaints
        df.to_sql("complaints", conn, schema="raw", if_exists="append", index=False)

        # 3. Count what the table now holds for this file
        rows_loaded = conn.execute(
            text("SELECT count(*) FROM raw.complaints WHERE source_file = :f"),
            {"f": file_path.name},
        ).scalar()

        # 4. Decide a status, then write one row to the audit log
        status = "ok" if rows_loaded == rows_in_file else "mismatch"
        conn.execute(
            text(
                "INSERT INTO audit.load_log "
                "(source_file, source_day, rows_in_file, rows_loaded, status) "
                "VALUES (:f, :d, :n_in, :n_loaded, :s)"
            ),
            {"f": file_path.name, "d": df["source_day"].iloc[0], "n_in": rows_in_file,
             "n_loaded": rows_loaded, "s": status},
        )

    return rows_loaded

RAW_DIR = Path("data") / "raw"

def main():
    engine = get_engine()
    files = sorted(RAW_DIR.glob("complaints_*.csv"))
    results = []

    for file_path in files:
        try:
            rows = load_day(engine, file_path)
            results.append({"file": file_path.name, "rows": rows, "status": "ok"})
            print(f"{file_path.name}: loaded {rows} rows")
        except Exception as error:
            results.append({"file": file_path.name, "rows": 0, "status": "failed"})
            print(f"{file_path.name}: FAILED: {error}")

    # Summary: ok count, failed count, total rows loaded
    ok_count = 0
    failed_count = 0
    total_rows = 0
    for result in results:
        if result["status"] == "ok":
            ok_count += 1
        else:
            failed_count += 1
        total_rows += result["rows"]
    print(f"Summary: {ok_count} ok, {failed_count} failed, {total_rows} total rows")

main()