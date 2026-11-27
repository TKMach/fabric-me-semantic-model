-- gold.fact_sme_impact
-- Grain: participant (per programme). Funder-style impact method:
--   baseline turnover = average of the SME's FIRST 3 clean reported months in the programme
--   latest turnover   = average of its LAST 3 clean reported months
--   growth            = latest / baseline - 1
--   weight            = baseline / sum of baselines in the programme
--   WAGR contribution = weight x growth      ->  programme WAGR = SUM(contribution)
--   (identity: WAGR == SUM(latest) / SUM(baseline) - 1, asserted in tests)
-- Eligible: reporting programmes, >= 6 clean turnover months, baseline > 0.
WITH clean AS (
    SELECT f.participant_id, f.programme_id, f.period_key, f.turnover, f.permanent_employees,
           ROW_NUMBER() OVER (PARTITION BY f.participant_id ORDER BY f.period_key)      AS rn_asc,
           ROW_NUMBER() OVER (PARTITION BY f.participant_id ORDER BY f.period_key DESC) AS rn_desc,
           COUNT(*)     OVER (PARTITION BY f.participant_id)                            AS n_months
    FROM gold.fact_sme_month f
    JOIN gold.dim_programme p ON p.programme_id = f.programme_id
    WHERE p.include_in_reporting
      AND f.outlier_status <> 'EXCLUDE'
      AND f.turnover IS NOT NULL
),
perm AS (
    SELECT participant_id,
           MIN(period_key) AS first_key,
           MAX(period_key) AS last_key
    FROM gold.fact_sme_month
    WHERE permanent_employees IS NOT NULL
    GROUP BY participant_id
),
sme AS (
    SELECT participant_id, programme_id,
           MAX(n_months)                                        AS clean_months,
           AVG(CASE WHEN rn_asc  <= 3 THEN turnover END)        AS baseline_turnover,
           AVG(CASE WHEN rn_desc <= 3 THEN turnover END)        AS latest_turnover
    FROM clean
    WHERE n_months >= 6
    GROUP BY participant_id, programme_id
    HAVING AVG(CASE WHEN rn_asc <= 3 THEN turnover END) > 0
)
SELECT
    s.participant_id,
    s.programme_id,
    s.clean_months,
    CAST(s.baseline_turnover AS DECIMAL(18, 2))                                   AS baseline_turnover,
    CAST(s.latest_turnover   AS DECIMAL(18, 2))                                   AS latest_turnover,
    s.latest_turnover / s.baseline_turnover - 1                                   AS growth,
    CASE WHEN s.latest_turnover / s.baseline_turnover - 1 < 0    THEN 'Declining'
         WHEN s.latest_turnover / s.baseline_turnover - 1 < 0.10 THEN 'Stable'
         WHEN s.latest_turnover / s.baseline_turnover - 1 < 0.50 THEN 'Growing'
         ELSE 'High growth' END                                                   AS growth_band,
    s.baseline_turnover / SUM(s.baseline_turnover) OVER (PARTITION BY s.programme_id) AS weight,
    (s.baseline_turnover / SUM(s.baseline_turnover) OVER (PARTITION BY s.programme_id))
        * (s.latest_turnover / s.baseline_turnover - 1)                           AS wagr_contribution,
    pl.permanent_employees - pf.permanent_employees                               AS net_permanent_jobs
FROM sme s
LEFT JOIN perm pk ON pk.participant_id = s.participant_id
LEFT JOIN gold.fact_sme_month pf ON pf.participant_id = s.participant_id AND pf.period_key = pk.first_key
LEFT JOIN gold.fact_sme_month pl ON pl.participant_id = s.participant_id AND pl.period_key = pk.last_key
