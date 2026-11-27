-- gold.fact_sme_risk_monthly   (INTERNAL - operational early warning, never reported as impact)
-- Grain: participant x expected month.
-- Four indicators, each red (1), green (0) or not scoreable (NULL):
--   missed_reports   >= 2 of the last 3 expected months Missing/Partial          weight 3
--   turnover_decline avg turnover last 3 reported months < 80% of prior 3       weight 2
--   net_loss         latest reported net profit < 0                             weight 2
--   headcount_drop   employees < 80% of 3 months earlier                        weight 1
-- risk_score = weighted sum of red indicators; tier: >=5 Critical, >=3 High, >=1 Watch, else Low.
-- confidence = scoreable indicators / 4.
WITH t AS (
    SELECT
        r.participant_id, r.programme_id, r.period_key, r.period_start_date, r.report_status,
        f.turnover, f.net_profit, f.total_employees,
        CASE WHEN f.outlier_status = 'EXCLUDE' THEN NULL ELSE f.turnover END AS turnover_clean,
        ROW_NUMBER() OVER (PARTITION BY r.participant_id ORDER BY r.period_key) AS month_index
    FROM gold.fact_reporting_tracker r
    LEFT JOIN gold.fact_sme_month f
           ON f.participant_id = r.participant_id AND f.period_key = r.period_key
),
w AS (
    SELECT
        t.*,
        SUM(CASE WHEN report_status IN ('Missing', 'Partial') THEN 1 ELSE 0 END)
            OVER (PARTITION BY participant_id ORDER BY month_index ROWS BETWEEN 2 PRECEDING AND CURRENT ROW) AS missed_3m,
        COUNT(*)
            OVER (PARTITION BY participant_id ORDER BY month_index ROWS BETWEEN 2 PRECEDING AND CURRENT ROW) AS months_3m,
        AVG(turnover_clean)
            OVER (PARTITION BY participant_id ORDER BY month_index ROWS BETWEEN 2 PRECEDING AND CURRENT ROW) AS avg_t_recent,
        COUNT(turnover_clean)
            OVER (PARTITION BY participant_id ORDER BY month_index ROWS BETWEEN 2 PRECEDING AND CURRENT ROW) AS n_t_recent,
        AVG(turnover_clean)
            OVER (PARTITION BY participant_id ORDER BY month_index ROWS BETWEEN 5 PRECEDING AND 3 PRECEDING) AS avg_t_prior,
        COUNT(turnover_clean)
            OVER (PARTITION BY participant_id ORDER BY month_index ROWS BETWEEN 5 PRECEDING AND 3 PRECEDING) AS n_t_prior,
        LAG(total_employees, 3) OVER (PARTITION BY participant_id ORDER BY month_index) AS employees_3m_ago
    FROM t
),
ind AS (
    SELECT
        w.*,
        CASE WHEN months_3m < 3 THEN NULL WHEN missed_3m >= 2 THEN 1 ELSE 0 END                          AS ind_missed_reports,
        CASE WHEN n_t_recent < 2 OR n_t_prior < 2 OR avg_t_prior <= 0 THEN NULL
             WHEN avg_t_recent < 0.8 * avg_t_prior THEN 1 ELSE 0 END                                     AS ind_turnover_decline,
        CASE WHEN net_profit IS NULL THEN NULL WHEN net_profit < 0 THEN 1 ELSE 0 END                     AS ind_net_loss,
        CASE WHEN total_employees IS NULL OR employees_3m_ago IS NULL OR employees_3m_ago = 0 THEN NULL
             WHEN total_employees < 0.8 * employees_3m_ago THEN 1 ELSE 0 END                             AS ind_headcount_drop
    FROM w
),
scored AS (
    SELECT
        ind.*,
        3 * COALESCE(ind_missed_reports, 0) + 2 * COALESCE(ind_turnover_decline, 0)
      + 2 * COALESCE(ind_net_loss, 0)       + 1 * COALESCE(ind_headcount_drop, 0)                        AS risk_score,
        (CASE WHEN ind_missed_reports   IS NULL THEN 0 ELSE 1 END
       + CASE WHEN ind_turnover_decline IS NULL THEN 0 ELSE 1 END
       + CASE WHEN ind_net_loss         IS NULL THEN 0 ELSE 1 END
       + CASE WHEN ind_headcount_drop   IS NULL THEN 0 ELSE 1 END) / 4.0                                 AS confidence
    FROM ind
)
SELECT
    participant_id, programme_id, period_key, period_start_date,
    ind_missed_reports, ind_turnover_decline, ind_net_loss, ind_headcount_drop,
    risk_score,
    CASE WHEN risk_score >= 5 THEN 'Critical' WHEN risk_score >= 3 THEN 'High'
         WHEN risk_score >= 1 THEN 'Watch' ELSE 'Low' END                                                AS risk_tier,
    CAST(confidence AS DECIMAL(4, 2))                                                                    AS confidence,
    CONCAT_WS(', ',
        CASE WHEN ind_missed_reports   = 1 THEN 'missed reports'   END,
        CASE WHEN ind_turnover_decline = 1 THEN 'turnover decline' END,
        CASE WHEN ind_net_loss         = 1 THEN 'net loss'         END,
        CASE WHEN ind_headcount_drop   = 1 THEN 'headcount drop'   END)                                  AS red_indicators,
    CASE WHEN period_key = ${last_complete_period_key} THEN TRUE ELSE FALSE END                          AS is_current
FROM scored
