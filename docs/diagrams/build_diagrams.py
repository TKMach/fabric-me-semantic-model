"""Render the architecture diagrams in docs/img (requires graphviz `dot` and the Inter font)."""
import os
import subprocess

os.makedirs("../img", exist_ok=True)
F = "Inter"
BASE = f'''
  graph [fontname="{F}", fontsize=11, bgcolor="white", pad=0.25, nodesep=0.35, ranksep=0.5];
  node  [fontname="{F}", fontsize=10, shape=box, style="rounded,filled", fillcolor="#FFFFFF", color="#5B6B7F", penwidth=1.1, margin="0.14,0.07"];
  edge  [fontname="{F}", fontsize=8.5, color="#5B6B7F", arrowsize=0.7, fontcolor="#44546A"];
'''
SRC = 'fillcolor="#E6EEF7", color="#1F3A5F"'
SLV = 'fillcolor="#E8EBEF", color="#7D8792"'
GLD = 'fillcolor="#F8E9B0", color="#B8902A"'
DIM = 'fillcolor="#E4F2F2", color="#2A7F8E"'
SRV = 'fillcolor="#EDE7F6", color="#5E4B8B"'
GATE = 'shape=diamond, style=filled, fillcolor="#FFFFFF", color="#1F3A5F", margin="0.02,0.02"'


def tbl(name, kind, cols, style):
    rows = "".join(f'<tr><td align="left"><font point-size="10">{c}</font></td></tr>' for c in cols)
    head = {"dim": "#2A7F8E", "fact": "#B8902A"}[kind]
    return (f'{name} [shape=plain, style="", label=<<table border="1" cellborder="0" cellspacing="0" cellpadding="3" color="{head}">'
            f'<tr><td bgcolor="{head}"><font color="white"><b>{name}</b></font></td></tr>{rows}</table>>];')


D = {}

D["star_schema"] = f'''digraph G {{ rankdir=TB; {BASE} ranksep=0.7; nodesep=0.5;
 edge [dir=none, penwidth=1.2];
 {tbl("fact_sme_month", "fact", ["SME x month", "turnover · income · expenses · net_profit", "total / permanent employees", "source · outlier_status · turnover_basis"], GLD)}
 {tbl("fact_reporting_tracker", "fact", ["SME x EXPECTED month", "report_status · is_due · days_overdue"], GLD)}
 {tbl("fact_sme_risk_monthly", "fact", ["SME x month (internal)", "4 indicators · score · tier · confidence"], GLD)}
 {tbl("dim_date", "dim", ["date (PK)", "year · quarter · month", "fin_year (Feb-Jan) · fin_quarter"], DIM)}
 {tbl("dim_participant", "dim", ["participant_id (PK)", "roster_status", "women / youth / black / disability-owned"], DIM)}
 {tbl("dim_programme", "dim", ["programme_id (PK)", "funder &gt; family &gt; programme", "include_in_reporting"], DIM)}
 {tbl("fact_sme_impact", "fact", ["SME (funder method)", "baseline · latest · growth band", "weight · wagr_contribution"], GLD)}
 {tbl("fact_sme_annual", "fact", ["SME x year", "annual history 2008-2016"], GLD)}
 {{rank=same; fact_sme_month; fact_reporting_tracker; fact_sme_risk_monthly;}}
 {{rank=same; dim_date; dim_participant; dim_programme;}}
 {{rank=same; fact_sme_impact; fact_sme_annual;}}
 fact_sme_month -> dim_participant; fact_reporting_tracker -> dim_participant; fact_sme_risk_monthly -> dim_participant;
 fact_sme_month -> dim_date; fact_reporting_tracker -> dim_date; fact_sme_risk_monthly -> dim_date;
 dim_participant -> dim_programme [penwidth=2, constraint=false];
 dim_participant -> fact_sme_impact; dim_participant -> fact_sme_annual; dim_date -> fact_sme_annual [style=dashed];
}}'''

D["pipeline"] = f'''digraph G {{ rankdir=LR; {BASE}
 subgraph cluster_s {{ label=<<b>FIVE REPORTING SYSTEMS</b>>; style="rounded,filled"; fillcolor="#F7F9FC"; color="#1F3A5F"; fontcolor="#1F3A5F"; fontsize=10;
  s1 [label="M&amp;E platform", {SRC}]; s2 [label="New portal", {SRC}]; s3 [label="Legacy portal", {SRC}];
  s4 [label="Survey tool", {SRC}]; s5 [label="Late-reporting tool", {SRC}]; }}
 ref [label=<<b>Reference data</b><br/><font point-size="8.5">rosters · programmes · precedence<br/>exclusions · calendar</font>>, fillcolor="#FFF4E5", color="#C77700"];
 cand [label=<<b>sme_month_candidates</b><br/><font point-size="8.5">one schema, all sources</font>>, {SLV}];
 res [label=<<b>sme_month_resolved</b><br/><font point-size="8.5">1 report per SME-month<br/>precedence · window · income rule</font>>, {SLV}];
 gold [label=<<b>Star schema</b><br/><font point-size="8.5">3 dims · 5 facts</font>>, {GLD}];
 gate [label=<<b>DQ gate</b>>, {GATE}];
 sm [label=<<b>SM_ME_Reporting</b><br/><font point-size="8.5">33 governed DAX measures<br/>KPI register as code</font>>, {SRV}];
 c1 [label="Analyze in Excel", {SRV}]; c2 [label="Self-service Power BI", {SRV}]; c3 [label="M&amp;E dashboard app", {SRV}];
 s1 -> cand; s2 -> cand; s3 -> cand; s4 -> cand; s5 -> cand;
 cand -> res; ref -> res [style=dashed]; res -> gold -> gate -> sm; sm -> c1; sm -> c2; sm -> c3;
 {{rank=same; ref; cand;}}
}}'''

D["tracker_states"] = f'''digraph G {{ rankdir=TB; {BASE} ranksep=0.35;
 e [label=<<b>Expected SME-month</b><br/><font point-size="8.5">roster x calendar: programme start .. min(end, exit, last complete month)<br/>leavers who never reported are not expected</font>>, {DIM}];
 q1 [label=<Financials AND jobs?>, {GATE}];
 q2 [label=<Financials OR jobs?>, {GATE}];
 q3 [label=<Deadline passed?>, {GATE}];
 r [label=<<b>Reported</b>>, fillcolor="#E3F2E8", color="#1E6B3A"];
 p [label=<<b>Partial</b>>, fillcolor="#FFF4E0", color="#8A5A00"];
 n [label=<<b>Not yet due</b>>, fillcolor="#E6EEF7", color="#1F3A5F"];
 m [label=<<b>Missing</b><br/><font point-size="8.5">never shown as R0</font>>, fillcolor="#FDECEC", color="#B3261E"];
 e -> q1; q1 -> r [label=" yes"]; q1 -> q2 [label=" no"]; q2 -> p [label=" yes"]; q2 -> q3 [label=" no"];
 q3 -> n [label=" no"]; q3 -> m [label=" yes"];
}}'''

for k, v in D.items():
    open(f"{k}.dot", "w").write(v)
    engine = "neato" if "layout=neato" in v else "dot"
    subprocess.run([engine, "-Tpng", "-Gdpi=200", f"{k}.dot", "-o", f"../img/{k}.png"], check=True)
    os.remove(f"{k}.dot")
    print(k, "ok")
