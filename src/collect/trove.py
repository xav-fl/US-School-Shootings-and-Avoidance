"""Minimal Trove API v3 client for newspaper searches.

Used for two tasks:
  1. finding referendum results printed by subdivision or polling place
     (Stage 0.3 / 1.1);
  2. finding the date a soldier's death was first published in a casualty
     list (Stage 1.4, "deaths known before the vote").

Requires a Trove API key in the TROVE_API_KEY environment variable
(see docs/HUMAN_TASKS.md). The API terms of use must be accepted by the key
holder before use. Rate limits are set per key; check the key's limit in the
Trove account and set TROVE_MIN_INTERVAL accordingly (default: 1.5 s, i.e.
40 requests per minute, which is below any limit we have seen documented).
"""

from __future__ import annotations

import os
from datetime import date

from .http import polite_session

API_ROOT = "https://api.trove.nla.gov.au/v3"


class TroveClient:
    def __init__(self, api_key: str | None = None, min_interval: float | None = None):
        self.api_key = api_key or os.environ.get("TROVE_API_KEY")
        if not self.api_key:
            raise RuntimeError("TROVE_API_KEY is not set; see docs/HUMAN_TASKS.md")
        interval = min_interval or float(os.environ.get("TROVE_MIN_INTERVAL", "1.5"))
        self.session = polite_session(min_interval=interval)
        self.session.headers["X-API-KEY"] = self.api_key

    def search_newspapers(self, query: str, start: date | None = None, end: date | None = None,
                          state: str | None = "New South Wales", n: int = 100,
                          cursor: str = "*") -> dict:
        params = {
            "q": query,
            "category": "newspaper",
            "encoding": "json",
            "n": n,
            "s": cursor,
            "reclevel": "full",
            "sortby": "dateasc",
        }
        if start or end:
            # Trove supports a Solr-style date range in the query string.
            lo = f"{start.isoformat()}T00:00:00Z" if start else "*"
            hi = f"{end.isoformat()}T00:00:00Z" if end else "*"
            params["q"] = f"{query} date:[{lo} TO {hi}]"
        if state:
            params["l-state"] = state
        params = {k: v for k, v in params.items() if v is not None}
        resp = self.session.get(f"{API_ROOT}/result", params=params, timeout=60)
        resp.raise_for_status()
        return resp.json()

    def first_publication(self, surname: str, service_number: str,
                          after: date, before: date) -> date | None:
        """Earliest article date in [after, before] matching surname and service number.

        Casualty lists usually print regimental numbers next to names, so the
        conjunction is a strict test. A None result means "not found", which is
        not the same as "not published": OCR errors cause false negatives, and
        the human validation sample in Stage 1.4 must estimate that rate.
        """
        q = f'"{surname}" AND "{service_number}"'
        data = self.search_newspapers(q, start=after, end=before)
        dates = []
        for cat in data.get("category", []):
            for art in cat.get("records", {}).get("article", []):
                d = art.get("date")
                if d:
                    d = date.fromisoformat(d)
                    if after <= d <= before:
                        dates.append(d)
        return min(dates) if dates else None
