# Video link: https://youtu.be/J-a5jQBPwEk

import requests

# Step 1: Extract
url = "https://archive-api.open-meteo.com/v1/archive"
params = {
    "latitude":  59.9343,
    "longitude": 30.3351,
    "start_date": "2023-01-01",
    "end_date":   "2023-12-31",
    "daily": [
        "temperature_2m_max",
        "temperature_2m_min",
        "precipitation_sum",
        "wind_speed_10m_max",
    ],
    "timezone": "Europe/Moscow",
}

response = requests.get(url, params=params)
response.raise_for_status()
data = response.json()

print("Weather data successfully retrieved!")
print(f"Location: Saint Petersburg, Russia")
print(f"Date range: {data['daily']['time'][0]} to {data['daily']['time'][-1]}")
print(f"Number of daily records: {len(data['daily']['time'])}")
print(f"Weather variables: {', '.join(data['daily'].keys())}")


# Step 2: Transform
daily = data["daily"]

records = [
    {
        "date":               daily["time"][i],
        "temperature_2m_max": daily["temperature_2m_max"][i],
        "temperature_2m_min": daily["temperature_2m_min"][i],
        "precipitation_sum":  daily["precipitation_sum"][i],
        "wind_speed_10m_max": daily["wind_speed_10m_max"][i],
    }
    for i in range(len(daily["time"]))
]

print(f"Prepared {len(records)} records")
print("First record:", records[0])
print("Last record:", records[-1])

# I expected 365 records for 2023 because it was not a leap year. I got 365 records, so the result is correct. The first record is January 1, 2023, and the last one is December 31, 2023. If the number of records was different, some dates might be missing because of an API issue or an incorrect date range.


# Step 3: Load
import os
from dotenv import load_dotenv
from supabase import create_client

load_dotenv()
supabase = create_client(os.getenv("SUPABASE_URL"), os.getenv("SUPABASE_KEY"))

response = (
    supabase.table("weather_raw")
    .upsert(records, on_conflict="date")
    .execute()
)

print(f"Upserted {len(response.data)} rows into weather_raw")

# Running the script a second time upserted the same 365 records. The row count in the table did not increase because the date is the conflict key. Existing records were updated instead of duplicated. This means the pipeline is idempotent: running it multiple times produces the same final database state.


# Step 4: Verify

# Total row count
count_response = supabase.table("weather_raw").select("date", count="exact").execute()
print(f"Rows in weather_raw: {count_response.count}")

# Actual earliest date
earliest = (
    supabase.table("weather_raw")
    .select("*")
    .order("date")
    .limit(1)
    .execute()
)

# Actual latest date
latest = (
    supabase.table("weather_raw")
    .select("*")
    .order("date", desc=True)
    .limit(1)
    .execute()
)

# July 4, 2023
july_fourth = (
    supabase.table("weather_raw")
    .select("*")
    .eq("date", "2023-07-04")
    .execute()
)

print("Earliest record:", earliest.data)
print("Latest record:", latest.data)
print("July 4, 2023:", july_fourth.data)





