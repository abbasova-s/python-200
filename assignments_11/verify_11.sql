-- Raw table summary
SELECT
    COUNT(*) AS total_rows,
    MAX(loaded_at) AS most_recent_loaded_at
FROM weather_raw;

-- Results:
-- total_rows: 366
-- most_recent_loaded_at: 2026-11-30 23:11:48.704888+00


-- Enriched table summary
SELECT
    COUNT(*) AS total_rows,
    MAX(enriched_at) AS most_recent_enriched_at,
    ROUND(
        (
            SELECT COUNT(*)
            FROM weather_enriched
            WHERE good_for_running = true
        ) * 100.0 / NULLIF(COUNT(*), 0),
        1
    ) AS percentage_good_for_running
FROM weather_enriched;

-- Results:
-- total_rows: 366
-- most_recent_enriched_at: 2026-12-09 04:10:30.14113+00
-- percentage_good_for_running: 29.2


-- Question 1: 
-- Neither timestamp reflects the current pipeline run. loaded_at is from November 30, and enriched_at is from December 9. The DEFAULT now() value is set when a row is inserted, but it is not automatically updated during an upsert. The transform task also skipped dates that were already present in weather_enriched.

-- Question 2:
-- 29.2% of days were classified as good for running. This seems reasonable for Saint Petersburg, but the classifier was trained on Bishkek weather, so its predictions may not fully reflect Saint Petersburg's climate.