# M&E Star Schema & Governed Metric Layer on Microsoft Fabric

**One semantic model for every programme, every reporting system and 18 years of history. Self-service in Excel and Power BI, with each KPI defined once.**

[![CI](https://github.com/TKMach/fabric-me-semantic-model/actions/workflows/ci.yml/badge.svg)](https://github.com/TKMach/fabric-me-semantic-model/actions/workflows/ci.yml)
![Microsoft Fabric](https://img.shields.io/badge/Microsoft%20Fabric-Semantic%20Model-0078D4)
![Power BI](https://img.shields.io/badge/Power%20BI-DAX-F2C811)
![Dimensional modelling](https://img.shields.io/badge/Dimensional-Star%20Schema-2A7F8E)
![DuckDB](https://img.shields.io/badge/DuckDB-local%20tests-FFF000)

> **Context.** This is a cleaned-up, runnable rebuild of the M&E data model I designed and built as a Data Engineer at a South African SME-development organisation (2026). The modelling, business rules and KPI governance are real. **All data is synthetic**, and programme, funder and system names are generic. Companion project: [fabric-lakehouse-governance](https://github.com/TKMach/fabric-lakehouse-governance), which built the governed Lakehouse this model sits on.

---

## The problem

- **Five reporting systems** (an M&E platform, a new and a legacy portal, a survey tool and a late-reporting tool) often reported **the same SME-month with different numbers**.
- "Who hasn't reported?" couldn't be answered: **a missing report leaves no row**, so non-reporters appeared as R0.
- **18 years of history** was split between monthly reports (2015+) and annual-only totals (2008–2016).
- KPIs like *turnover*, *jobs created* and *WAGR* were **defined differently in different reports**, with no owner.
- Every question went to the data team as a request for an export.

## What I built

![Pipeline](docs/img/pipeline.png)

### A star schema with explicit grain

![Star schema](docs/img/star_schema.png)

| Table | One row per | Purpose |
|---|---|---|
| `dim_participant` | SME in a programme | Roster status, ownership (women, youth, black, disability) |
| `dim_programme` | Programme / cohort | **Funder → Family → Programme** hierarchy; `include_in_reporting` flags test programmes without deleting them |
| `dim_date` | Day | Calendar **and financial year (Feb–Jan)** |
| `fact_sme_month` | SME × month | One resolved report per month: financials, jobs, source, outlier status |
| `fact_reporting_tracker` | SME × **expected** month | Reported / Partial / Missing / Not yet due, days overdue |
| `fact_sme_risk_monthly` | SME × month | Internal early-warning score: 4 indicators, tier, confidence |
| `fact_sme_impact` | SME | Funder method: baseline, latest, growth band, WAGR weight and contribution |
| `fact_sme_annual` | SME × year | Pre-monthly annual history (2008–2016), kept separate |

### A governed metric layer
- **33 DAX measures** in [`semantic/measures.dax`](semantic/measures.dax), grouped into folders and used through Analyze in Excel, self-service Power BI or the dashboard app.
- **The KPI register is kept as code** in [`semantic/metrics.yml`](semantic/metrics.yml). It records each measure's definition, source, owner, refresh schedule, the dashboards that use it and known caveats. The [metric dictionary](docs/metric-dictionary.md) is **generated** from it, and CI fails if the DAX and the register drift apart.
- **The measures enforce the rules**, so users don't have to. Outlier months are removed once in the base measures, `BLANK` is never converted to 0, and the model has no bidirectional relationships.

## Engineering decisions

| ADR | Decision | Why it matters |
|---|---|---|
| [0001](docs/adr/0001-source-precedence.md) | Which source wins is a **ranked reference table** per programme family | One trusted number per SME-month. Changing the rules means editing data, not code |
| [0002](docs/adr/0002-tracker-from-roster.md) | The reporting tracker is built from **roster × calendar**, not from reports | "Missing" becomes a real row. Leavers who never reported aren't chased |
| [0003](docs/adr/0003-wagr-as-identity.md) | **WAGR** is written as `SUM(latest)/SUM(baseline) − 1` | Correct for any selection (programme, family or funder); contributions always sum to the total |
| [0004](docs/adr/0004-kpi-register-as-code.md) | The **KPI register is kept as code** | One definition per KPI, an owner for each, and documentation that can't go stale |
| [0005](docs/adr/0005-history-kept-separate.md) | **Annual history** lives in a separate fact table | An 18-year trend without distorting the monthly KPIs |

## Run it locally (no cloud needed)

```bash
pip install -r requirements.txt
make data     # 212 SMEs, 10 programmes, 5 systems, 2008-2026; deterministic
make demo     # build the star schema in DuckDB, run the DQ gate, print the scorecard
make test     # 33 tests
make docs     # regenerate the metric dictionary from metrics.yml
```

```
DATA QUALITY GATE
[PASS] uniqueness   fact_sme_month_grain        [PASS] consistency  precedence_respected
[PASS] uniqueness   tracker_grain               [PASS] consistency  missing_is_never_zero
[PASS] validity     no_report_outside_window    [PASS] consistency  wagr_identity
[PASS] validity     test_entries_excluded       [PASS] freshness    tracker_fresh
[PASS] completeness dims_complete               [WARN] validity     outliers_for_review (17)

PROGRAMME SCORECARD (synthetic)
programme               funder           reporting rate  net jobs    WAGR  SMEs
Growth Accelerator 12   Foundation Beta             93%        58   27.6%    21
Youth Start-up 2        Bank Alpha                  86%        12   13.7%    27
Circular Economy 1      Bank Gamma                  90%        -3   25.5%    14
...
GATE PASSED
```

**How the tests prove the rules hold:**
- **The synthetic data deliberately includes the real-world mess:**
  - the same month reported in two systems
  - late reports
  - partial and missing reports
  - leavers who never reported
  - an older cohort that recorded revenue only as income
  - extreme jumps in turnover
  - test businesses
- **Each case is counted when it's injected**, and the tests check that the model classifies every one exactly. They're checked across several random seeds.
- **Source precedence is recomputed independently in plain Python** from the raw CSVs and compared with Gold.
- **Four tests corrupt Gold on purpose** and assert that the gate catches it.

## Repository layout

```
sql/silver/     candidates (all 5 sources, one schema) -> resolved (1 per SME-month)
sql/gold/       3 dimensions + 5 facts               plain SELECTs: Fabric Spark SQL + DuckDB
sql/measures/   SQL reference implementations of key DAX measures
sql/dq/         10 checks; each returns violating rows; severity in a header comment
semantic/       measures.dax · metrics.yml (KPI register) · model.md (relationships, roles)
fabric/         nb_build_star_schema.py: build to staging -> DQ gate -> promote
src/me_model/   DuckDB runner · financial calendar · KPI-register tooling
scripts/        deterministic synthetic data generator (+ manifest of injected cases)
tests/          rules, independent recomputation, "gate must bite", register <-> DAX
docs/           ADRs · user guide (question cookbook) · generated metric dictionary
```

## Stack

Microsoft Fabric (Lakehouse, Spark notebooks, Direct Lake semantic model) · Power BI · DAX · dimensional modelling · Delta Lake · SQL · Python · DuckDB · pytest · GitHub Actions

---

*Takudzwa Machaya · Data Engineer · Cape Town*
