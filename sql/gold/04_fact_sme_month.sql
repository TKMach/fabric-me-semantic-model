-- gold.fact_sme_month
-- Grain: participant x period (one resolved report). Start here for most questions.
-- Adds completeness flags and the outlier rule:
--   ratio = turnover / the SME's own median turnover
--   ratio >= 10  -> outlier_status 'EXCLUDE' (kept in the table, excluded by every measure)
--   ratio >= 4   -> outlier_status 'REVIEW'  (counted, but flagged for the M&E team)
WITH med AS (
    SELECT participant_id,
           PERCENTILE_CONT(0.5) WITHIN GROUP (ORDER BY turnover) AS median_turnover
    FROM silver.sme_month_resolved
    WHERE turnover > 0
    GROUP BY participant_id
)
SELECT
    r.participant_id,
    r.programme_id,
    r.period_key,
    MAKE_DATE(CAST(FLOOR(r.period_key / 100) AS INT), CAST(r.period_key % 100 AS INT), 1) AS period_start_date,   -- relates to dim_date[date]
    r.source,
    r.n_candidate_sources,
    r.turnover,
    r.turnover_basis,
    r.income,
    r.expenses,
    r.net_profit,
    r.total_employees,
    r.permanent_employees,
    CASE WHEN r.turnover IS NOT NULL OR r.income IS NOT NULL THEN TRUE ELSE FALSE END AS has_financials,
    CASE WHEN r.total_employees >= 1 THEN TRUE ELSE FALSE END                         AS has_jobs,     -- owner counts: 0/blank = jobs missing
    CASE WHEN r.net_profit > 0 THEN TRUE WHEN r.net_profit IS NULL THEN NULL ELSE FALSE END AS is_profitable,
    CAST(r.turnover / NULLIF(m.median_turnover, 0) AS DECIMAL(18, 2))                AS turnover_to_median,
    CASE
        WHEN r.turnover / NULLIF(m.median_turnover, 0) >= 10 THEN 'EXCLUDE'
        WHEN r.turnover / NULLIF(m.median_turnover, 0) >= 4  THEN 'REVIEW'
        ELSE 'OK'
    END                                                                              AS outlier_status
FROM silver.sme_month_resolved r
LEFT JOIN med m ON m.participant_id = r.participant_id
