-- measures.reporting_rate_programme_month
-- Reference implementation of DAX [Tracker Reporting Rate] at programme x month grain.
-- Reporting rate = SME-months fully reported (financials AND jobs) / SME-months past their deadline.
SELECT
    t.programme_id,
    t.period_key,
    COUNT(*)                                                                     AS expected_months,
    SUM(CASE WHEN t.is_due THEN 1 ELSE 0 END)                                    AS due_months,
    SUM(CASE WHEN t.is_due AND t.report_status = 'Reported' THEN 1 ELSE 0 END)   AS reported_due_months,
    SUM(CASE WHEN t.report_status = 'Missing' THEN 1 ELSE 0 END)                 AS missing_months,
    SUM(CASE WHEN t.report_status = 'Partial' THEN 1 ELSE 0 END)                 AS partial_months,
    CAST(SUM(CASE WHEN t.is_due AND t.report_status = 'Reported' THEN 1 ELSE 0 END) AS DOUBLE)
        / NULLIF(SUM(CASE WHEN t.is_due THEN 1 ELSE 0 END), 0)                   AS reporting_rate
FROM gold.fact_reporting_tracker t
JOIN gold.dim_programme p ON p.programme_id = t.programme_id
WHERE p.include_in_reporting
GROUP BY t.programme_id, t.period_key
