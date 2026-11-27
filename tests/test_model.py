"""End-to-end: build the star schema on synthetic data and prove each business rule holds."""
import csv


def test_quality_gate_passes(built):
    failed = [c for c in built.checks() if c.severity == "error" and not c.passed]
    assert not failed, failed


def test_tracker_statuses_match_injected_truth(built, dataset):
    _, exp = dataset
    got = dict(built.q("SELECT report_status, COUNT(*) FROM gold.fact_reporting_tracker GROUP BY 1"))
    assert got == {"Reported": exp["reported"], "Partial": exp["partial"],
                   "Missing": exp["missing"], "Not yet due": exp["not_yet_due"]}
    assert sum(got.values()) == exp["expected_months"]


def test_not_yet_due_only_in_last_complete_month(built):
    rows = built.q("SELECT DISTINCT period_key FROM gold.fact_reporting_tracker WHERE report_status = 'Not yet due'")
    assert rows == [(built.params["last_complete_period_key"],)]


def test_leavers_who_never_reported_are_not_expected(built, dataset):
    _, exp = dataset
    (n,) = built.q("""
        SELECT COUNT(*) FROM gold.dim_participant d JOIN gold.dim_programme p USING (programme_id)
        WHERE p.reporting_mode = 'monthly' AND d.exit_date IS NOT NULL
          AND d.participant_id NOT IN (SELECT participant_id FROM gold.fact_reporting_tracker)""")[0]
    assert n == exp["never_reported_leavers"]


def test_outlier_rule(built, dataset):
    _, exp = dataset
    got = dict(built.q("SELECT outlier_status, COUNT(*) FROM gold.fact_sme_month GROUP BY 1"))
    assert got.get("EXCLUDE", 0) == exp["extreme_outliers"]
    assert got.get("REVIEW", 0) == exp["review_outliers"]


def test_duplicates_and_late_reports_resolved(built, dataset):
    _, exp = dataset
    (dups,) = built.q("SELECT COUNT(*) FROM gold.fact_sme_month WHERE n_candidate_sources > 1")[0]
    (late,) = built.q("SELECT COUNT(*) FROM gold.fact_sme_month WHERE source = 'late_tool'")[0]
    assert dups == exp["duplicates_resolved"]
    assert late == exp["late_reports_used"]


def test_precedence_independently_recomputed(built, dataset):
    """Recompute the winning source in plain Python from the raw CSVs and compare with Gold."""
    data_dir, _ = dataset
    rd = lambda f: list(csv.DictReader(open(data_dir / f)))
    roster = {r["participant_id"]: r["programme_id"] for r in rd("ref_roster.csv")}
    family = {r["programme_id"]: r["programme_family"] for r in rd("ref_programmes.csv")}
    rules = {}
    for r in rd("ref_source_precedence.csv"):
        rules.setdefault(r["programme_family"], {})[r["source"]] = int(r["precedence_rank"])
    best = {}
    for src in ("mne_platform", "new_portal", "legacy_portal", "survey_tool", "late_tool"):
        for r in rd(f"src_{src}.csv"):
            fam = family[roster[r["participant_id"]]]
            rank = rules.get(fam, rules["*"]).get(src, 99)
            k = (r["participant_id"], int(r["period_key"]))
            if k not in best or rank < best[k][0]:
                best[k] = (rank, src)
    gold = {(p, k): s for p, k, s in built.q("SELECT participant_id, period_key, source FROM gold.fact_sme_month")}
    assert gold, "no gold rows"
    mismatches = [k for k, s in gold.items() if best[k][1] != s]
    assert not mismatches, mismatches[:5]


def test_income_used_as_turnover_for_legacy_cohort(built, dataset):
    _, exp = dataset
    (n,) = built.q("SELECT COUNT(*) FROM gold.fact_sme_month WHERE turnover_basis = 'income'")[0]
    assert n == exp["income_fallback_months"]
    (wrong,) = built.q("""SELECT COUNT(*) FROM gold.fact_sme_month f JOIN gold.dim_programme p USING (programme_id)
                          WHERE f.turnover_basis = 'income' AND NOT p.turnover_from_income""")[0]
    assert wrong == 0


def test_test_entries_and_internal_programmes(built, dataset):
    _, exp = dataset
    (n,) = built.q("SELECT COUNT(*) FROM bronze.ref_exclusions")[0]
    assert n == exp["excluded_test_participants"]
    (flagged,) = built.q("SELECT COUNT(*) FROM gold.dim_programme WHERE NOT include_in_reporting")[0]
    assert flagged == 1  # flagged, not deleted


def test_financial_year_in_dim_date(built):
    assert built.q("SELECT fin_year, fin_quarter FROM gold.dim_date WHERE date = DATE '2027-01-15'") == [("FY2026/27", "FQ4")]


def test_wagr_contributions_sum_to_wagr(built):
    rows = built.q("""SELECT programme_id, SUM(wagr_contribution), SUM(latest_turnover) / SUM(baseline_turnover) - 1
                      FROM gold.fact_sme_impact GROUP BY 1""")
    assert rows
    for _, wagr, agg in rows:
        assert abs(wagr - agg) < 1e-6


def test_growth_bands(built):
    for growth, band in built.q("SELECT growth, growth_band FROM gold.fact_sme_impact"):
        expected = "Declining" if growth < 0 else "Stable" if growth < 0.10 else "Growing" if growth < 0.50 else "High growth"
        assert band == expected


def test_risk_tiers_follow_score(built):
    for score, tier in built.q("SELECT DISTINCT risk_score, risk_tier FROM gold.fact_sme_risk_monthly"):
        assert tier == ("Critical" if score >= 5 else "High" if score >= 3 else "Watch" if score >= 1 else "Low")
    (cur,) = built.q("SELECT COUNT(DISTINCT period_key) FROM gold.fact_sme_risk_monthly WHERE is_current")[0]
    assert cur == 1


def test_long_run_series_starts_in_2008(built):
    (first,) = built.q("SELECT MIN(year) FROM measures.turnover_long_run")[0]
    assert first == 2008
