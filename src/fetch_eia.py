import requests
import os 

from dotenv import load_dotenv
from pathlib import Path

# load .env
load_dotenv()
eia_api_key = os.getenv("EIA_API_KEY")

if not eia_api_key: 
    raise RuntimeError("could not find eia api key.")

# Ensure data path exists from anywhere
out = Path(__file__).resolve().parent / "../data/raw/data.csv"
out.parent.mkdir(parents=True, exist_ok=True)

# Get data
url = f"https://api.eia.gov/v2/natural-gas/stor/wkly/data/?frequency=weekly&data[0]=value&start=2010-01-01&end=2026-12-04&sort[0][column]=period&sort[0][direction]=desc&offset=0&length=5000&api_key={eia_api_key}"
response = requests.get(url)
response.raise_for_status()

with open(out, "wb") as f: 
    f.write(response.content)

