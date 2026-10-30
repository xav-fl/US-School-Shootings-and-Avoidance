import pandas as pd
import pytest

from src.clean.names import locality_from_address, normalise_place
from src.geo.match import AUTO_ACCEPT, build_index, match_place, match_rates


@pytest.mark.parametrize("raw,expected", [
    ("West Maitland, N.S.W.", "west maitland"),
    ("Mt. Vincent", "mount vincent"),
    ("St Leonards", "saint leonards"),
    ("Nth Sydney", "north sydney"),
    ("Glen Innes, New South Wales", "glen innes"),
    ("O'Connell", "oconnell"),
    ("", ""),
])
def test_normalise_place(raw, expected):
    assert normalise_place(raw) == expected


def test_locality_from_address_drops_street_and_state():
    assert locality_from_address("14 Church Street, Wallsend, NSW") == "Wallsend"
    assert locality_from_address("Bundarra, N.S.W., Australia") == "Bundarra"


@pytest.fixture
def index():
    gaz = pd.DataFrame({"name": ["West Maitland", "East Maitland", "Armidale",
                                 "Tamworth", "Wallsend", "Glen Innes"]})
    return build_index(gaz)


def test_exact_match(index):
    r = match_place("West Maitland, N.S.W.", index)
    assert r["status"] == "exact" and r["match_key"] == "west maitland"


def test_fuzzy_accept_on_misspelling(index):
    r = match_place("Armidalle", index)
    assert r["score"] >= AUTO_ACCEPT and r["status"] == "fuzzy_accept"
    assert r["match_key"] == "armidale"


def test_unmatched_for_unrelated_place(index):
    assert match_place("Broken Hill", index)["status"] == "unmatched"


def test_ambiguous_when_tied(index):
    # "Maitland" is equally close to West and East Maitland.
    r = match_place("Maitland", index)
    assert r["status"] in {"ambiguous", "unmatched", "review"}
    assert r["status"] != "fuzzy_accept"


def test_match_rates_grouped():
    df = pd.DataFrame({"status": ["exact", "review", "fuzzy_accept", "unmatched"],
                       "urban": [True, True, False, False]})
    overall = match_rates(df)
    assert overall["match_rate"].iloc[0] == 0.5
    by = match_rates(df, by=["urban"]).set_index("urban")["match_rate"]
    assert by[True] == 0.5 and by[False] == 0.5
