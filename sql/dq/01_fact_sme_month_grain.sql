-- severity: error
-- dimension: uniqueness
-- description: fact_sme_month has exactly one report per SME per month (source precedence resolved every overlap)
SELECT participant_id, period_key, COUNT(*) AS n FROM gold.fact_sme_month GROUP BY participant_id, period_key HAVING COUNT(*) > 1
