import requests
import os
import pandas as pd

from dotenv import load_dotenv
from pathlib import Path

# load .env
load_dotenv()
eia_api_key = os.getenv("EIA_API_KEY")

if not eia_api_key: 
    raise RuntimeError("could not find eia api key.")

# Ensure data path exists from anywhere
out = Path(__file__).resolve().parent / "../data/raw/eia_spot_futures.csv"
out.parent.mkdir(parents=True, exist_ok=True)

# Get data 
BASE_URL = "https://api.eia.gov/v2/natural-gas/pri/fut/data/"

params = {
    "api_key": eia_api_key,
    "frequency": "daily",
    "data[0]": "value",
    "facets[series][]": "RNGWHHD",  
    "start": "2010-01-01",
    "sort[0][column]": "period",
    "sort[0][direction]": "asc",
    "offset": 0,
    "length": 5000,
}

response = requests.get(BASE_URL, params=params, timeout=30)
response.raise_for_status()

# Parse through response
payload = response.json()
rows = payload["response"]["data"]
df = pd.DataFrame(rows)

# Save to csv
df.to_csv(out, index=False)