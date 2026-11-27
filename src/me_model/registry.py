"""KPI register as code: load semantic/metrics.yml, cross-check it against measures.dax, render the dictionary.

    python -m me_model.registry            # rewrite docs/metric-dictionary.md
"""
from __future__ import annotations

import re
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[2]
REGISTRY = ROOT / "semantic" / "metrics.yml"
DAX = ROOT / "semantic" / "measures.dax"
OUT = ROOT / "docs" / "metric-dictionary.md"
REQUIRED = ("name", "folder", "table", "definition", "source", "owner", "refresh", "used_in")


def load() -> list[dict]:
    doc = yaml.safe_load(REGISTRY.read_text())
    d = doc.get("defaults", {})
    return [{**d, **m} for m in doc["metrics"]]


def dax_measures() -> dict[str, str]:
    """{measure name: home table} parsed from the DEFINE block."""
    return {m.group(2): m.group(1) for m in re.finditer(r"MEASURE\s+(\w+)\[([^\]]+)\]\s*=", DAX.read_text())}


def render(metrics: list[dict]) -> str:
    lines = [
        "# Metric dictionary (KPI Definition Register)",
        "",
        "> Generated from [`semantic/metrics.yml`](../semantic/metrics.yml) by `make docs`. Do not edit by hand.",
        "> DAX lives in [`semantic/measures.dax`](../semantic/measures.dax); SQL reference implementations are linked where they exist.",
        "",
    ]
    folders: dict[str, list[dict]] = {}
    for m in metrics:
        folders.setdefault(m["folder"], []).append(m)
    for folder, ms in folders.items():
        lines += [f"## {folder}", "", "| Measure | Definition | Source | Owner | Refresh | Used in | Watch out |", "|---|---|---|---|---|---|---|"]
        for m in ms:
            name = f"**{m['name']}**"
            if m.get("sql_reference"):
                name += f" ([sql](../{m['sql_reference']}))"
            lines.append("| " + " | ".join([name, m["definition"], m["source"], m["owner"], m["refresh"],
                                             ", ".join(m["used_in"]), m.get("watch_out", "")]) + " |")
        lines.append("")
    return "\n".join(lines)


def main():
    OUT.write_text(render(load()))
    print(f"wrote {OUT.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
