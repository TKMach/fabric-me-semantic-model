-- severity: error
-- dimension: consistency
-- description: a Missing or Not-yet-due month has no turnover value at all - it is never shown as R0
SELECT t.participant_id, t.period_key
FROM gold.fact_reporting_tracker t
JOIN gold.fact_sme_month f ON f.participant_id = t.participant_id AND f.period_key = t.period_key
WHERE t.report_status IN ('Missing', 'Not yet due') AND f.turnover IS NOT NULL
