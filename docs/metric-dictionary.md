# Metric dictionary (KPI Definition Register)

> Generated from [`semantic/metrics.yml`](../semantic/metrics.yml) by `make docs`. Do not edit by hand.
> DAX lives in [`semantic/measures.dax`](../semantic/measures.dax); SQL reference implementations are linked where they exist.

## Programme and SMEs

| Measure | Definition | Source | Owner | Refresh | Used in | Watch out |
|---|---|---|---|---|---|---|
| **SMEs Supported** | SMEs in the selected programmes, all roster statuses and years | Programme rosters | M&E | Nightly | Model only | Includes leavers and past cohorts |
| **Active SMEs** | SMEs on the current active roster | Programme rosters | Programme teams (confirm) | When rosters change | Model only | Rosters are the source of truth over system status |
| **Reporting SMEs** | SMEs with at least one resolved report in the selection | All reporting systems (precedence-resolved) | M&E | Nightly | SME Performance |  |
| **% Women-owned** | Share of SMEs that are women-owned, where ownership was captured | Participant profile | Programme teams (confirm) | Nightly | Model only | Not-captured SMEs are excluded from the base |

## Financial

| Measure | Definition | Source | Owner | Refresh | Used in | Watch out |
|---|---|---|---|---|---|---|
| **Turnover** ([sql](../sql/measures/04_turnover_long_run.sql)) | Sum of reported turnover, excluding months flagged EXCLUDE as outliers | All reporting systems (precedence-resolved) | M&E | Nightly | SME Performance, Impact | Legacy income-only cohorts use income as turnover (turnover_basis = income) |
| **Net Profit** | Sum of reported net profit (outlier months excluded) | All reporting systems (precedence-resolved) | M&E | Nightly | SME Performance |  |
| **Total Income** | Sum of reported income (outlier months excluded) | All reporting systems (precedence-resolved) | M&E | Nightly | SME Performance |  |
| **Total Expenses** | Sum of reported expenses (outlier months excluded) | All reporting systems (precedence-resolved) | M&E | Nightly | SME Performance |  |
| **Net Margin** | Net profit / turnover, over months where BOTH were reported | All reporting systems (precedence-resolved) | M&E | Nightly | SME Performance | Months with only one of the two are left out of both numerator and denominator |
| **Avg Monthly Turnover per SME** | Turnover / number of SME-months with turnover reported | All reporting systems (precedence-resolved) | M&E | Nightly | Model only |  |
| **Profitable SMEs (Latest)** | SMEs whose most recent reported net profit is above zero | All reporting systems (precedence-resolved) | M&E | Nightly | Model only |  |

## Jobs

| Measure | Definition | Source | Owner | Refresh | Used in | Watch out |
|---|---|---|---|---|---|---|
| **Net Jobs** ([sql](../sql/measures/02_net_jobs_programme.sql)) | Per SME, last minus first reported total headcount in the selection; summed over SMEs | All reporting systems (precedence-resolved) | M&E | Nightly | SME Performance | Months with total_employees 0 or blank count as jobs missing, not as zero jobs |
| **Net Permanent Jobs (Period)** | As Net Jobs, permanent staff only | All systems except the new portal (no permanent-employees question) | M&E | Nightly | SME Performance | New-portal cohorts show blank until the question is added |
| **Employees (Latest)** | Total employees at each SME's latest report with jobs, summed | All reporting systems (precedence-resolved) | M&E | Nightly | SME Performance |  |
| **Employees (Active SMEs)** | Employees (Latest) for SMEs on the active roster - use for headlines | All reporting systems (precedence-resolved) | M&E | Nightly | SME Performance |  |

## Reporting

| Measure | Definition | Source | Owner | Refresh | Used in | Watch out |
|---|---|---|---|---|---|---|
| **Tracker Expected** | SME-months expected, from roster and calendar (not from reports) | Reporting tracker | M&E | Nightly | Missing Reporters | Counts months, not SMEs |
| **Tracker Due** | Expected SME-months whose deadline has passed | Reporting tracker | M&E | Nightly | Missing Reporters |  |
| **Tracker Reported** | Due SME-months with financials AND jobs reported | Reporting tracker | M&E | Nightly | Missing Reporters |  |
| **Tracker Missing** | Past-deadline SME-months with nothing reported | Reporting tracker | M&E | Nightly | Missing Reporters |  |
| **Tracker Partial** | SME-months with only financials or only jobs | Reporting tracker | M&E | Nightly | Missing Reporters |  |
| **Tracker Not Yet Due** | Not reported, deadline not yet passed | Reporting tracker | M&E | Nightly | Missing Reporters | Becomes Missing the day after the deadline |
| **Tracker Reporting Rate** ([sql](../sql/measures/01_reporting_rate_programme_month.sql)) | Tracker Reported / Tracker Due | Reporting tracker | M&E | Nightly | Missing Reporters | Deadline day is a parameter (deadline_day) - confirm the policy value |
| **SMEs with Missing Reports** | SMEs with at least one Missing or Partial month in the selection | Reporting tracker | M&E | Nightly | Missing Reporters | Counts SMEs, not months |

## Risk (internal)

| Measure | Definition | Source | Owner | Refresh | Used in | Watch out |
|---|---|---|---|---|---|---|
| **SMEs Assessed** | SMEs with a risk score in the selection | Risk score | M&E with programme managers | Nightly; locked monthly after sign-off | SME Risk | Filter to one month (is_current); internal follow-up only, never reported as impact |
| **Critical SMEs** | SMEs in the Critical tier (score >= 5) | Risk score | M&E with programme managers | Nightly | SME Risk |  |
| **High Risk SMEs** | SMEs in the High tier (score 3-4) | Risk score | M&E with programme managers | Nightly | SME Risk |  |
| **Avg Confidence** | Average share of the four indicators that could be scored | Risk score | M&E | Nightly | SME Risk | Low confidence = little data, not low risk |

## Impact

| Measure | Definition | Source | Owner | Refresh | Used in | Watch out |
|---|---|---|---|---|---|---|
| **WAGR** ([sql](../sql/measures/03_wagr_programme.sql)) | Baseline-weighted average revenue growth = SUM(latest) / SUM(baseline) - 1 | All reporting systems (precedence-resolved) | M&E | Nightly | Impact | Late reports after a steering committee can move the figure; snapshot before presenting |
| **WAGR Contribution** ([sql](../sql/measures/03_wagr_programme.sql)) | An SME's share of WAGR in the current selection; contributions sum to WAGR | All reporting systems (precedence-resolved) | M&E | Nightly | Impact |  |
| **Median Growth** | Median SME revenue growth from baseline to latest | All reporting systems (precedence-resolved) | M&E | Nightly | Impact |  |
| **Net Permanent Jobs (Impact)** | Last minus first permanent headcount for SMEs in the impact method | All reporting systems (precedence-resolved) | M&E | Nightly | Impact |  |

## Annual history

| Measure | Definition | Source | Owner | Refresh | Used in | Watch out |
|---|---|---|---|---|---|---|
| **Annual Turnover (History)** | Annual turnover from before monthly reporting existed, by calendar year | Legacy annual records | M&E | Nightly | Model only | Not included in Net Jobs, Net Margin or any reporting measure |
| **Turnover incl. Annual History** ([sql](../sql/measures/04_turnover_long_run.sql)) | Monthly turnover plus annual history - one continuous yearly series from 2008 | All reporting systems (precedence-resolved) | M&E | Nightly | Model only | Slice by dim_date year only |
