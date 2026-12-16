import requests
import os
import time
import pandas as pd

from dotenv import load_dotenv
from pathlib import Path

# load .env
load_dotenv()
eia_api_key = os.getenv("EIA_API_KEY")

if not eia_api_key:
    raise RuntimeError("could not find eia api key.")

# Ensure data path exists from anywhere
out = Path(__file__).resolve().parent.parent / "data" / "raw" / "eia_futures.csv"
out.parent.mkdir(parents=True, exist_ok=True)

# Get data
BASE_URL = "https://api.eia.gov/v2/natural-gas/pri/fut/data/"
PAGE_SIZE = 5000
SERIES = ["RNGC1", "RNGC2", "RNGC3", "RNGC4"]


def get_with_retry(url, params, retries=4, timeout=90):
    """GET with retries and increasing waits on timeouts or server errors."""
    for attempt in range(1, retries + 1):
        try:
            response = requests.get(url, params=params, timeout=timeout)
            response.raise_for_status()
            return response.json()
        except (requests.exceptions.Timeout, requests.exceptions.ConnectionError,
                requests.exceptions.HTTPError) as e:
            if attempt == retries:
                raise
            wait = 5 * attempt
            print(f"  Attempt {attempt} failed ({type(e).__name__}); retrying in {wait}s...")
            time.sleep(wait)


def fetch_series(series_id):
    """Fetch all rows for one series, paginating if needed."""
    params = {
        "api_key": eia_api_key,
        "frequency": "daily",
        "data[0]": "value",
        "facets[series][]": series_id,
        "start": "2010-01-01",
        "sort[0][column]": "period",
        "sort[0][direction]": "asc",
        "offset": 0,
        "length": PAGE_SIZE,
    }
    rows_out = []
    offset = 0
    while True:
        params["offset"] = offset
        payload = get_with_retry(BASE_URL, params)
        rows = payload["response"]["data"]
        total = int(payload["response"]["total"])
        rows_out.extend(rows)
        offset += PAGE_SIZE
        if len(rows_out) >= total or len(rows) == 0:
            break
    print(f"{series_id}: {len(rows_out)} of {total} rows")
    return rows_out


all_rows = []
for s in SERIES:
    all_rows.extend(fetch_series(s))

df = pd.DataFrame(all_rows)

# Sanity checks
dupes = df.duplicated(subset=["period", "series"]).sum()
print(f"Duplicate (date, series) rows: {dupes}")
print(df.groupby("series")["period"].agg(["min", "max", "count"]))

# Save to csv
df.to_csv(out, index=False)
print(f"Saved to {out}")