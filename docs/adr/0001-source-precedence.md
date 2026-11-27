# ADR 0001: Source precedence is reference data, not code

**Status:** Accepted

## Context
The same SME-month can arrive from up to five systems: an M&E platform, a new portal, a legacy portal, a survey tool and a late-reporting tool. The values often differ. Each programme family trusts a different system. Before this decision, the choice was made inside individual reports, so two reports could disagree about one business's turnover.

## Decision
- `ref_source_precedence` holds a **ranked source list per programme family**, plus a `*` default list for families without their own.
- Silver keeps **exactly one report per SME-month**: the lowest rank, with the latest submission breaking ties.
- A source that's missing from a family's list ranks **99 (last)**. It isn't dropped, so data is never lost silently.
- `n_candidate_sources` is kept on every row, so overlaps stay visible and auditable.

## Consequences
- Changing which source wins for a family is a reviewed change to one table, not to the SQL.
- A DQ check (`precedence_respected`) and an independent Python recomputation in the tests both prove that the winning source really is the highest-ranked one.
