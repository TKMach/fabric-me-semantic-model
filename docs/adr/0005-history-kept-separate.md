# ADR 0005: Annual history is a separate fact

**Status:** Accepted

## Context
Programmes from 2008–2016 only recorded annual totals. Loading them into the monthly fact as "December" values would inflate monthly averages and distort jobs and margin measures.

## Decision
- `fact_sme_annual` holds the annual totals, at participant × calendar year grain.
- Only the measures in the Annual history folder use it. **Turnover incl. Annual History** combines monthly and annual turnover into one series by year, from 2008.
- Net Jobs, Net Margin and all reporting measures never read annual history.

## Consequences
- An 18-year turnover trend is available without corrupting any monthly KPI.
- Users must slice the combined measure by year only. This is documented in the register's "watch out" column.
