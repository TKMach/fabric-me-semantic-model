-- severity: error
-- dimension: validity
-- description: no test entry from the exclusions list appears in any gold table
SELECT x.participant_id, 'dim_participant' AS found_in FROM bronze.ref_exclusions x JOIN gold.dim_participant d ON d.participant_id = x.participant_id
UNION ALL
SELECT x.participant_id, 'fact_sme_month' FROM bronze.ref_exclusions x JOIN gold.fact_sme_month f ON f.participant_id = x.participant_id
UNION ALL
SELECT x.participant_id, 'fact_reporting_tracker' FROM bronze.ref_exclusions x JOIN gold.fact_reporting_tracker t ON t.participant_id = x.participant_id
