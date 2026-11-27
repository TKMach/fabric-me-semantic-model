# Semantic model: SM_ME_Reporting

## Relationships (all single-direction, many-to-one, filter flows from dimension to fact)

| From (many) | To (one) | Key |
|---|---|---|
| fact_sme_month | dim_participant | participant_id |
| fact_sme_month | dim_date | period_start_date → date |
| fact_reporting_tracker | dim_participant | participant_id |
| fact_reporting_tracker | dim_date | period_start_date → date |
| fact_sme_risk_monthly | dim_participant | participant_id |
| fact_sme_risk_monthly | dim_date | period_start_date → date |
| fact_sme_impact | dim_participant | participant_id |
| fact_sme_annual | dim_participant | participant_id |
| fact_sme_annual | dim_date | year_start_date → date (slice by year only) |
| dim_participant | dim_programme | programme_id |

There are no bidirectional relationships. Bidirectional filters were the cause of a real reporting bug on the previous model, so cross-table logic lives in measures instead.

## Hierarchy and display folders

- **Programme hierarchy** on `dim_programme`: Funder → Family → Programme.
- **Measure folders** match `semantic/metrics.yml`: Programme and SMEs, Financial, Jobs, Reporting, Risk (internal), Impact and Annual history.
- **Raw numeric columns on facts are hidden.** Users only see measures, which enforces "always use the measures, never raw columns".

## Access

| Role | Can |
|---|---|
| M&E team | Change the model and the definitions |
| Management, programme teams | Build reports and pivots on the model (Build permission); can't change definitions |
| Risk pages | Internal only; the risk score is never reported as impact |

The model holds no personal data: no contact details, ID numbers or logins (POPIA).
