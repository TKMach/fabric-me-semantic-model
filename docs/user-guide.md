# User guide: asking the model questions

## Three ways to connect
1. **Excel**: in the workspace, open the semantic model → **Analyze in Excel**. This gives you a live pivot table.
2. **Your own Power BI report**: Create → *Pick a published semantic model*.
3. **The M&E dashboard app**: ready-made pages for everyday use.

## Two habits that prevent wrong answers
- Use **measures** (calculator icon) for totals and rates, never raw columns.
- Filter on **`include_in_reporting = True`**. This removes test and internal programmes.

## Question cookbook

| # | Question | Rows | Columns | Values | Filters |
|---|---|---|---|---|---|
| 1 | Each programme's turnover by quarter this year | Programme hierarchy | dim_date → year_quarter | Turnover | year = 2026 |
| 2 | One funder's programmes by financial year | Programme hierarchy (expand funder) | dim_date → fin_year | Turnover, Net Jobs | funder |
| 3 | How many jobs did one cohort add? | business_name | | Net Jobs, Net Permanent Jobs (Period) | programme_name |
| 4 | Which programmes are most profitable? | Programme hierarchy | | Net Profit, Net Margin, Profitable SMEs (Latest) | fin_year |
| 5 | How do women-owned SMEs compare? | women_owned | | Turnover, Avg Monthly Turnover per SME | programme_name |
| 6 | Who hasn't reported for October? | business_name | | Tracker Missing, Tracker Partial | period_label = Oct 2026 |
| 7 | Reporting rate by month | programme_name | period_label | Tracker Reporting Rate | roster_status = Active |
| 8 | Which SMEs are Critical or High risk, and why? | business_name, red_indicators | | SMEs Assessed | is_current = True, risk_tier |
| 9 | A programme's WAGR, and who drives it | business_name | | WAGR Contribution, WAGR | programme_name |
| 10 | Long-run turnover since 2008 | programme_name | dim_date → year | Turnover incl. Annual History | |

## Rules applied before data reaches the model
- **One source per SME per month**, chosen using the ranked list for its programme family (`ref_source_precedence`).
- **Programme rosters decide membership.** Leavers count until their exit month. Leavers who never reported aren't expected at all.
- **Each programme counts from its official start**, and ends at its official end.
- **A report is complete only with financials and jobs.** Total employees must be at least 1, the owner. A 0 or blank means jobs are missing.
- **Missing is never zero.** An unreported month shows as missing, not as R0.
- **Outliers:** at 10× or more the SME's own median, the month is excluded from totals. Between 4× and 10×, it's kept but flagged for review.
- **Older income-only cohorts:** income is used where turnover is blank or 0.
- **Financial year:** February to January.
- **Annual history (2008–2016)** is kept separate from the monthly measures.
