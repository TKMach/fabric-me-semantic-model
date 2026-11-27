"""Reporting calendar rules.

* The organisation's financial year runs **February to January**:
  FY2026/27 = Feb 2026 … Jan 2027. January therefore belongs to the *previous* FY label.
* Financial quarters: FQ1 = Feb–Apr, FQ2 = May–Jul, FQ3 = Aug–Oct, FQ4 = Nov–Jan.
* A monthly report for month M is due on day ``deadline_day`` of month M+1.
"""
from __future__ import annotations

from datetime import date, timedelta

FY_START_MONTH = 2
EPOCH = date(2000, 1, 1)


def fin_year_start(d: date) -> int:
    return d.year if d.month >= FY_START_MONTH else d.year - 1


def fin_year(d: date) -> str:
    y = fin_year_start(d)
    return f"FY{y}/{str(y + 1)[-2:]}"


def fin_quarter(d: date) -> str:
    offset = (d.month - FY_START_MONTH) % 12  # Feb -> 0 … Jan -> 11
    return f"FQ{offset // 3 + 1}"


def month_key(d: date) -> int:
    return d.year * 100 + d.month


def add_months(d: date, n: int) -> date:
    m = d.month - 1 + n
    return date(d.year + m // 12, m % 12 + 1, 1)


def report_due_date(period_key: int, deadline_day: int) -> date:
    y, m = divmod(period_key, 100)
    nxt = add_months(date(y, m, 1), 1)
    return nxt.replace(day=deadline_day)


def calendar_rows(start: date, end: date):
    d = start
    while d <= end:
        yield {
            "date": d.isoformat(),
            "year": d.year,
            "quarter": (d.month - 1) // 3 + 1,
            "year_quarter": f"{d.year} Q{(d.month - 1) // 3 + 1}",
            "month": d.month,
            "period_key": month_key(d),
            "period_label": d.strftime("%b %Y"),
            "fin_year": fin_year(d),
            "fin_quarter": fin_quarter(d),
            "is_month_start": d.day == 1,
            "day_number": (d - EPOCH).days,
        }
        d += timedelta(days=1)
