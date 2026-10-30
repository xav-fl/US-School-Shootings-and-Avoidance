"""Pilot diagnostics: kill tests A-F (Stage 2).

Run as a script once the pilot panels exist:

    python -m src.analysis.diagnostics

Inputs (all built in Stage 1):
  data/final/outcome_panel.csv      one row per unit (see src/build/outcome.py)
  data/final/dose_panel.csv         one row per unit (see src/build/dose.py)
  data/final/battalion_shares.csv   unit_id, battalion, enlisted (to 28 Oct 1916)
  data/final/battalion_shocks.csv   battalion, shock (national window death rate)

If any input is missing the script writes nothing and exits with a message:
it never substitutes simulated data for missing pilot data.
"""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd
import statsmodels.api as sm
from scipy import stats

REPO_ROOT = Path(__file__).resolve().parents[2]
FINAL = REPO_ROOT / "data" / "final"

# Kill-test thresholds (set before seeing data; change only with a DECISION_LOG entry).
MIN_EFFECTIVE_BATTALIONS = 10      # Kill test C
BALANCE_ALPHA = 0.05               # Kill test A joint F-test
BALANCE_SUBSTANTIVE_PP = 2.0       # Kill test A: pp of 1916 Yes share per 1 SD of dose


# ---------------------------------------------------------------- helpers

def _ols(y: pd.Series, X: pd.DataFrame, cluster: pd.Series | None = None):
    Xc = sm.add_constant(X, has_constant="add")
    model = sm.OLS(y, Xc, missing="drop")
    if cluster is not None:
        keep = y.notna() & X.notna().all(axis=1)
        return model.fit(cov_type="cluster", cov_kwds={"groups": cluster[keep]})
    return model.fit(cov_type="HC1")


def residualise(v: pd.Series | np.ndarray, controls: pd.DataFrame | None) -> np.ndarray:
    v = np.asarray(v, dtype=float)
    if controls is None or controls.shape[1] == 0:
        return v - v.mean()
    C = sm.add_constant(np.asarray(controls, dtype=float), has_constant="add")
    beta, *_ = np.linalg.lstsq(C, v, rcond=None)
    return v - C @ beta


# ---------------------------------------------------------------- Kill test A

def balance_table(df: pd.DataFrame, dose: str, characteristics: list[str],
                  controls: list[str]) -> pd.DataFrame:
    """Each pre-period characteristic regressed on the (standardised) dose plus controls."""
    z = (df[dose] - df[dose].mean()) / df[dose].std()
    rows = []
    for c in characteristics:
        X = pd.concat([z.rename("dose_sd"), df[controls]], axis=1)
        r = _ols(df[c], X)
        lo, hi = r.conf_int().loc["dose_sd"]
        rows.append({"characteristic": c, "coef_per_sd_dose": r.params["dose_sd"],
                     "se": r.bse["dose_sd"], "p": r.pvalues["dose_sd"],
                     "ci_low": lo, "ci_high": hi, "n": int(r.nobs)})
    return pd.DataFrame(rows)


def joint_balance_test(df: pd.DataFrame, dose: str, characteristics: list[str],
                       controls: list[str]) -> dict:
    """Dose regressed on all characteristics plus controls; F-test that the
    characteristics are jointly zero (robust Wald)."""
    X = df[characteristics + controls]
    r = _ols(df[dose], X)
    R = np.zeros((len(characteristics), len(r.params)))
    for i, c in enumerate(characteristics):
        R[i, list(r.params.index).index(c)] = 1
    f = r.f_test(R)
    return {"F": float(np.squeeze(f.fvalue)), "p": float(f.pvalue),
            "df_num": int(f.df_num), "df_denom": int(f.df_denom), "n": int(r.nobs)}


def binned_scatter(x: pd.Series, y: pd.Series, controls: pd.DataFrame | None = None,
                   bins: int = 10) -> pd.DataFrame:
    """Residualised binned scatter (means of y within quantile bins of x)."""
    xr = residualise(x, controls) + np.mean(x)
    yr = residualise(y, controls) + np.mean(y)
    q = pd.qcut(xr, q=min(bins, len(np.unique(xr))), duplicates="drop", labels=False)
    return (pd.DataFrame({"x": xr, "y": yr, "bin": q})
              .groupby("bin").agg(x=("x", "mean"), y=("y", "mean"), n=("x", "size"))
              .reset_index())


def rotemberg_weights(shares: pd.DataFrame, shocks: pd.Series, x: pd.Series,
                      controls: pd.DataFrame | None = None) -> pd.DataFrame:
    """Rotemberg weights (Goldsmith-Pinkham, Sorkin and Swift 2020).

    shares: units x battalions (rows aligned with x).
    shocks: battalion -> shock g_k.
    x:      the exposure variable the Bartik instrument predicts (e.g. actual
            deaths per 1,000); for a reduced-form design pass the dose itself.
    alpha_k = g_k * Z_k' M x / sum_k g_k * Z_k' M x, where M residualises on controls.
    """
    g = shocks.reindex(shares.columns).fillna(0).to_numpy()
    Z = shares.to_numpy(dtype=float)
    Zr = np.column_stack([residualise(Z[:, k], controls) for k in range(Z.shape[1])])
    xr = residualise(x, controls)
    num = g * (Zr.T @ xr)
    alpha = num / num.sum()
    out = pd.DataFrame({"battalion": shares.columns, "shock": g, "alpha": alpha})
    return out.sort_values("alpha", key=np.abs, ascending=False).reset_index(drop=True)


def shock_level_balance(shocks: pd.DataFrame, exposure: pd.Series,
                        characteristics: list[str]) -> pd.DataFrame:
    """Borusyak-Hull-Jaravel style balance: battalion shocks regressed on
    battalion-level average characteristics, weighted by total exposure s_k."""
    rows = []
    for c in characteristics:
        X = sm.add_constant(shocks[[c]])
        r = sm.WLS(shocks["shock"], X, weights=exposure.reindex(shocks.index)).fit(cov_type="HC1")
        rows.append({"characteristic": c, "coef": r.params[c], "se": r.bse[c],
                     "p": r.pvalues[c], "n_battalions": int(r.nobs)})
    return pd.DataFrame(rows)


# ---------------------------------------------------------------- Kill test B

def electorate_change(df: pd.DataFrame, dose: str, outcomes: list[str],
                      controls: list[str]) -> pd.DataFrame:
    rows = []
    for o in outcomes:
        if o not in df.columns:
            continue
        r = _ols(df[o], df[[dose] + controls])
        lo, hi = r.conf_int().loc[dose]
        rows.append({"outcome": o, "coef": r.params[dose], "se": r.bse[dose],
                     "p": r.pvalues[dose], "ci_low": lo, "ci_high": hi, "n": int(r.nobs)})
    return pd.DataFrame(rows)


# ---------------------------------------------------------------- Kill test C

def effective_battalions(weights: pd.Series) -> float:
    """Inverse Herfindahl of absolute normalised weights (1 / sum w_k^2)."""
    w = np.abs(np.asarray(weights, dtype=float))
    if w.sum() == 0:
        return 0.0
    w = w / w.sum()
    return float(1 / np.sum(w ** 2))


def residual_variation_by_battalion(shares: pd.DataFrame, shocks: pd.Series,
                                    controls: pd.DataFrame | None = None) -> pd.DataFrame:
    """Share of the residualised dose's variance attributable to each battalion.

    The dose is B = sum_k Z_k g_k. Each component's covariance with the
    residualised B, divided by Var(residualised B), gives a decomposition that
    sums to one.
    """
    g = shocks.reindex(shares.columns).fillna(0).to_numpy()
    Z = shares.to_numpy(dtype=float)
    comps = Z * g
    B = residualise(comps.sum(axis=1), controls)
    contrib = np.array([np.dot(residualise(comps[:, k], controls), B) for k in range(Z.shape[1])])
    share = contrib / np.dot(B, B) if np.dot(B, B) > 0 else contrib * np.nan
    return (pd.DataFrame({"battalion": shares.columns, "variance_share": share})
              .sort_values("variance_share", ascending=False).reset_index(drop=True))


# ---------------------------------------------------------------- Kill test D

def akm_se(y: np.ndarray, x: np.ndarray, shares: np.ndarray,
           controls: np.ndarray | None = None) -> tuple[float, float]:
    """Coefficient and Adão-Kolesár-Morales (2019) standard error for a
    shift-share regressor x = shares @ g, without the null-imposed refinement.

    V = sum_k (sum_i w_ik e_i)^2 * ghat_k^2 / (sum_i xr_i^2)^2
    where xr is x residualised on controls, e the OLS residual, and ghat the
    coefficients from regressing xr on residualised shares.
    """
    xr = residualise(x, None if controls is None else pd.DataFrame(controls))
    yr = residualise(y, None if controls is None else pd.DataFrame(controls))
    beta = float(xr @ yr / (xr @ xr))
    e = yr - beta * xr
    Wr = np.column_stack([residualise(shares[:, k], None if controls is None
                                      else pd.DataFrame(controls))
                          for k in range(shares.shape[1])])
    ghat, *_ = np.linalg.lstsq(Wr, xr, rcond=None)
    R = shares.T @ e
    var = float(np.sum((R * ghat) ** 2) / (xr @ xr) ** 2)
    return beta, float(np.sqrt(var))


def analytic_mde(sd_resid_y: float, sd_resid_x: float, n_units: int,
                 effective_clusters: float, alpha: float = 0.05,
                 power: float = 0.80) -> dict:
    """Minimum detectable effect for a linear regression slope.

    SE ~ sd_e / (sqrt(n) * sd_x) inflated by sqrt(n / effective_clusters)
    as a conservative design effect when variation comes from few shocks.
    Returned in the units of y per unit of x.
    """
    deff = max(1.0, n_units / max(effective_clusters, 1.0)) ** 0.5
    se = sd_resid_y / (np.sqrt(n_units) * sd_resid_x) * deff
    t = stats.norm.ppf(1 - alpha / 2) + stats.norm.ppf(power)
    return {"se": se, "mde": t * se, "design_effect": deff}


def simulate_mde(sd_resid_y: float, n_units: int, n_battalions: int,
                 battalions_per_unit: int, shock_sd: float, enlist_per1000: float,
                 effects: np.ndarray, n_sims: int = 500, alpha: float = 0.05,
                 seed: int = 1917) -> pd.DataFrame:
    """Monte Carlo power for the national design under stated assumptions.

    Each unit sends its enlistees to `battalions_per_unit` battalions drawn at
    random (Dirichlet shares). Battalion window death rates ~ N(mean, shock_sd)
    truncated at 0. Dose = enlist_per1000 * sum_k share_k * g_k (deaths per
    1,000). y = effect * dose + e, e ~ N(0, sd_resid_y). Inference by AKM SE.
    Returns rejection rate by effect size.
    """
    rng = np.random.default_rng(seed)
    rows = []
    for eff in effects:
        rej = 0
        for _ in range(n_sims):
            W = np.zeros((n_units, n_battalions))
            for i in range(n_units):
                ks = rng.choice(n_battalions, size=battalions_per_unit, replace=False)
                W[i, ks] = rng.dirichlet(np.ones(battalions_per_unit))
            g = np.clip(rng.normal(0.15, shock_sd, n_battalions), 0, None)
            x = enlist_per1000 * (W @ g)
            y = eff * x + rng.normal(0, sd_resid_y, n_units)
            b, se = akm_se(y, x, W)
            rej += abs(b / se) > stats.norm.ppf(1 - alpha / 2)
        rows.append({"effect_per_death_per1000": eff, "power": rej / n_sims})
    return pd.DataFrame(rows)


# ---------------------------------------------------------------- Kill test E

def placebo(df: pd.DataFrame, outcome: str, placebo_dose: str,
            controls: list[str]) -> pd.DataFrame:
    """E.g. change in Yes share on unpublished window deaths per 1,000, or on
    pre-window deaths per 1,000 with the 1916 Yes share among the controls."""
    return electorate_change(df, placebo_dose, [outcome], controls)


# ---------------------------------------------------------------- Kill test F

def balance_excluding(df: pd.DataFrame, mask_exclude: pd.Series, **kwargs) -> pd.DataFrame:
    return balance_table(df.loc[~mask_exclude.fillna(False)], **kwargs)


# ---------------------------------------------------------------- driver

REQUIRED = ["outcome_panel.csv", "dose_panel.csv", "battalion_shares.csv",
            "battalion_shocks.csv"]


def main() -> int:
    missing = [f for f in REQUIRED if not (FINAL / f).exists()]
    if missing:
        print("Kill tests not run: missing pilot inputs in data/final/: " + ", ".join(missing))
        print("See docs/DECISION_LOG.md and reports/pilot_report.md for status.")
        return 1
    # Full pipeline is wired in reports/pilot_report.md once inputs exist.
    raise NotImplementedError("Driver to be completed when pilot panels exist.")


if __name__ == "__main__":
    sys.exit(main())
