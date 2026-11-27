from datetime import date

import pytest

from me_model.calendar import fin_quarter, fin_year, report_due_date


@pytest.mark.parametrize("d,fy", [(date(2026, 2, 1), "FY2026/27"), (date(2027, 1, 31), "FY2026/27"),
                                  (date(2026, 1, 31), "FY2025/26"), (date(2008, 3, 1), "FY2008/09")])
def test_financial_year_runs_february_to_january(d, fy):
    assert fin_year(d) == fy


@pytest.mark.parametrize("month,fq", [(2, "FQ1"), (4, "FQ1"), (5, "FQ2"), (8, "FQ3"), (11, "FQ4"), (1, "FQ4")])
def test_financial_quarters(month, fq):
    assert fin_quarter(date(2026, month, 1)) == fq


def test_due_date_rolls_over_the_year():
    assert report_due_date(202612, 15) == date(2027, 1, 15)
    assert report_due_date(202609, 20) == date(2026, 10, 20)
