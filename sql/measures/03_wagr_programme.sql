-- measures.wagr_programme
-- Reference implementation of DAX [WAGR]: sum of SME contributions, with the identity check alongside.
SELECT
    programme_id,
    COUNT(*)                                                    AS smes_in_method,
    SUM(wagr_contribution)                                      AS wagr,
    SUM(latest_turnover) / SUM(baseline_turnover) - 1           AS aggregate_growth,   -- must equal wagr
    PERCENTILE_CONT(0.5) WITHIN GROUP (ORDER BY growth)         AS median_growth,
    SUM(net_permanent_jobs)                                     AS net_permanent_jobs
FROM gold.fact_sme_impact
GROUP BY programme_id
