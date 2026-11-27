-- gold.fact_reporting_tracker
-- Grain: participant x EXPECTED month. Built from the roster and the calendar, never from the reports,
-- so a month nobody reported still exists as a row.
--   Expected   = programme start month .. min(programme end, exit month, last complete month)
--   Not expected: annual-history programmes; leavers who never reported at all.
--   Status     : Reported (financials AND jobs) | Partial (one of them) | Not yet due | Missing
--   Due date   = day ${deadline_day} of the following month.
WITH months AS (
    SELECT date, period_key, period_label, year, month, day_number
    FROM gold.dim_date
    WHERE is_month_start
),
reported_any AS (
    SELECT participant_id, COUNT(*) AS n_reports FROM gold.fact_sme_month GROUP BY participant_id
),
roster AS (
    SELECT d.participant_id, d.programme_id, d.business_name, d.roster_status,
           p.start_period_key,
           p.end_period_key,
           COALESCE(YEAR(d.exit_date) * 100 + MONTH(d.exit_date), 999999) AS exit_key
    FROM gold.dim_participant d
    JOIN gold.dim_programme p ON p.programme_id = d.programme_id
    LEFT JOIN reported_any ra  ON ra.participant_id = d.participant_id
    WHERE p.reporting_mode = 'monthly'
      AND NOT (d.exit_date IS NOT NULL AND ra.participant_id IS NULL)     -- leavers who never reported
),
grid AS (
    SELECT r.*, m.date AS period_start_date, m.period_key, m.period_label,
           -- first day of the next month, as a day number, plus the deadline
           nm.day_number + ${deadline_day} - 1 AS due_day_number
    FROM roster r
    JOIN months m
      ON m.period_key BETWEEN r.start_period_key AND r.end_period_key
     AND m.period_key <= r.exit_key
     AND m.period_key <= ${last_complete_period_key}
    JOIN months nm
      ON nm.period_key = CASE WHEN m.month = 12 THEN (m.year + 1) * 100 + 1 ELSE m.period_key + 1 END
)
SELECT
    g.participant_id,
    g.programme_id,
    g.period_key,
    g.period_start_date,
    g.period_label,
    g.roster_status,
    f.source,
    COALESCE(f.has_financials, FALSE) AS has_financials,
    COALESCE(f.has_jobs, FALSE)       AS has_jobs,
    CASE
        WHEN f.has_financials AND f.has_jobs THEN 'Reported'
        WHEN f.has_financials OR  f.has_jobs THEN 'Partial'
        WHEN ${as_of_day_number} <= g.due_day_number THEN 'Not yet due'
        ELSE 'Missing'
    END AS report_status,
    CASE WHEN ${as_of_day_number} > g.due_day_number THEN TRUE ELSE FALSE END AS is_due,
    CASE WHEN NOT (COALESCE(f.has_financials, FALSE) AND COALESCE(f.has_jobs, FALSE))
              AND ${as_of_day_number} > g.due_day_number
         THEN ${as_of_day_number} - g.due_day_number END AS days_overdue
FROM grid g
LEFT JOIN gold.fact_sme_month f
       ON f.participant_id = g.participant_id
      AND f.period_key     = g.period_key
