-- severity: error
-- dimension: completeness
-- description: every fact row resolves to a participant and a programme in the filter tables
SELECT f.participant_id, f.period_key
FROM gold.fact_sme_month f
LEFT JOIN gold.dim_participant d ON d.participant_id = f.participant_id
LEFT JOIN gold.dim_programme p   ON p.programme_id   = f.programme_id
WHERE d.participant_id IS NULL OR p.programme_id IS NULL
