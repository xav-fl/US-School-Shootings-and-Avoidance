import numpy as np
import pandas as pd
import pytest

from src.build.outcome import outcome_panel
from src.clean.validate import check_division_sums, draw_validation_sample, error_rate


@pytest.fixture
def returns():
    return pd.DataFrame({
        "year": [1916, 1916, 1917, 1917, 1917],
        "division": ["D"] * 5,
        "subdivision": ["A", "B", "A", "B1", "B2"],
        "unit_id": ["A", "B", "A", "B", "B"],  # B split into B1, B2 in 1917
        "yes": [60, 40, 50, 15, 15],
        "no": [40, 60, 50, 35, 35],
        "informal": [1, 2, 1, 1, 1],
        "enrolled": [120, 120, 125, 60, 60],
        "source_ref": ["p1"] * 5,
    })


def test_outcome_panel_aggregates_split_units(returns):
    p = outcome_panel(returns).set_index("unit_id")
    assert p.loc["B", "yes_1917"] == 30
    assert p.loc["A", "d_yes_share"] == pytest.approx(0.5 - 0.6)
    assert p.loc["B", "d_yes_share"] == pytest.approx(0.3 - 0.4)
    assert p.loc["B", "d_log_enrolled"] == pytest.approx(0.0)
    assert p["both_years"].all()


def test_division_sum_check(returns):
    official = pd.DataFrame({"year": [1916, 1917], "division": ["D", "D"],
                             "yes": [100, 81], "no": [100, 120], "informal": [3, 3]})
    res = check_division_sums(returns, official)
    bad = res[~res["match"]]
    assert len(bad) == 1
    assert bad.iloc[0]["column"] == "yes" and bad.iloc[0]["difference"] == -1


def test_validation_sample_size_and_error_rate(returns):
    s = draw_validation_sample(returns, frac=0.10)
    assert len(s) == int(np.ceil(0.1 * len(returns) * 3))
    s["checked_value"] = s["transcribed_value"]
    assert error_rate(s)["error_rate"] == 0.0
    s.loc[0, "checked_value"] = s.loc[0, "transcribed_value"] + 1
    assert error_rate(s)["n_errors"] == 1
