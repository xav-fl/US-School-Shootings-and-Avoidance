"""Australian War Memorial Roll of Honour: single-record viewer for documentation.

The AWM's terms for this material permit personal, non-commercial research
use (see docs/access_terms.md). Whether bulk automated collection is
permitted has NOT been confirmed. Until docs/permissions/awm_bulk_access.md
records that it is, this module enforces a hard cap on the number of records
fetched, so it can only be used to document the record structure.

The same cap applies, separately, to the AIF Project (UNSW Canberra), whose
records may not be reproduced without permission; see `aif_record`.
"""

from __future__ import annotations

from pathlib import Path

from .http import REPO_ROOT, polite_session

DOC_RECORD_CAP = 50
PERMISSIONS = REPO_ROOT / "docs" / "permissions"


class RecordCapExceeded(RuntimeError):
    pass


class CappedFetcher:
    """Fetch at most `cap` distinct URLs unless a permission file exists."""

    def __init__(self, permission_file: Path, cap: int = DOC_RECORD_CAP,
                 min_interval: float = 5.0):
        self.permission_file = permission_file
        self.cap = cap
        self.session = polite_session(min_interval=min_interval)
        self.seen: set[str] = set()

    def permitted_in_bulk(self) -> bool:
        if not self.permission_file.exists():
            return False
        text = self.permission_file.read_text().lower()
        return "status: granted" in text

    def get(self, url: str):
        if url not in self.seen and len(self.seen) >= self.cap and not self.permitted_in_bulk():
            raise RecordCapExceeded(
                f"Cap of {self.cap} records reached and {self.permission_file.name} "
                "does not record permission ('status: granted')."
            )
        self.seen.add(url)
        return self.session.get(url, timeout=60)


def awm_fetcher() -> CappedFetcher:
    return CappedFetcher(PERMISSIONS / "awm_bulk_access.md")


def aif_fetcher() -> CappedFetcher:
    return CappedFetcher(PERMISSIONS / "aif_permission.md", min_interval=10.0)
