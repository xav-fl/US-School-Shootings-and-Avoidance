"""Validation of transcribed referendum returns.

Two checks are required for every transcription (CLAUDE.md, principle 4):
  1. subdivision values must sum to the official division totals;
  2. a random 10% sample of transcribed cells must be re-checked against the
     page image, and the error rate reported.
"""

from __future__ import annotations

import numpy as np
import pandas as pd

COUNT_COLS = ["yes", "no", "informal"]


def check_division_sums(subdiv: pd.DataFrame, divisions: pd.DataFrame,
                        cols: list[str] = COUNT_COLS) -> pd.DataFrame:
    """Compare summed subdivision counts with official division totals.

    subdiv:    one row per (year, division, subdivision) with count columns.
    divisions: one row per (year, division) with the official totals.
    Returns one row per (year, division, column) with the sum, official value,
    difference and a boolean `match`.
    """
    cols = [c for c in cols if c in subdiv.columns and c in divisions.columns]
    sums = subdiv.groupby(["year", "division"], as_index=False)[cols].sum()
    merged = sums.merge(divisions[["year", "division", *cols]], on=["year", "division"],
                        how="outer", suffixes=("_sum", "_official"), indicator=True)
    rows = []
    for _, r in merged.iterrows():
        for c in cols:
            s, o = r.get(f"{c}_sum"), r.get(f"{c}_official")
            rows.append({
                "year": r["year"], "division": r["division"], "column": c,
                "subdivision_sum": s, "official": o,
                "difference": (s - o) if pd.notna(s) and pd.notna(o) else np.nan,
                "match": bool(pd.notna(s) and pd.notna(o) and s == o),
                "coverage": r["_merge"],
            })
    return pd.DataFrame(rows)


def draw_validation_sample(df: pd.DataFrame, frac: float = 0.10, seed: int = 20161028,
                           cols: list[str] = COUNT_COLS) -> pd.DataFrame:
    """Draw a random sample of transcribed *cells* for re-checking against images.

    Returns a long table (row id, column, transcribed value) with an empty
    `checked_value` column for the human or second pass to fill in.
    """
    long = (df.reset_index().rename(columns={"index": "row_id"})
              .melt(id_vars=["row_id", "year", "division", "subdivision", "source_ref"],
                    value_vars=[c for c in cols if c in df.columns],
                    var_name="column", value_name="transcribed_value"))
    n = max(1, int(np.ceil(frac * len(long))))
    sample = long.sample(n=n, random_state=seed).sort_values(["year", "division", "subdivision"])
    sample["checked_value"] = pd.NA
    return sample.reset_index(drop=True)


def error_rate(sample: pd.DataFrame) -> dict:
    """Error rate in a completed validation sample (cells, not rows)."""
    done = sample.dropna(subset=["checked_value"])
    if done.empty:
        return {"n_checked": 0, "n_errors": 0, "error_rate": np.nan}
    errs = (done["transcribed_value"].astype(float) != done["checked_value"].astype(float)).sum()
    return {"n_checked": int(len(done)), "n_errors": int(errs),
            "error_rate": float(errs / len(done))}
