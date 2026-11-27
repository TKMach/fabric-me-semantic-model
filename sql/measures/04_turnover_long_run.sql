-- measures.turnover_long_run
-- Reference implementation of DAX [Turnover incl. Annual History]: one continuous yearly series
-- from 2008 - annual history up to the year monthly reporting starts, monthly totals after.
WITH monthly AS (
    SELECT f.programme_id, CAST(FLOOR(f.period_key / 100) AS INT) AS year, SUM(f.turnover) AS turnover
    FROM gold.fact_sme_month f
    WHERE f.outlier_status <> 'EXCLUDE'
    GROUP BY f.programme_id, CAST(FLOOR(f.period_key / 100) AS INT)
),
annual AS (
    SELECT programme_id, year, SUM(annual_turnover) AS turnover
    FROM gold.fact_sme_annual
    GROUP BY programme_id, year
)
SELECT programme_id, year, turnover, 'annual history' AS basis FROM annual
UNION ALL
SELECT programme_id, year, turnover, 'monthly' AS basis FROM monthly
