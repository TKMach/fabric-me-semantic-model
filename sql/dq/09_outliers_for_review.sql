-- severity: warn
-- dimension: validity
-- description: months flagged REVIEW (4-10x the SME's median turnover) awaiting an M&E decision
SELECT participant_id, period_key, turnover, turnover_to_median FROM gold.fact_sme_month WHERE outlier_status = 'REVIEW'
