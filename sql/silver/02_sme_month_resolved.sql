-- silver.sme_month_resolved
-- Grain: participant x period - exactly ONE report per SME per month.
--
-- Rules (docs/adr/0001-source-precedence.md):
--   1. Source precedence is data, not code: bronze.ref_source_precedence holds a ranked source list per
--      programme family, with '*' as the default list for families that have none of their own.
--      A source missing from a family's list ranks last (99) rather than being dropped.
--   2. Only months inside the participant's window count: programme start .. programme end / exit month.
--   3. Test entries (bronze.ref_exclusions) never reach the model.
--   4. Cohorts flagged turnover_from_income recorded revenue as income: use income where turnover is blank or 0.
WITH fam_rules AS (
    SELECT DISTINCT programme_family FROM bronze.ref_source_precedence WHERE programme_family <> '*'
),
c AS (
    SELECT
        c.*,
        ro.programme_id,
        p.programme_family,
        p.turnover_from_income,
        YEAR(p.start_date) * 100 + MONTH(p.start_date)                           AS start_key,
        YEAR(p.end_date) * 100 + MONTH(p.end_date)                               AS end_key,
        COALESCE(YEAR(ro.exit_date) * 100 + MONTH(ro.exit_date), 999999)         AS exit_key,
        COALESCE(sp.precedence_rank, 99)                                         AS precedence_rank
    FROM silver.sme_month_candidates c
    JOIN bronze.ref_roster ro        ON ro.participant_id = c.participant_id
    JOIN bronze.ref_programmes p     ON p.programme_id   = ro.programme_id
    LEFT JOIN fam_rules fr           ON fr.programme_family = p.programme_family
    LEFT JOIN bronze.ref_source_precedence sp
           ON sp.source = c.source
          AND sp.programme_family = CASE WHEN fr.programme_family IS NULL THEN '*' ELSE p.programme_family END
    LEFT JOIN bronze.ref_exclusions x ON x.participant_id = c.participant_id
    WHERE x.participant_id IS NULL
),
ranked AS (
    SELECT
        c.*,
        ROW_NUMBER() OVER (PARTITION BY c.participant_id, c.period_key
                           ORDER BY c.precedence_rank, c.submitted_at DESC) AS rn,
        COUNT(*)     OVER (PARTITION BY c.participant_id, c.period_key)     AS n_candidate_sources
    FROM c
    WHERE c.period_key BETWEEN c.start_key AND c.end_key
      AND c.period_key <= c.exit_key
)
SELECT
    participant_id,
    programme_id,
    programme_family,
    period_key,
    source,
    precedence_rank,
    n_candidate_sources,
    CASE WHEN turnover_from_income AND (turnover IS NULL OR turnover = 0) AND income IS NOT NULL THEN income ELSE turnover END AS turnover,
    CASE WHEN turnover_from_income AND (turnover IS NULL OR turnover = 0) AND income IS NOT NULL THEN 'income' ELSE 'turnover' END AS turnover_basis,
    income,
    expenses,
    net_profit,
    total_employees,
    permanent_employees,
    submitted_at
FROM ranked
WHERE rn = 1
