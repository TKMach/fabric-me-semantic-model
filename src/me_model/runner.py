"""Local build of the M&E star schema (DuckDB).

SQL in ``sql/`` is plain SELECTs that run unchanged on Fabric Spark SQL and DuckDB; this runner
(and its Fabric notebook twin) owns materialisation, parameters and the data-quality gate.

    python -m me_model.runner --data data/sample              # build + gate
    python -m me_model.runner --data data/sample --report     # + programme scorecard

Exit code 1 if any error-severity check fails.
"""
from __future__ import annotations

import argparse
import re
import sys
from dataclasses import dataclass
from datetime import date
from pathlib import Path

import duckdb

from .calendar import EPOCH, add_months, month_key

ROOT = Path(__file__).resolve().parents[2]
SQL_DIR = ROOT / "sql"
LAYERS = ("silver", "gold", "measures")


def params_for(as_of: date, deadline_day: int) -> dict:
    return {
        "deadline_day": deadline_day,
        "as_of_day_number": (as_of - EPOCH).days,
        "last_complete_period_key": month_key(add_months(as_of.replace(day=1), -1)),
    }


def render(sql: str, params: dict) -> str:
    for k, v in params.items():
        sql = sql.replace("${" + k + "}", str(v))
    left = re.findall(r"\$\{[^}]+\}", sql)
    if left:
        raise ValueError(f"unresolved parameters: {left}")
    return sql


def name_of(path: Path) -> str:
    return re.sub(r"^\d+_", "", path.stem)


def _meta(sql: str, key: str, default: str = "") -> str:
    m = re.search(rf"^--\s*{key}:\s*(.+)$", sql, re.MULTILINE)
    return m.group(1).strip() if m else default


@dataclass
class Check:
    name: str
    severity: str
    dimension: str
    description: str
    violations: int

    @property
    def passed(self) -> bool:
        return self.violations == 0


class Model:
    def __init__(self, as_of: date = date(2026, 11, 10), deadline_day: int = 15, db: str = ":memory:"):
        self.con = duckdb.connect(db)
        self.params = params_for(as_of, deadline_day)
        for s in ("bronze",) + LAYERS:
            self.con.execute(f"CREATE SCHEMA IF NOT EXISTS {s}")

    def load_bronze(self, data_dir: Path):
        for f in sorted(Path(data_dir).glob("*.csv")):
            self.con.execute(
                f"CREATE OR REPLACE TABLE bronze.{f.stem} AS "
                f"SELECT * FROM read_csv('{f.as_posix()}', header=true, nullstr='', auto_detect=true, sample_size=-1)"
            )

    def build(self, data_dir: Path) -> list[str]:
        self.load_bronze(data_dir)
        built = []
        for layer in LAYERS:
            for f in sorted((SQL_DIR / layer).glob("*.sql")):
                self.con.execute(f"CREATE OR REPLACE TABLE {layer}.{name_of(f)} AS {render(f.read_text(), self.params)}")
                built.append(f"{layer}.{name_of(f)}")
        return built

    def checks(self) -> list[Check]:
        out = []
        for f in sorted((SQL_DIR / "dq").glob("*.sql")):
            raw = f.read_text()
            n = self.con.execute(f"SELECT COUNT(*) FROM ({render(raw, self.params)}) v").fetchone()[0]
            out.append(Check(name_of(f), _meta(raw, "severity", "error"), _meta(raw, "dimension"), _meta(raw, "description"), n))
        return out

    def q(self, sql: str):
        return self.con.execute(sql).fetchall()


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--data", type=Path, default=ROOT / "data" / "sample")
    ap.add_argument("--as-of", type=date.fromisoformat, default=date(2026, 11, 10))
    ap.add_argument("--deadline-day", type=int, default=15)
    ap.add_argument("--report", action="store_true")
    a = ap.parse_args(argv)

    m = Model(a.as_of, a.deadline_day)
    built = m.build(a.data)
    print(f"Built {len(built)} tables:", ", ".join(built))
    results = m.checks()
    print("\nDATA QUALITY GATE\n" + "-" * 100)
    for r in results:
        s = "PASS" if r.passed else ("FAIL" if r.severity == "error" else "WARN")
        print(f"[{s}] {r.dimension:<12} {r.name:<32} violations={r.violations:<4} {r.description[:46]}")
    print("-" * 100)

    if a.report:
        rows = m.q("""
            WITH rr AS (SELECT programme_id, SUM(reported_due_months) AS rep, SUM(due_months) AS due FROM measures.reporting_rate_programme_month GROUP BY 1)
            SELECT p.programme_name, p.funder,
                   COALESCE(rr.rep * 1.0 / NULLIF(rr.due, 0), 0)          AS reporting_rate,
                   COALESCE(nj.net_jobs, 0)                               AS net_jobs,
                   w.wagr, w.smes_in_method
            FROM gold.dim_programme p
            LEFT JOIN rr ON rr.programme_id = p.programme_id
            LEFT JOIN measures.net_jobs_programme nj ON nj.programme_id = p.programme_id
            LEFT JOIN measures.wagr_programme w ON w.programme_id = p.programme_id
            WHERE p.include_in_reporting AND p.reporting_mode = 'monthly'
            ORDER BY p.start_date""")
        print("\nPROGRAMME SCORECARD (synthetic)")
        print(f"{'programme':<24}{'funder':<18}{'reporting rate':>15}{'net jobs':>10}{'WAGR':>9}{'SMEs':>6}")
        for name, funder, rate, nj, wagr, n in rows:
            print(f"{name:<24}{funder:<18}{rate:>14.0%}{nj:>10}{(wagr or 0):>9.1%}{(n or 0):>6}")

    failed = [r for r in results if not r.passed and r.severity == "error"]
    print(f"\nGATE {'FAILED' if failed else 'PASSED'}: {len(failed)} error-level failure(s).")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
