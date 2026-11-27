"""A check that has never been seen to fail is not a control: corrupt Gold on purpose and expect the gate to catch it."""


def _failed(m):
    return {c.name for c in m.checks() if not c.passed}


def test_duplicate_sme_month_is_caught(fresh):
    fresh.con.execute("INSERT INTO gold.fact_sme_month SELECT * FROM gold.fact_sme_month LIMIT 1")
    assert "fact_sme_month_grain" in _failed(fresh)


def test_zero_filled_missing_month_is_caught(fresh):
    pk, mk = fresh.q("""SELECT participant_id, period_key FROM gold.fact_reporting_tracker
                        WHERE report_status = 'Missing' LIMIT 1""")[0]
    fresh.con.execute(f"""INSERT INTO gold.fact_sme_month (participant_id, period_key, turnover, outlier_status)
                          VALUES ('{pk}', {mk}, 0, 'OK')""")
    assert "missing_is_never_zero" in _failed(fresh)


def test_wrong_source_winning_is_caught(fresh):
    fresh.con.execute("""UPDATE silver.sme_month_resolved SET precedence_rank = 99
                         WHERE rowid = (SELECT MIN(rowid) FROM silver.sme_month_resolved WHERE n_candidate_sources > 1)""")
    assert "precedence_respected" in _failed(fresh)


def test_test_entry_leaking_is_caught(fresh):
    fresh.con.execute("""INSERT INTO gold.dim_participant (participant_id, programme_id, business_name)
                         SELECT participant_id, 'TEST', 'leak' FROM bronze.ref_exclusions LIMIT 1""")
    assert "test_entries_excluded" in _failed(fresh)
