# --- Supabase Connection ---  
# Q1

#  supabase-py needs the Project URL and an API key (publishable/anon key) to connect to a Supabase project. You can find both in the Supabase dashboard under Project Settings > API Keys. They should not be hardcoded in a Python script because the code might be shared or pushed to GitHub, exposing the credentials. Instead, store them in a .env file and load them as environment variables.


# Q2
import os 
from dotenv import load_dotenv
from supabase import create_client, Client

def get_client():
    load_dotenv()  

    SUPABASE_URL = os.getenv("SUPABASE_URL")
    SUPABASE_KEY = os.getenv("SUPABASE_KEY")

    if not SUPABASE_URL or not SUPABASE_KEY:
        raise ValueError("Supabase URL or Key not found in environment variables.")

    return create_client(SUPABASE_URL, SUPABASE_KEY)


# Q3
# Row Level Security (RLS) lets you control which rows users can access in a database. For example, you can allow users to read only their own data. For this course, we disabled RLS to make it easier to connect Python to Supabase and read and write data without setting up access policies. In a real-world application, such as a banking app or a platform with personal user accounts, RLS should remain enabled to protect private data.



# --- supabase-py CRUD ---  
# Q1
from datetime import date

def insert_test_record(supabase):
    return supabase.table("weather_raw").insert({"date": date.today().isoformat(), "temperature_2m_max": 25.0, "temperature_2m_min": 15.0, "precipitation_sum": 5.0, "wind_speed_10m_max": 10.0}).execute()

print(insert_test_record(get_client()))

# If I run it twice, the second insert will fail because the date is the primary key and already exists. To make it safe to run multiple times, I can use the upsert method instead of insert.


# Q2
def get_records_by_date_range(supabase, start, end):
    response =  supabase.table("weather_raw").select("*").gte("date", start).lte("date", end).execute()
    return response.data

print(get_records_by_date_range(get_client(), "2026-11-29", "2026-12-01"))


# Q3

# Insert adds a new row to the table. If a row with the same primary key already exists, it raises an error. I would use insert when adding a completely new record, such as a new weather date.
# Upsert inserts a new row or updates an existing row if the conflict key already exists. I would use upsert when importing weather data because the same date might already be in the database.

def safe_upsert(supabase, records):
    try:
        response = (supabase.table("weather_raw").upsert(records, on_conflict="date").execute())
        print(f"Rows affected: {len(response.data)}")
        return response.data
    
    except Exception as e:
        print(f"Error during upsert: {e}")
        return None

print(safe_upsert(get_client(), [{"date": date.today().isoformat(), "temperature_2m_max": 25.0, "temperature_2m_min": 15.0, "precipitation_sum": 5.0, "wind_speed_10m_max": 10.0}]))


# --- Idempotency ---  
# Q1
# Idempotency is important because a data pipeline might fail while running, and we need to be able to restart it without creating duplicate data. For example, if a script loads 100 weather records but crashes after loading 50, running it again could insert those same 50 records twice. This would lead to duplicate data and incorrect results. Using upsert instead of insert can help prevent this because existing records are updated instead of being inserted again.
