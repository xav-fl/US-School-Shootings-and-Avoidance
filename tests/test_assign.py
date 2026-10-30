import pandas as pd

from src.geo.assign import assign_subdivisions, haversine_km


def test_haversine_known_distance():
    # Newcastle to Maitland is roughly 30 km.
    d = haversine_km(-32.927, 151.776, -32.733, 151.556)
    assert 25 < d < 35


def test_assignment_rules_in_order():
    subs = pd.DataFrame({"subdivision": ["Armidale", "Wallsend", "Uralla"],
                         "division": ["New England", "Newcastle", "New England"]})
    places = pd.DataFrame({"place": ["Armidale", "Plattsburg", "Kentucky", "Nowhere"],
                           "lat": [None, None, -30.75, -20.0],
                           "lon": [None, None, 151.45, 140.0]})
    cw = pd.DataFrame({"place": ["Plattsburg"], "subdivision": ["Wallsend"]})
    booths = pd.DataFrame({"subdivision": ["Uralla"], "lat": [-30.64], "lon": [151.50]})
    out = assign_subdivisions(places, subs, crosswalk=cw, booths=booths)
    assert list(out["assign_rule"].fillna("none")) == ["name", "crosswalk",
                                                       "nearest_booth", "none"]
    assert list(out["division"].fillna("")) == ["New England", "Newcastle", "New England", ""]
