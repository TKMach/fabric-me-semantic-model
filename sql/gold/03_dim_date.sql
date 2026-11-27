-- gold.dim_date  (filter table)
-- Grain: one row per day. Financial year runs February to January (FY2026/27 = Feb 2026 - Jan 2027).
SELECT
    CAST(date AS DATE) AS date,
    year, quarter, year_quarter, month,
    period_key, period_label,
    fin_year, fin_quarter,
    is_month_start, day_number
FROM bronze.ref_calendar
