-- severity: error
-- dimension: uniqueness
-- description: fact_reporting_tracker has one row per SME per expected month
SELECT participant_id, period_key, COUNT(*) AS n FROM gold.fact_reporting_tracker GROUP BY participant_id, period_key HAVING COUNT(*) > 1
