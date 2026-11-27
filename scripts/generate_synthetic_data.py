"""Deterministic synthetic M&E dataset - five reporting systems, 18 years, realistic mess.

Reproduces the conditions the real model had to handle (names are generic, numbers random):
  * the same SME-month reported in two systems with different values   -> source precedence
  * late reports captured in a separate late-reporting tool            -> precedence fallback
  * partial reports (financials without jobs, jobs without financials) -> "Partial", not "Reported"
  * months never reported                                              -> "Missing" (never R0)
  * the latest month before its deadline                               -> "Not yet due"
  * leavers, including leavers who never reported                      -> not expected after exit / at all
  * an older cohort that recorded revenue only as income               -> turnover-from-income rule
  * extreme and suspicious jumps                                       -> outlier exclusion / review flag
  * annual-only history (2008-2013)                                    -> separate annual fact
  * an internal test programme and test businesses                     -> include_in_reporting / exclusions

Usage:  python scripts/generate_synthetic_data.py --out data/sample --seed 42
"""
from __future__ import annotations

import argparse
import csv
import json
import random
import sys
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from me_model.calendar import add_months, calendar_rows, month_key, report_due_date  # noqa: E402

AS_OF = date(2026, 11, 10)
DEADLINE_DAY = 15
LAST_COMPLETE_MONTH = add_months(AS_OF.replace(day=1), -1)  # Oct 2026

PROGRAMMES = [
    # id, name, family, funder, start, end, include, turnover_from_income, mode, primary_source, size
    ("LEG08", "Legacy Enterprise 2008", "Legacy Enterprise", "Funder Delta", date(2008, 3, 1), date(2013, 12, 31), True, False, "annual", None, 20),
    ("GA08", "Growth Accelerator 08", "Growth Accelerator", "Foundation Beta", date(2016, 3, 1), date(2018, 2, 28), True, True, "monthly", "legacy_portal", 22),
    ("GA12", "Growth Accelerator 12", "Growth Accelerator", "Foundation Beta", date(2019, 4, 1), date(2021, 3, 31), True, False, "monthly", "legacy_portal", 24),
    ("GA16", "Growth Accelerator 16", "Growth Accelerator", "Foundation Beta", date(2024, 2, 1), date(2026, 1, 31), True, False, "monthly", "mne_platform", 25),
    ("GA18", "Growth Accelerator 18", "Growth Accelerator", "Foundation Beta", date(2026, 2, 1), date(2027, 12, 31), True, False, "monthly", "mne_platform", 25),
    ("YS2", "Youth Start-up 2", "Youth Start-up", "Bank Alpha", date(2023, 3, 1), date(2024, 2, 29), True, False, "monthly", "survey_tool", 30),
    ("YS3", "Youth Start-up 3", "Youth Start-up", "Bank Alpha", date(2025, 4, 1), date(2026, 9, 30), True, False, "monthly", "new_portal", 30),
    ("MA1", "Market Access 1", "Market Access", "Bank Alpha", date(2025, 7, 1), date(2026, 12, 31), True, False, "monthly", "new_portal", 18),
    ("CE1", "Circular Economy 1", "Circular Economy", "Bank Gamma", date(2026, 2, 1), date(2027, 1, 31), True, False, "monthly", "new_portal", 15),
    ("TEST", "Internal Test Programme", "Internal", "Internal", date(2025, 1, 1), date(2026, 12, 31), False, False, "monthly", "new_portal", 3),
]
SECONDARY = {"mne_platform": "new_portal", "legacy_portal": "new_portal", "survey_tool": "legacy_portal", "new_portal": "legacy_portal"}
PRECEDENCE = [
    ("Growth Accelerator", "mne_platform", 1), ("Growth Accelerator", "late_tool", 2),
    ("Growth Accelerator", "new_portal", 3), ("Growth Accelerator", "legacy_portal", 4),
    ("Youth Start-up", "new_portal", 1), ("Youth Start-up", "survey_tool", 2),
    ("*", "new_portal", 1), ("*", "legacy_portal", 2),
]
SOURCES = ["mne_platform", "new_portal", "legacy_portal", "survey_tool", "late_tool"]
A = ["Ubuntu", "Karoo", "Protea", "Baobab", "Fynbos", "Impala", "Marula", "Savanna", "Kestrel", "Aloe", "Tsitsi", "Umoya"]
B = ["Foods", "Logistics", "Textiles", "Digital", "Agri", "Crafts", "Energy", "Cleaning", "Build", "Studio", "Bakery", "Recycling"]


def rank(family: str, source: str) -> int:
    fam = family if any(f == family for f, _, _ in PRECEDENCE) else "*"
    return next((r for f, s, r in PRECEDENCE if f == fam and s == source), 99)


def months(a: date, b: date):
    d = a.replace(day=1)
    while d <= b:
        yield d
        d = add_months(d, 1)


def wcsv(path: Path, rows: list[dict], fields: list[str] | None = None):
    fields = fields or list(rows[0].keys())
    with path.open("w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=fields, extrasaction="ignore")
        w.writeheader()
        w.writerows(rows)


def main(out: Path, seed: int):
    rnd = random.Random(seed)
    out.mkdir(parents=True, exist_ok=True)
    progs, roster, annual, exclusions = [], [], [], []
    src_rows = {s: [] for s in SOURCES}
    exp = dict(expected_months=0, reported=0, partial=0, missing=0, not_yet_due=0, extreme_outliers=0,
               review_outliers=0, duplicates_resolved=0, late_reports_used=0, income_fallback_months=0,
               never_reported_leavers=0, excluded_test_participants=0)
    pid = 0

    for (prog_id, name, fam, funder, start, end, incl, inc_only, mode, primary, size) in PROGRAMMES:
        progs.append(dict(programme_id=prog_id, programme_name=name, programme_family=fam, funder=funder,
                          start_date=start.isoformat(), end_date=end.isoformat(), include_in_reporting=incl,
                          turnover_from_income=inc_only, reporting_mode=mode))
        for i in range(size):
            pid += 1
            p = f"P{pid:04d}"
            is_test = prog_id == "TEST" or (prog_id == "YS3" and i == 0)
            bname = "Test Business " + p if is_test else f"{rnd.choice(A)} {rnd.choice(B)} #{pid}"
            if is_test:
                exclusions.append({"participant_id": p, "reason": "test entry"})
                exp["excluded_test_participants"] += 1
            win_end = min(end, LAST_COMPLETE_MONTH) if mode == "monthly" else end
            window = list(months(start, win_end))
            exit_date, never = "", False
            if mode == "monthly" and len(window) > 4 and not is_test and rnd.random() < 0.10:
                k = rnd.randint(2, len(window) - 2)
                exit_date = window[k].replace(day=20).isoformat()
                window = window[: k + 1]
                never = rnd.random() < 0.3
            status = "Exited" if exit_date else ("Historical" if end < AS_OF else "Active")
            roster.append(dict(participant_id=p, business_name=bname, programme_id=prog_id, roster_status=status,
                               exit_date=exit_date, women_owned=rnd.random() < 0.45, youth_owned=rnd.random() < 0.35,
                               black_owned=rnd.random() < 0.8, disability_owned=rnd.random() < 0.05))

            base_t = rnd.lognormvariate(11.5, 0.7)
            struggling = rnd.random() < 0.15            # declining, loss-making, patchy reporters
            trend = rnd.uniform(-0.08, -0.04) if struggling else rnd.uniform(-0.02, 0.04)
            p_none = 0.25 if struggling else 0.07
            emp0 = rnd.randint(1, 25)

            if mode == "annual":
                for y in range(start.year, end.year + 1):
                    t = base_t * 12 * (1 + trend * 6) ** (y - start.year) * rnd.uniform(0.9, 1.1)
                    annual.append(dict(participant_id=p, year=y, annual_turnover=round(t, 2),
                                       annual_net_profit=round(t * rnd.uniform(-0.05, 0.2), 2)))
                continue

            if never:
                exp["never_reported_leavers"] += 1
                continue

            sme_recs, outliers = [], []
            for k, m in enumerate(window):
                pk = month_key(m)
                due = report_due_date(pk, DEADLINE_DAY)
                t = base_t * (1 + trend) ** k * rnd.uniform(0.9, 1.1)
                emp = max(1, emp0 + int(k * trend * 10) + rnd.randint(-1, 1))
                inc = t * rnd.uniform(1.0, 1.05)
                expn = t * (rnd.uniform(1.0, 1.25) if struggling else rnd.uniform(0.6, 1.02))
                rec = dict(participant_id=p, period_key=pk, turnover=round(t, 2), income=round(inc, 2),
                           expenses=round(expn, 2), net_profit=round(inc - expn, 2), total_employees=emp,
                           permanent_employees=max(1, int(emp * 0.7)), submitted_at=due.isoformat())
                if inc_only:
                    rec["turnover"] = "" if rnd.random() < 0.7 else 0
                r = rnd.random()
                outcome = "complete"
                if pk == month_key(LAST_COMPLETE_MONTH) and r < 0.5:
                    outcome = "none"          # not submitted yet
                elif r < p_none:
                    outcome = "late" if fam == "Growth Accelerator" and rnd.random() < 0.4 else "none"
                elif r < p_none + 0.03:
                    outcome = "partial"

                if not is_test:
                    exp["expected_months"] += 1

                if outcome == "none":
                    if not is_test:
                        exp["not_yet_due" if due > AS_OF else "missing"] += 1
                    continue
                if outcome == "partial":
                    if rnd.random() < 0.5:
                        rec["total_employees"], rec["permanent_employees"] = 0, ""
                    else:
                        for f in ("turnover", "income", "expenses", "net_profit"):
                            rec[f] = ""
                    if not is_test:
                        exp["partial"] += 1
                        if inc_only and rec["income"] != "":
                            exp["income_fallback_months"] += 1
                else:
                    if not is_test:
                        exp["reported"] += 1
                    if inc_only and not is_test:
                        exp["income_fallback_months"] += 1
                    if not inc_only and not is_test:
                        q = rnd.random()
                        if q < 0.006:
                            outliers.append((rec, 25)); exp["extreme_outliers"] += 1
                        elif q < 0.014:
                            outliers.append((rec, 6)); exp["review_outliers"] += 1

                source = "late_tool" if outcome == "late" else primary
                if outcome == "late" and not is_test:
                    exp["late_reports_used"] += 1
                src_rows[source].append(rec)
                sme_recs.append(rec)
                if outcome == "complete" and rank(fam, SECONDARY[primary]) > rank(fam, primary) and rnd.random() < 0.06:
                    dup = dict(rec, turnover=round(t * 1.37, 2) if rec["turnover"] not in ("", 0) else rec["turnover"],
                               submitted_at=AS_OF.isoformat())
                    src_rows[SECONDARY[primary]].append(dup)
                    if not is_test:
                        exp["duplicates_resolved"] += 1

            # outliers are set relative to the SME's own median so the 4x / 10x rules classify them exactly
            normal = sorted(r["turnover"] for r in sme_recs
                            if isinstance(r["turnover"], float) and all(r is not o for o, _ in outliers))
            if normal:
                med = normal[len(normal) // 2]
                for o, mult in outliers:
                    o["turnover"] = round(med * mult, 2)

    fields = ["participant_id", "period_key", "turnover", "income", "expenses", "net_profit",
              "total_employees", "permanent_employees", "submitted_at"]
    for s, rows in src_rows.items():
        if s == "new_portal":   # the new portal has no permanent-employees question
            rows = [dict(r, permanent_employees="") for r in rows]
        wcsv(out / f"src_{s}.csv", rows, fields)
    wcsv(out / "ref_programmes.csv", progs)
    wcsv(out / "ref_roster.csv", roster)
    wcsv(out / "ref_source_precedence.csv", [dict(programme_family=f, source=s, precedence_rank=r) for f, s, r in PRECEDENCE])
    wcsv(out / "ref_exclusions.csv", exclusions)
    wcsv(out / "legacy_annual.csv", annual)
    wcsv(out / "ref_calendar.csv", list(calendar_rows(date(2008, 1, 1), date(2027, 12, 31))))
    (out / "manifest.json").write_text(json.dumps(dict(seed=seed, as_of=AS_OF.isoformat(), deadline_day=DEADLINE_DAY, expected=exp), indent=2))
    print(f"wrote {len(roster)} participants, {sum(len(v) for v in src_rows.values())} source rows -> {out}")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", type=Path, default=Path("data/sample"))
    ap.add_argument("--seed", type=int, default=42)
    a = ap.parse_args()
    main(a.out, a.seed)
