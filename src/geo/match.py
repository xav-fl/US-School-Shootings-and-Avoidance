"""Fuzzy matching of record place names to the Geoscience Australia Gazetteer.

Matching rule (documented threshold):
  * exact match on the normalised key            -> status "exact"
  * best fuzzy score >= AUTO_ACCEPT (92)         -> status "fuzzy_accept"
  * REVIEW_FLOOR (80) <= best score < AUTO_ACCEPT -> status "review" (human/manual)
  * best score < REVIEW_FLOOR                     -> status "unmatched"
  * two or more candidates tie at the best score  -> status "ambiguous" (review)

The scorer is rapidfuzz's token_sort_ratio on normalised names, restricted to
gazetteer entries in NSW. All "review" and "ambiguous" rows go to
data/interim/match_review.csv for manual checking.
"""

from __future__ import annotations

import pandas as pd
from rapidfuzz import fuzz, process

from src.clean.names import normalise_place

AUTO_ACCEPT = 92
REVIEW_FLOOR = 80


def build_index(gazetteer: pd.DataFrame, name_col: str = "name") -> pd.DataFrame:
    g = gazetteer.copy()
    g["key"] = g[name_col].map(normalise_place)
    return g[g["key"] != ""]


def match_place(raw: str, index: pd.DataFrame, limit: int = 5) -> dict:
    key = normalise_place(raw)
    out = {"raw": raw, "key": key, "match_key": None, "score": 0.0,
           "status": "unmatched", "gaz_ids": []}
    if not key:
        return out
    exact = index[index["key"] == key]
    if len(exact):
        out.update(match_key=key, score=100.0, gaz_ids=list(exact.index))
        # Several gazetteer entries can share a name (e.g. a town and a parish).
        out["status"] = "exact"
        return out
    choices = index["key"].drop_duplicates().tolist()
    res = process.extract(key, choices, scorer=fuzz.token_sort_ratio, limit=limit)
    if not res:
        return out
    best_score = res[0][1]
    best = [r for r in res if r[1] == best_score]
    out["score"] = float(best_score)
    out["match_key"] = best[0][0]
    out["gaz_ids"] = list(index[index["key"] == best[0][0]].index)
    if len(best) > 1 and best_score >= REVIEW_FLOOR:
        out["status"] = "ambiguous"
    elif best_score >= AUTO_ACCEPT:
        out["status"] = "fuzzy_accept"
    elif best_score >= REVIEW_FLOOR:
        out["status"] = "review"
    return out


def match_places(raws: pd.Series, index: pd.DataFrame) -> pd.DataFrame:
    cache: dict[str, dict] = {}
    rows = []
    for r in raws.fillna(""):
        if r not in cache:
            cache[r] = match_place(r, index)
        rows.append(cache[r])
    return pd.DataFrame(rows, index=raws.index)


ACCEPTED = {"exact", "fuzzy_accept", "manual_accept"}


def match_rates(df: pd.DataFrame, by: list[str] | None = None,
                status_col: str = "status") -> pd.DataFrame:
    """Share of records with an accepted match, overall or by group."""
    d = df.assign(matched=df[status_col].isin(ACCEPTED))
    if not by:
        return pd.DataFrame({"n": [len(d)], "match_rate": [d["matched"].mean()]})
    return d.groupby(by)["matched"].agg(n="size", match_rate="mean").reset_index()
