# --- Prefect Orchestration ---  
# Q1

# @task is used to define individual steps in a workflow. Prefect can track their execution, retries, and results. @flow defines the overall workflow and controls how the tasks are organized and executed.

# I would not use @task for a simple Celsius-to-Fahrenheit conversion because it is a straightforward calculation with no I/O that need to be tracked separately. A regular Python function would be enough.


# Q2
from prefect import task

@task(retries=3, retry_delay_seconds=30)
def call_api():
    pass


# Q3
# I would open the failed transform task in the Prefect UI and check its logs and error details. I would look for the exception message, traceback, and the step where the failure happened to understand what caused it. Since transform failed, load_enriched never ran because it depends on the previous task completing successfully.



# --- Production Patterns ---  
# Q1

# raise_for_status() checks if the API request was successful and raises an error if the response has a status code indicating a failure, such as 404 or 500. I think this is better than just printing an error because the pipeline will know that something went wrong instead of continuing with incorrect or missing data. If we only print an error, the pipeline may continue running the downstream tasks with bad data. If we use raise_for_status(), the task will fail, Prefect will show the error in the logs, and the downstream tasks will not run.


# Q2
# Upsert protects us from creating duplicate records when we run the pipeline again. If a record with the same date already exists, it updates that record instead of creating a new one. This makes it safer to rerun the pipeline after a failure. If I used insert instead, the pipeline could fail when it tries to insert dates that already exist in the database. I would have to deal with duplicate records or errors before rerunning it.


# Q3
from prefect.logging import get_run_logger

@task
def load_enriched(enrichment_records: list) -> None:
    logger = get_run_logger()
    logger.info(f"Upserting {len(enrichment_records)} enrichment records")


# Q4
# The incremental check makes sure that the pipeline only processes records that are not already in weather_enriched. This makes it safer to run the pipeline again if it fails because it won't repeat work that has already been completed. Without this check, the ML and LLM steps would run on all 365 records every time. This would take more time and cost more because we would make unnecessary LLM API calls. It could also overwrite existing results with new predictions or summaries, making the data less consistent between runs.




