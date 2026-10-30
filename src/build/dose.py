"""Dose construction (Stage 1.4).

All functions take tidy record-level or count tables and return one row per
unit (stable subdivision). Dates are compared as `datetime64`.
"""

from __future__ import annotations

import pandas as pd

REF1 = pd.Timestamp("1916-10-28")
REF2 = pd.Timestamp("1917-12-20")
WINDOW = (pd.Timestamp("1916-10-29"), pd.Timestamp("1917-12-19"))     # inclusive
PRE_WINDOW = (pd.Timestamp("1915-04-25"), pd.Timestamp("1916-10-28"))  # inclusive


def in_window(dates: pd.Series, window: tuple[pd.Timestamp, pd.Timestamp]) -> pd.Series:
    d = pd.to_datetime(dates)
    return (d >= window[0]) & (d <= window[1])


def count_deaths(deaths: pd.DataFrame, unit_col: str = "unit_id",
                 date_col: str = "date_of_death") -> pd.DataFrame:
    """Deaths per unit in the treatment window and the pre-window.

    Also splits treatment-window deaths by whether the death was published
    before the second vote (`first_published` column, NaT if not found).
    """
    d = deaths.copy()
    d["window"] = in_window(d[date_col], WINDOW)
    d["pre_window"] = in_window(d[date_col], PRE_WINDOW)
    out = d.groupby(unit_col).agg(
        deaths_window=("window", "sum"),
        deaths_pre=("pre_window", "sum"),
    )
    if "first_published" in d.columns:
        pub = pd.to_datetime(d["first_published"])
        d["known"] = d["window"] & pub.notna() & (pub < REF2)
        d["unknown"] = d["window"] & ~d["known"]
        out = out.join(d.groupby(unit_col).agg(deaths_known=("known", "sum"),
                                                deaths_unpublished=("unknown", "sum")))
    return out.astype(int).reset_index()


def per_1000(counts: pd.DataFrame, pop: pd.DataFrame, cols: list[str],
             unit_col: str = "unit_id", pop_col: str = "pop_1911") -> pd.DataFrame:
    out = pop[[unit_col, pop_col]].merge(counts, on=unit_col, how="left")
    for c in cols:
        out[c] = out[c].fillna(0)
        out[f"{c}_per1000"] = 1000 * out[c] / out[pop_col]
    return out


def battalion_shocks_loo(local: pd.DataFrame, national: pd.DataFrame,
                         unit_col: str = "unit_id") -> pd.DataFrame:
    """Leave-one-out battalion death rates.

    local:    unit_col, battalion, enlisted (by 28 Oct 1916), deaths (window)
              for the units in the analysis sample.
    national: battalion, enlisted, deaths for ALL men of each battalion
              (Australia-wide).
    Returns unit_col, battalion, enlisted, shock_loo where
      shock_loo = (deaths_b - deaths_ib) / (enlisted_b - enlisted_ib).
    """
    m = local.merge(national, on="battalion", suffixes=("", "_nat"), how="left")
    if m["enlisted_nat"].isna().any():
        missing = sorted(m.loc[m["enlisted_nat"].isna(), "battalion"].unique())
        raise ValueError(f"National totals missing for battalions: {missing}")
    if ((m["enlisted"] > m["enlisted_nat"]) | (m["deaths"] > m["deaths_nat"])).any():
        raise ValueError("Local counts exceed national counts for some battalion")
    denom = m["enlisted_nat"] - m["enlisted"]
    m["shock_loo"] = (m["deaths_nat"] - m["deaths"]) / denom.where(denom > 0)
    return m[[unit_col, "battalion", "enlisted", "shock_loo"]]


def predicted_dose(local: pd.DataFrame, national: pd.DataFrame, pop: pd.DataFrame,
                   unit_col: str = "unit_id", pop_col: str = "pop_1911") -> pd.DataFrame:
    """Shift-share predicted deaths and predicted deaths per 1,000 population.

    predicted_deaths_i = sum_b enlisted_ib * shock_loo_ib
    predicted_dose_i   = 1000 * predicted_deaths_i / pop_i
    Also returns the share-weighted rate sum_b (enlisted_ib / enlisted_i) * shock.
    """
    s = battalion_shocks_loo(local, national, unit_col)
    s["contrib"] = s["enlisted"] * s["shock_loo"].fillna(0)
    agg = s.groupby(unit_col).agg(predicted_deaths=("contrib", "sum"),
                                  enlisted_total=("enlisted", "sum")).reset_index()
    agg["predicted_rate"] = agg["predicted_deaths"] / agg["enlisted_total"].where(
        agg["enlisted_total"] > 0)
    out = pop[[unit_col, pop_col]].merge(agg, on=unit_col, how="left")
    out[["predicted_deaths", "enlisted_total"]] = out[["predicted_deaths",
                                                      "enlisted_total"]].fillna(0)
    out["predicted_dose"] = 1000 * out["predicted_deaths"] / out[pop_col]
    return out


def enlistment_timing_shares(enlist: pd.DataFrame, unit_col: str = "unit_id",
                             year_col: str = "enlist_year") -> pd.DataFrame:
    """Share of local enlistees (1914-1916) who enlisted in each year."""
    e = enlist[enlist[year_col].isin([1914, 1915, 1916])]
    tab = pd.crosstab(e[unit_col], e[year_col], normalize="index")
    tab.columns = [f"enlist_share_{c}" for c in tab.columns]
    return tab.reset_index()


def share_matrix(local: pd.DataFrame, unit_col: str = "unit_id") -> pd.DataFrame:
    """Units x battalions matrix of enlistment shares (rows sum to 1)."""
    w = local.pivot_table(index=unit_col, columns="battalion", values="enlisted",
                          aggfunc="sum", fill_value=0)
    return w.div(w.sum(axis=1).where(w.sum(axis=1) > 0), axis=0).fillna(0)
