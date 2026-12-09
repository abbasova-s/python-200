# --- ML vs. LLM in Pipelines ---  
# Q1

# The ML classifier uses weather data to predict whether the conditions are good or not, returning a "good" or "skip" result. It is trained on data, so it can recognize patterns and make consistent predictions.
# The LLM takes that result and the weather information to write a one-sentence recommendation in natural language. If swapped, the LLM might make inconsistent predictions, and the ML model would not be able to write useful explanations.


# Q2
# Converting a date string like "2023-07-04" to day-of-week - deterministic code because dates follow a fixed, predictable format
# Classifying a job posting as "entry-level", "mid-level", or "senior" based on freeform text - LLM because it can understand context and meaning in unstructured text
# Predicting customer churn given 15 numeric features and a labeled training dataset - ML model because it can learn patterns from labeled data
# Normalizing inconsistent city names ("NYC", "New York City", "New York, NY") to a canonical form - deterministic code because known variations can be mapped to standard names
# Summing a column of revenue figures - deterministic code because arithmetic has a precise, predictable result


# Q3
# Incremental processing means processing only new or changed records instead of running the entire dataset again. It is important because it saves time and reduces unnecessary LLM API calls. If all 365 records were processed every time, the pipeline would cost more and take longer. It could also overwrite existing results unnecessarily or create duplicate records if the data is not handled correctly.


# --- Prompt Design ---  
# Q1
# Alternative system prompt:
# "You are writing a running recommendation based on daily weather conditions and a machine learning prediction. Write exactly two sentences. The first sentence should clearly state whether the day is good for running. The second sentence should explain why, using the weather conditions. Keep it clear and practical. Do not use bullet points or headers."

# Validation:
# Instead of checking that the response contains exactly one sentence, the validation logic would need to accept exactly two sentences and reject responses with more or fewer sentences.


# Q2
import time 

def call_with_retry(client, messages, max_retries=3):
    for attempt in range(max_retries):
        try:
            return client.chat.completions.create(
                model="gpt-4o-mini",
                messages=messages,
            )
        except Exception as e:
            if attempt < max_retries - 1:
                time.sleep(2)

    return None

# In a production pipeline, I would use this to handle temporary API errors or network problems without stopping the entire pipeline. Retrying gives the request another chance before treating it as failed









