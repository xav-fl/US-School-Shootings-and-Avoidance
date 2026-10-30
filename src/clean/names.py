"""Place-name standardisation for historical NSW addresses.

Records give places in forms such as "West Maitland, N.S.W.",
"c/o Post Office, Wallsend, NSW" or "Glen Innes, New England". The functions
here reduce these to a comparable key before gazetteer matching. They do not
resolve ambiguity; that is the matcher's job.
"""

from __future__ import annotations

import re
import unicodedata

STATE_TOKENS = {
    "nsw", "n s w", "new south wales", "australia", "aust", "n.s.w",
}

# Expansions applied to whole tokens after lower-casing.
ABBREVIATIONS = {
    "st": "saint",  # only applied at start of a name; see below
    "mt": "mount",
    "pt": "port",
    "nth": "north",
    "sth": "south",
    "w": "west",
    "e": "east",
    "n": "north",
    "s": "south",
}

NOISE_PATTERNS = [
    r"\bc/o\b.*?,",              # "c/o Mrs Smith," prefixes
    r"\bpost office\b",
    r"\bp\.?\s?o\.?\b",
    r"\bvia\b.*$",               # "Bundarra via Armidale" -> keep first place
    r"\b\d+[a-z]?\b",            # street numbers
]

STREET_WORDS = r"\b(street|st\.|road|rd|lane|avenue|ave|terrace|tce|parade)\b"


def strip_accents(s: str) -> str:
    return "".join(c for c in unicodedata.normalize("NFKD", s) if not unicodedata.combining(c))


def locality_from_address(address: str) -> str:
    """Pick the locality component of a free-text address.

    Heuristic: split on commas, drop state/country tokens and any component that
    looks like a street, and return the last remaining component.
    """
    if not address:
        return ""
    parts = [p.strip() for p in address.split(",") if p.strip()]
    keep = []
    for p in parts:
        low = p.lower().strip(" .")
        if low in STATE_TOKENS or low.replace(".", "").strip() in STATE_TOKENS:
            continue
        if re.search(STREET_WORDS, low):
            continue
        keep.append(p)
    return keep[-1] if keep else parts[0]


def normalise_place(name: str) -> str:
    """Lower-case, strip punctuation and noise, expand common abbreviations."""
    if not name:
        return ""
    s = strip_accents(name).lower()
    # Remove state/country before punctuation is stripped, so "N.S.W." is not
    # read as the compass abbreviations "n s w".
    s = re.sub(r"\bn\.?\s?s\.?\s?w\b\.?|\bnew south wales\b|\baustralia\b|\baust\b\.?", " ", s)
    for pat in NOISE_PATTERNS:
        s = re.sub(pat, " ", s)
    s = s.replace("'", "")
    s = re.sub(r"[^a-z\s]", " ", s)
    tokens = s.split()
    out = []
    for i, t in enumerate(tokens):
        if t == "st":
            out.append("saint" if i == 0 else t)
        elif t in ABBREVIATIONS and t != "st":
            out.append(ABBREVIATIONS[t])
        else:
            out.append(t)
    s = " ".join(out)
    for tok in sorted(STATE_TOKENS, key=len, reverse=True):
        s = re.sub(rf"\b{tok}\b", " ", s)
    return re.sub(r"\s+", " ", s).strip()
