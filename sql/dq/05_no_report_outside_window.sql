-- severity: error
-- dimension: validity
-- description: every reported month falls inside the programme window and before the SME's exit
SELECT f.participant_id, f.period_key
FROM gold.fact_sme_month f
JOIN gold.dim_programme p   ON p.programme_id = f.programme_id
JOIN gold.dim_participant d ON d.participant_id = f.participant_id
WHERE f.period_key < p.start_period_key
   OR f.period_key > p.end_period_key
   OR (d.exit_date IS NOT NULL AND f.period_key > YEAR(d.exit_date) * 100 + MONTH(d.exit_date))
