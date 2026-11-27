-- silver.sme_month_candidates
-- Every monthly report from every reporting system, conformed to one schema.
-- Grain: source x participant x period (the same SME-month can appear in several systems).
-- No business rules here - precedence, windows and fallbacks are applied in sme_month_resolved.
SELECT 'mne_platform' AS source,
       CAST(participant_id AS VARCHAR(20))      AS participant_id,
       CAST(period_key AS INT)                  AS period_key,
       CAST(turnover AS DECIMAL(18, 2))         AS turnover,
       CAST(income AS DECIMAL(18, 2))           AS income,
       CAST(expenses AS DECIMAL(18, 2))         AS expenses,
       CAST(net_profit AS DECIMAL(18, 2))       AS net_profit,
       CAST(total_employees AS INT)             AS total_employees,
       CAST(permanent_employees AS INT)         AS permanent_employees,
       CAST(submitted_at AS DATE)               AS submitted_at
FROM bronze.src_mne_platform
UNION ALL
SELECT 'new_portal' AS source,
       CAST(participant_id AS VARCHAR(20))      AS participant_id,
       CAST(period_key AS INT)                  AS period_key,
       CAST(turnover AS DECIMAL(18, 2))         AS turnover,
       CAST(income AS DECIMAL(18, 2))           AS income,
       CAST(expenses AS DECIMAL(18, 2))         AS expenses,
       CAST(net_profit AS DECIMAL(18, 2))       AS net_profit,
       CAST(total_employees AS INT)             AS total_employees,
       CAST(permanent_employees AS INT)         AS permanent_employees,
       CAST(submitted_at AS DATE)               AS submitted_at
FROM bronze.src_new_portal
UNION ALL
SELECT 'legacy_portal' AS source,
       CAST(participant_id AS VARCHAR(20))      AS participant_id,
       CAST(period_key AS INT)                  AS period_key,
       CAST(turnover AS DECIMAL(18, 2))         AS turnover,
       CAST(income AS DECIMAL(18, 2))           AS income,
       CAST(expenses AS DECIMAL(18, 2))         AS expenses,
       CAST(net_profit AS DECIMAL(18, 2))       AS net_profit,
       CAST(total_employees AS INT)             AS total_employees,
       CAST(permanent_employees AS INT)         AS permanent_employees,
       CAST(submitted_at AS DATE)               AS submitted_at
FROM bronze.src_legacy_portal
UNION ALL
SELECT 'survey_tool' AS source,
       CAST(participant_id AS VARCHAR(20))      AS participant_id,
       CAST(period_key AS INT)                  AS period_key,
       CAST(turnover AS DECIMAL(18, 2))         AS turnover,
       CAST(income AS DECIMAL(18, 2))           AS income,
       CAST(expenses AS DECIMAL(18, 2))         AS expenses,
       CAST(net_profit AS DECIMAL(18, 2))       AS net_profit,
       CAST(total_employees AS INT)             AS total_employees,
       CAST(permanent_employees AS INT)         AS permanent_employees,
       CAST(submitted_at AS DATE)               AS submitted_at
FROM bronze.src_survey_tool
UNION ALL
SELECT 'late_tool' AS source,
       CAST(participant_id AS VARCHAR(20))      AS participant_id,
       CAST(period_key AS INT)                  AS period_key,
       CAST(turnover AS DECIMAL(18, 2))         AS turnover,
       CAST(income AS DECIMAL(18, 2))           AS income,
       CAST(expenses AS DECIMAL(18, 2))         AS expenses,
       CAST(net_profit AS DECIMAL(18, 2))       AS net_profit,
       CAST(total_employees AS INT)             AS total_employees,
       CAST(permanent_employees AS INT)         AS permanent_employees,
       CAST(submitted_at AS DATE)               AS submitted_at
FROM bronze.src_late_tool
