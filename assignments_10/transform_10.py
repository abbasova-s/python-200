# Video link: https://youtu.be/36DrwRsLi7U

import os
from pathlib import Path
from dotenv import load_dotenv
from supabase import create_client
from openai import OpenAI
from prefect import flow, task
from weather_model import WeatherClassifier

load_dotenv(Path(__file__).resolve().parent / ".env")
supabase = create_client(os.environ.get("SUPABASE_URL"), os.environ.get("SUPABASE_KEY"))
openai_client = OpenAI(api_key=os.environ["OPENAI_API_KEY"])
classifier = WeatherClassifier(Path(__file__).parent / "models" / "weather_classifier.pkl")

# Step 1: Incremental Read
@task
def read_weather_data():
    """Fetch raw weather records and identify records not yet enriched."""

    # Fetch all rows from weather_raw
    response = supabase.table("weather_raw").select("*").execute()
    raw_rows = response.data

    # Fetch all dates already present in weather_enriched
    enriched_response = supabase.table("weather_enriched").select("date").execute()
    already_done = {row["date"] for row in enriched_response.data}

    # Keep only records that have not been enriched
    to_classify = [row for row in raw_rows if row["date"] not in already_done]

    print(f"Total raw records: {len(raw_rows)}")
    print(f"Already enriched records: {len(already_done)}")
    print(f"Records to classify: {len(to_classify)}")

    return to_classify


# Step 2: ML Transform
@task
def classify(records):
    """Classify each weather record using the trained ML model."""

    if not records:
        return []
    
    predictions = classifier.predict(records)
    enriched_records = [
        {
            "date": row["date"],
            "good_for_running": pred.label == "good",
            "confidence":round(pred.probability, 4),
            "llm_summary": None,
        }
        for row, pred in zip(records, predictions)
    ]

    good_days = sum(row["good_for_running"] for row in enriched_records)
    confidences = [row["confidence"] for row in enriched_records]

    print(f"Classified {len(enriched_records)} records.")
    print(f"Good days: {good_days}")
    print(f"Confidence range: {min(confidences):.4f} - {max(confidences):.4f}")

    return enriched_records


# Step 3: LLM Transform
SYSTEM_PROMPT = (
    "You are writing a one-sentence running recommendation for a daily weather summary app. "
    "You will receive weather conditions for a single day and a machine learning prediction "
    "about whether the day is good for running. "
    "Write exactly one sentence — direct, practical, and specific to the conditions. "
    "Do not use bullet points, headers, or phrases like 'Based on the data'."
)

def make_user_message(row, good_for_running, confidence):
    """Create a user message for the LLM based on a weather record and ML prediction."""

    prediction_text = "good for running" if good_for_running else "not ideal for running"

    return (
        f"Weather conditions for {row['date']}: "
        f"maximum temperature {row['temperature_2m_max']}°C, "
        f"minimum temperature {row['temperature_2m_min']}°C, "
        f"precipitation {row['precipitation_sum']} mm, "
        f"maximum wind speed {row['wind_speed_10m_max']} km/h. "
        f"The ML model predicts this day is {prediction_text} "
        f"with a confidence of {confidence:.2f}."
    )


# Step 3: LLM Transform
@task
def enrich_with_llm(enrichment_records, to_classify):
    """Generate an LLM summary for each classified weather record."""

    for i, record in enumerate(enrichment_records):
        raw_row = next(
            r for r in to_classify if r["date"] == record["date"]
        )

        try:
            response = openai_client.chat.completions.create(
                model="gpt-4o-mini",
                messages=[
                    {"role": "system", "content": SYSTEM_PROMPT},
                    {
                        "role": "user",
                        "content": make_user_message(
                            raw_row,
                            record["good_for_running"],
                            record["confidence"],
                        ),
                    },
                ],
                max_tokens=100,
            )

            summary = response.choices[0].message.content.strip()
            record["llm_summary"] = summary

        except Exception as error:
            print(f"LLM error for {record['date']}: {error}")
            record["llm_summary"] = "Weather recommendation unavailable."

        if (i + 1) % 50 == 0:
            print(f"Generated summaries: {i + 1}/{len(enrichment_records)}")

    return enrichment_records


# Step 4: Load
@task
def load_enriched_data(records):
    """Save enriched weather records to Supabase."""

    if not records:
        print("No new records to load.")
        return

    response = (
        supabase.table("weather_enriched")
        .upsert(records, on_conflict="date")
        .execute()
    )

    print(f"Successfully loaded {len(response.data)} records.")

# Step 5: Verify
def verify_enriched_data():
    """Display sample records and verify enrichment counts."""

    # Display five sample enriched records
    check = (
        supabase.table("weather_enriched")
        .select("*")
        .limit(5)
        .execute()
    )

    for row in check.data:
        print(
            f"{row['date']} | "
            f"good={row['good_for_running']} | "
            f"conf={row['confidence']:.2f}"
        )
        print(f"  {row['llm_summary']}")
        print()

    # Count how many were classified as good
    good_count = (
        supabase.table("weather_enriched")
        .select("date", count="exact")
        .eq("good_for_running", True)
        .execute()
    )

    print(f"Good-for-running days in weather_enriched: {good_count.count}")

    total_count = (
        supabase.table("weather_enriched")
        .select("date", count="exact")
        .execute()
    )

    print(f"Total enriched records: {total_count.count}")


# Good example (2023-01-01):
# The summary connects cold temperatures and high wind speed to the recommendation to skip running. It is clear and practical.

# Weak example (2023-03-20):
# The summary says "decent day forrunning" (missing a space) and is slightly awkward. The recommendation is understandable, but the wording could be more polished.

# Step 7: Prefect Flow
@flow(log_prints=True)
def weather_pipeline():
    """Run the complete weather enrichment pipeline."""

    to_classify = read_weather_data()

    if not to_classify:
        print("Nothing to do — all records already enriched.")
        verify_enriched_data()
        return

    print(f"Processing {len(to_classify)} new records")

    enrichment_records = classify(to_classify)
    enrichment_records = enrich_with_llm(
        enrichment_records,
        to_classify,
    )
    load_enriched_data(enrichment_records)

    verify_enriched_data()

# Step 8: Reflection
# 1. My classifier was trained on weather data from Bishkek, Kyrgyzstan, but in Week 9 I used data from Saint Petersburg, Russia. I think this could affect the accuracy of the predictions because the two cities have different climates and weather patterns. 
# 2. The LLM cannot override the classifier because it only receives the model's prediction and uses it to generate a recommendation. This means that if the classifier makes a wrong prediction, the LLM might still produce a recommendation based on that prediction. 
# 3. If I had to process 50,000 records, my main concern would be the cost and time of making so many API calls. I would try to make the process more efficient by using batching, concurrency, and caching.

if __name__ == "__main__":
    weather_pipeline()