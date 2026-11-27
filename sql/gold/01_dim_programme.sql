-- gold.dim_programme  (filter table)
-- Grain: one row per programme / cohort. Hierarchy: Funder -> Family -> Programme.
-- Test and internal programmes are FLAGGED (include_in_reporting = false), never deleted.
SELECT
    programme_id,
    programme_name,
    programme_family,
    funder,
    CONCAT(funder, ' > ', programme_family, ' > ', programme_name) AS programme_path,
    start_date,
    end_date,
    YEAR(start_date) * 100 + MONTH(start_date)                     AS start_period_key,
    YEAR(end_date) * 100 + MONTH(end_date)                         AS end_period_key,
    reporting_mode,
    turnover_from_income,
    include_in_reporting
FROM bronze.ref_programmes
