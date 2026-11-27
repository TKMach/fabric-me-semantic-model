-- severity: error
-- dimension: consistency
-- description: per programme, WAGR (sum of contributions) equals aggregate growth SUM(latest)/SUM(baseline) - 1
SELECT programme_id, wagr, aggregate_growth
FROM measures.wagr_programme
WHERE ABS(wagr - aggregate_growth) > 0.0001
