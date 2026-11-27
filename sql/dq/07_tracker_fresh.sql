-- severity: error
-- dimension: freshness
-- description: the tracker reaches the last complete month (a green refresh is not proof of fresh data)
SELECT MAX(period_key) AS latest_expected_month
FROM gold.fact_reporting_tracker
HAVING MAX(period_key) < ${last_complete_period_key}
