-- severity: error
-- dimension: consistency
-- description: no resolved month uses a lower-ranked source when a higher-ranked source reported the same month
WITH fam_rules AS (
    SELECT DISTINCT programme_family FROM bronze.ref_source_precedence WHERE programme_family <> '*'
)
SELECT f.participant_id, f.period_key, f.source AS chosen, c.source AS better_source
FROM silver.sme_month_resolved f
JOIN silver.sme_month_candidates c
  ON c.participant_id = f.participant_id AND c.period_key = f.period_key AND c.source <> f.source
LEFT JOIN fam_rules fr ON fr.programme_family = f.programme_family
JOIN bronze.ref_source_precedence sp
  ON sp.source = c.source
 AND sp.programme_family = CASE WHEN fr.programme_family IS NULL THEN '*' ELSE f.programme_family END
WHERE sp.precedence_rank < f.precedence_rank
