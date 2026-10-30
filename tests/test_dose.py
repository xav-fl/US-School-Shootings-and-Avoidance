import pandas as pd
import pytest

from src.build.dose import (battalion_shocks_loo, count_deaths, enlistment_timing_shares,
                            per_1000, predicted_dose, share_matrix)


def test_count_deaths_windows_and_publication():
    d = pd.DataFrame({
        "unit_id": ["A", "A", "A", "A", "B"],
        "date_of_death": ["1916-10-28", "1916-10-29", "1917-12-19", "1917-12-20", "1917-05-03"],
        "first_published": ["1916-11-10", "1916-11-20", None, None, "1917-12-20"],
    })
    c = count_deaths(d).set_index("unit_id")
    # 28 Oct 1916 is the last pre-window day; 29 Oct and 19 Dec are in the window.
    assert c.loc["A", "deaths_pre"] == 1
    assert c.loc["A", "deaths_window"] == 2
    assert c.loc["A", "deaths_known"] == 1
    assert c.loc["A", "deaths_unpublished"] == 1
    # Published on polling day itself is not "known before the vote".
    assert c.loc["B", "deaths_known"] == 0 and c.loc["B", "deaths_unpublished"] == 1


def test_per_1000_fills_zero():
    pop = pd.DataFrame({"unit_id": ["A", "B"], "pop_1911": [2000, 1000]})
    counts = pd.DataFrame({"unit_id": ["A"], "deaths_window": [4]})
    out = per_1000(counts, pop, ["deaths_window"]).set_index("unit_id")
    assert out.loc["A", "deaths_window_per1000"] == 2.0
    assert out.loc["B", "deaths_window_per1000"] == 0.0


@pytest.fixture
def local():
    return pd.DataFrame({"unit_id": ["A", "A", "B"],
                         "battalion": ["33", "35", "33"],
                         "enlisted": [10, 30, 20],
                         "deaths": [2, 3, 5]})


@pytest.fixture
def national():
    return pd.DataFrame({"battalion": ["33", "35"], "enlisted": [1000, 1000],
                         "deaths": [100, 50]})


def test_leave_one_out_excludes_own_men(local, national):
    s = battalion_shocks_loo(local, national).set_index(["unit_id", "battalion"])
    assert s.loc[("A", "33"), "shock_loo"] == pytest.approx(98 / 990)
    assert s.loc[("B", "33"), "shock_loo"] == pytest.approx(95 / 980)
    assert s.loc[("A", "35"), "shock_loo"] == pytest.approx(47 / 970)


def test_predicted_dose(local, national):
    pop = pd.DataFrame({"unit_id": ["A", "B", "C"], "pop_1911": [1000, 2000, 500]})
    p = predicted_dose(local, national, pop).set_index("unit_id")
    exp_a = 10 * 98 / 990 + 30 * 47 / 970
    assert p.loc["A", "predicted_deaths"] == pytest.approx(exp_a)
    assert p.loc["A", "predicted_dose"] == pytest.approx(exp_a)  # pop 1000
    assert p.loc["A", "predicted_rate"] == pytest.approx(exp_a / 40)
    assert p.loc["C", "predicted_dose"] == 0


def test_loo_rejects_inconsistent_totals(local, national):
    bad = national.assign(enlisted=[5, 1000])
    with pytest.raises(ValueError):
        battalion_shocks_loo(local, bad)


def test_shares_and_timing(local):
    W = share_matrix(local)
    assert W.sum(axis=1).tolist() == [1.0, 1.0]
    e = pd.DataFrame({"unit_id": ["A", "A", "A", "B"], "enlist_year": [1914, 1915, 1915, 1916]})
    t = enlistment_timing_shares(e).set_index("unit_id")
    assert t.loc["A", "enlist_share_1915"] == pytest.approx(2 / 3)
