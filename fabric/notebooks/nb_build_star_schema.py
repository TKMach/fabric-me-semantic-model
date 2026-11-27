# Fabric notebook source
# nb_build_star_schema
# ---------------------------------------------------------------------------------------
# Nightly build of the M&E star schema from the same SQL files that are unit-tested locally.
#   1. silver -> gold -> measures built into *_staging schemas as Delta tables
#   2. sql/dq checks run against staging; every decision appended to ops.dq_results
#   3. only if every error-level check passes are staging tables promoted
#   4. the semantic model (SM_ME_Reporting, Direct Lake) then picks up the new Gold on refresh
# ---------------------------------------------------------------------------------------

# PARAMETERS CELL ********************
sql_root = "Files/sql"
deadline_day = 15
as_of = ""                 # ISO date; empty = today (Africa/Johannesburg)
pipeline_run_id = "manual"

# CELL ********************
import json
import re
from datetime import date, datetime
from zoneinfo import ZoneInfo

from notebookutils import fs

today = date.fromisoformat(as_of) if as_of else datetime.now(ZoneInfo("Africa/Johannesburg")).date()
first = today.replace(day=1)
last_complete = date(first.year - (first.month == 1), 12 if first.month == 1 else first.month - 1, 1)
params = {
    "deadline_day": deadline_day,
    "as_of_day_number": (today - date(2000, 1, 1)).days,
    "last_complete_period_key": last_complete.year * 100 + last_complete.month,
}
LAYERS = ("silver", "gold", "measures")


def render(sql: str) -> str:
    for k, v in params.items():
        sql = sql.replace("${" + k + "}", str(v))
    assert "${" not in sql, "unresolved parameter"
    for layer in LAYERS:                                   # point every layer reference at staging
        sql = re.sub(rf"\b{layer}\.", f"{layer}_staging.", sql)
    return sql


def files(layer):
    return sorted(f.path for f in fs.ls(f"{sql_root}/{layer}") if f.name.endswith(".sql"))


def name_of(path):
    return re.sub(r"^\d+_", "", path.rsplit("/", 1)[-1][:-4])


# CELL ********************
built = []
for layer in LAYERS:
    spark.sql(f"CREATE SCHEMA IF NOT EXISTS {layer}_staging")
    for f in files(layer):
        target = f"{layer}_staging.{name_of(f)}"
        spark.sql(f"CREATE OR REPLACE TABLE {target} USING DELTA AS {render(fs.head(f, 1_000_000))}")
        built.append(target)

# CELL ********************
results = []
for f in files("dq"):
    raw = fs.head(f, 1_000_000)
    sev = re.search(r"--\s*severity:\s*(\w+)", raw).group(1)
    n = spark.sql(f"SELECT COUNT(*) AS n FROM ({render(raw)}) v").first()["n"]
    results.append({"check": name_of(f), "severity": sev, "violations": n})

spark.createDataFrame(results).selectExpr("*", f"'{pipeline_run_id}' AS run_id", "current_timestamp() AS checked_at") \
    .write.mode("append").saveAsTable("ops.dq_results")

failed = [r for r in results if r["severity"] == "error" and r["violations"] > 0]
if failed:
    raise Exception(f"DQ gate failed - Gold NOT published: {json.dumps(failed)}")

# CELL ********************
for t in built:
    layer, name = t.split("_staging.")
    spark.sql(f"CREATE OR REPLACE TABLE {layer}.{name} USING DELTA AS SELECT * FROM {t}")

notebookutils.notebook.exit(json.dumps({"published": built, "checks": results, "params": params}))
