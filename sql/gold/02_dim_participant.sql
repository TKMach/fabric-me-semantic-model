-- gold.dim_participant  (filter table)
-- Grain: one row per SME in a programme. Programme rosters are the source of truth for membership.
-- No personal data: no contact details, ID numbers or logins ever enter the model.
SELECT
    ro.participant_id,
    ro.programme_id,
    ro.business_name,
    ro.roster_status,                       -- Active / Exited / Historical
    ro.exit_date,
    ro.women_owned,
    ro.youth_owned,
    ro.black_owned,
    ro.disability_owned
FROM bronze.ref_roster ro
LEFT JOIN bronze.ref_exclusions x ON x.participant_id = ro.participant_id
WHERE x.participant_id IS NULL
