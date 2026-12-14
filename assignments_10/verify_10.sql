-- Query 1: Dates with no enrichment
SELECT
    wr.date
FROM weather_raw AS wr
LEFT JOIN weather_enriched AS we
    ON wr.date = we.date
WHERE we.date IS NULL
ORDER BY wr.date;

-- Before running transform_10.py:
-- Rows returned: 366
-- First date: 2023-01-01
-- Last date: 2026-11-30
-- After running transform_10.py:
-- Success. No rows returned


-- Query 2: Count good vs. not good days
SELECT
    good_for_running,
    COUNT(*) AS total_days
FROM weather_enriched
GROUP BY good_for_running
ORDER BY good_for_running;

-- Results:
-- good_for_running | total_days
-- false            | 259
-- true             | 107


-- Explanation:
-- Before the transformation, Query 1 returned 366 dates without enrichment. After the transformation, it returned 0 dates. This shows that the pipeline successfully enriched all missing records. Incremental processing in Step 1 prevents already enriched records from being processed again.
-- Query 2 returned 107 good days, which matches the count printed by Python.