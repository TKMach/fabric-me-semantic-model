-- measures.net_jobs_programme
-- Reference implementation of DAX [Net Jobs]: per SME, last minus first reported total headcount
-- (months with jobs only), summed over the SMEs in the selection.
WITH j AS (
    SELECT f.participant_id, f.programme_id, f.period_key, f.total_employees,
           ROW_NUMBER() OVER (PARTITION BY f.participant_id ORDER BY f.period_key)      AS rn_first,
           ROW_NUMBER() OVER (PARTITION BY f.participant_id ORDER BY f.period_key DESC) AS rn_last
    FROM gold.fact_sme_month f
    WHERE f.has_jobs
)
SELECT
    j.programme_id,
    COUNT(DISTINCT j.participant_id)                                              AS smes_with_jobs,
    SUM(CASE WHEN rn_last = 1 THEN total_employees ELSE 0 END)
  - SUM(CASE WHEN rn_first = 1 THEN total_employees ELSE 0 END)                   AS net_jobs
FROM j
JOIN gold.dim_programme p ON p.programme_id = j.programme_id
WHERE p.include_in_reporting
GROUP BY j.programme_id
