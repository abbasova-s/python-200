-- Query 1: Row count and date range
SELECT 
    COUNT(*) AS total_rows, 
    MIN(date) AS earliest_date, 
    MAX(date) AS latest_date
FROM weather_raw;

-- Result:
-- total_rows | earliest_date | latest_date
-- 366        | 2023-01-01    | 2026-11-30


-- Query 2: Missing values
SELECT 
    COUNT(*) AS rows_with_missing_values
    FROM weather_raw
WHERE temperature_2m_max IS NULL
   OR temperature_2m_min IS NULL
   OR precipitation_sum IS NULL
   OR wind_speed_10m_max IS NULL;

-- Result:
-- Success. No rows returned
-- rows_with_missing_values
-- 0



-- The SQL results match the Python verification results. The table contains 366 rows instead of 365 because I also inserted one test record for November 30, 2026, in the CRUD section. The latest date is November 30, 2026, for the same reason. All 365 records from 2023 were loaded successfully, and none of the 366 rows has NULL values in the four weather columns.