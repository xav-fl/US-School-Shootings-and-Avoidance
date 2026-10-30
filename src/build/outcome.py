"""Construction of the outcome panel from validated subdivision returns.

Input: data/raw/referenda/*.csv, one row per subdivision per year with columns
  year, division, subdivision, unit_id, yes, no, informal, enrolled (optional),
  source_ref.
`unit_id` is the stable unit from the 1916-1917 crosswalk (Stage 0.4); where
boundaries did not change it equals the subdivision name.

Output: data/final/outcome_panel.csv, one row per stable unit.
"""

from __future__ import annotations

import numpy as np
import pandas as pd


def add_shares(df: pd.DataFrame) -> pd.DataFrame:
    d = df.copy()
    d["formal"] = d["yes"] + d["no"]
    d["total_votes"] = d["formal"] + d.get("informal", 0)
    d["yes_share"] = d["yes"] / d["formal"]
    if "enrolled" in d.columns:
        d["turnout"] = d["total_votes"] / d["enrolled"]
        d["yes_share_enrolled"] = d["yes"] / d["enrolled"]
    return d


def aggregate_to_units(df: pd.DataFrame) -> pd.DataFrame:
    """Sum counts to stable units (needed where boundaries changed)."""
    counts = [c for c in ["yes", "no", "informal", "enrolled"] if c in df.columns]
    agg = df.groupby(["year", "division", "unit_id"], as_index=False)[counts].sum(min_count=1)
    return add_shares(agg)


def outcome_panel(df: pd.DataFrame, y1: int = 1916, y2: int = 1917) -> pd.DataFrame:
    """Wide panel with levels for both years and 1917-minus-1916 changes."""
    units = aggregate_to_units(df)
    a = units[units["year"] == y1].drop(columns="year").set_index(["division", "unit_id"])
    b = units[units["year"] == y2].drop(columns="year").set_index(["division", "unit_id"])
    wide = a.add_suffix(f"_{y1}").join(b.add_suffix(f"_{y2}"), how="outer")
    wide["d_yes_share"] = wide[f"yes_share_{y2}"] - wide[f"yes_share_{y1}"]
    if f"enrolled_{y1}" in wide.columns:
        wide["d_log_enrolled"] = np.log(wide[f"enrolled_{y2}"]) - np.log(wide[f"enrolled_{y1}"])
        wide["d_turnout"] = wide[f"turnout_{y2}"] - wide[f"turnout_{y1}"]
        wide["d_yes_share_enrolled"] = (wide[f"yes_share_enrolled_{y2}"]
                                        - wide[f"yes_share_enrolled_{y1}"])
    wide["both_years"] = wide[f"yes_share_{y1}"].notna() & wide[f"yes_share_{y2}"].notna()
    return wide.reset_index()
