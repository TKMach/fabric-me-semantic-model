-- gold.fact_sme_annual
-- Grain: participant x calendar year. Annual totals from before monthly reporting existed.
-- Kept separate from fact_sme_month: annual and monthly values must never be summed together by accident.
SELECT
    a.participant_id,
    d.programme_id,
    CAST(a.year AS INT)                         AS year,
    MAKE_DATE(CAST(a.year AS INT), 1, 1)        AS year_start_date,   -- relates to dim_date[date]; slice by year only
    CAST(a.annual_turnover AS DECIMAL(18, 2))   AS annual_turnover,
    CAST(a.annual_net_profit AS DECIMAL(18, 2)) AS annual_net_profit
FROM bronze.legacy_annual a
JOIN gold.dim_participant d ON d.participant_id = a.participant_id
