# ADR 0002: The reporting tracker is built from rosters, not from reports

**Status:** Accepted

## Context
"Who hasn't reported?" can't be answered from report data, because a missing report leaves no row. Earlier attempts counted non-reporters as "businesses with zero turnover".

## Decision
- **Expected months** = roster × reference calendar, from the programme's official start to the earliest of programme end, exit month and the last complete month.
- **Leavers who never reported** are removed entirely, because they were never going to be chased.
- **Status:** **Reported** needs financials *and* jobs, with at least one employee (the owner). **Partial** has only one of them. **Not yet due** means the deadline hasn't passed. **Missing** means the deadline has passed with nothing reported.
- The deadline day is a **parameter** (`deadline_day`), because the policy value (15th or 20th) was still being confirmed.

## Consequences
- Reporting rate = Reported ÷ Due. Both counts are SME-months, which is stated in the KPI register.
- A Missing month never has a turnover value. This is enforced by the `missing_is_never_zero` check.
