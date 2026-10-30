"""Tests of diagnostic functions on small synthetic inputs (test fixtures only)."""
import numpy as np
import pandas as pd
import pytest

from src.analysis.diagnostics import (akm_se, analytic_mde, balance_table, effective_battalions,
                                      joint_balance_test, residual_variation_by_battalion,
                                      rotemberg_weights)


def test_effective_battalions():
    assert effective_battalions([1, 1, 1, 1]) == pytest.approx(4)
    assert effective_battalions([1, 0, 0]) == pytest.approx(1)
    assert effective_battalions([0, 0]) == 0


def test_rotemberg_weights_sum_to_one():
    rng = np.random.default_rng(0)
    W = pd.DataFrame(rng.dirichlet(np.ones(5), size=40), columns=list("abcde"))
    g = pd.Series(rng.uniform(0.05, 0.3, 5), index=W.columns)
    x = W.to_numpy() @ g.to_numpy() + rng.normal(0, 0.01, 40)
    rw = rotemberg_weights(W, g, pd.Series(x))
    assert rw["alpha"].sum() == pytest.approx(1)


def test_variance_decomposition_sums_to_one():
    rng = np.random.default_rng(1)
    W = pd.DataFrame(rng.dirichlet(np.ones(6), size=50))
    g = pd.Series(rng.uniform(0.05, 0.3, 6), index=W.columns)
    v = residual_variation_by_battalion(W, g)
    assert v["variance_share"].sum() == pytest.approx(1)


def test_balance_detects_planted_imbalance():
    rng = np.random.default_rng(2)
    n = 200
    dose = rng.normal(size=n)
    df = pd.DataFrame({"dose": dose, "ctrl": rng.normal(size=n),
                       "yes1916": 0.5 + 0.05 * dose + rng.normal(0, 0.02, n),
                       "catholic": rng.normal(size=n)})
    t = balance_table(df, "dose", ["yes1916", "catholic"], ["ctrl"]).set_index("characteristic")
    assert t.loc["yes1916", "p"] < 0.001 and t.loc["catholic", "p"] > 0.001
    j = joint_balance_test(df, "dose", ["yes1916", "catholic"], ["ctrl"])
    assert j["p"] < 0.001 and j["df_num"] == 2


def test_akm_recovers_slope():
    rng = np.random.default_rng(3)
    n, k = 300, 20
    W = rng.dirichlet(np.ones(k), size=n)
    g = rng.uniform(0, 0.3, k)
    x = W @ g * 50
    y = 0.02 * x + rng.normal(0, 0.01, n)
    b, se = akm_se(y, x, W)
    assert abs(b - 0.02) < 4 * se and se > 0


def test_analytic_mde_monotone():
    a = analytic_mde(0.05, 1.0, 100, 50)
    b = analytic_mde(0.05, 1.0, 400, 50)
    assert b["mde"] < a["mde"] or b["design_effect"] > a["design_effect"]
    assert a["mde"] > 0
