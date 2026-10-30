"""Assignment of matched places to referendum subdivisions.

Three rules, applied in order:
  1. name rule: the place name equals a subdivision name (most rural
     subdivisions were named after their principal town);
  2. crosswalk rule: an explicit place -> subdivision table, used for urban
     suburbs and for places documented in electoral rolls;
  3. nearest polling place: if booth coordinates are known, assign to the
     subdivision of the nearest booth within `max_km`.
Records that none of the rules assign stay unassigned and are reported.
"""

from __future__ import annotations

import numpy as np
import pandas as pd

from src.clean.names import normalise_place

EARTH_RADIUS_KM = 6371.0


def haversine_km(lat1, lon1, lat2, lon2):
    lat1, lon1, lat2, lon2 = map(np.radians, (lat1, lon1, lat2, lon2))
    a = (np.sin((lat2 - lat1) / 2) ** 2
         + np.cos(lat1) * np.cos(lat2) * np.sin((lon2 - lon1) / 2) ** 2)
    return 2 * EARTH_RADIUS_KM * np.arcsin(np.sqrt(a))


def assign_subdivisions(places: pd.DataFrame, subdivisions: pd.DataFrame,
                        crosswalk: pd.DataFrame | None = None,
                        booths: pd.DataFrame | None = None,
                        max_km: float = 25.0) -> pd.DataFrame:
    """Assign each place to a subdivision.

    places:       columns `place` (raw or matched name), optional `lat`, `lon`.
    subdivisions: columns `subdivision`, `division`.
    crosswalk:    columns `place`, `subdivision`.
    booths:       columns `subdivision`, `lat`, `lon`.
    Returns `places` with `subdivision`, `division` and `assign_rule` added.
    """
    out = places.copy()
    out["subdivision"] = pd.NA
    out["assign_rule"] = pd.NA
    key = out["place"].map(normalise_place)

    sub_key = subdivisions.assign(k=subdivisions["subdivision"].map(normalise_place))
    by_name = dict(zip(sub_key["k"], sub_key["subdivision"]))
    hit = key.map(by_name)
    m = hit.notna()
    out.loc[m, "subdivision"] = hit[m]
    out.loc[m, "assign_rule"] = "name"

    if crosswalk is not None and len(crosswalk):
        cw = dict(zip(crosswalk["place"].map(normalise_place), crosswalk["subdivision"]))
        hit = key.map(cw)
        m = out["subdivision"].isna() & hit.notna()
        out.loc[m, "subdivision"] = hit[m]
        out.loc[m, "assign_rule"] = "crosswalk"

    if booths is not None and len(booths) and {"lat", "lon"} <= set(out.columns):
        todo = out["subdivision"].isna() & out["lat"].notna() & out["lon"].notna()
        for i in out.index[todo]:
            d = haversine_km(out.at[i, "lat"], out.at[i, "lon"],
                             booths["lat"].to_numpy(), booths["lon"].to_numpy())
            j = int(np.argmin(d))
            if d[j] <= max_km:
                out.at[i, "subdivision"] = booths["subdivision"].iloc[j]
                out.at[i, "assign_rule"] = "nearest_booth"

    out = out.merge(subdivisions[["subdivision", "division"]].drop_duplicates(),
                    on="subdivision", how="left")
    return out
