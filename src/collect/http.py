"""Shared HTTP session: cached, throttled, and identified.

Every automated request in this project must go through `polite_session()`.
The session:
  * caches every response on disk (requests-cache, SQLite backend) so that a
    record is fetched from the source at most once;
  * waits at least `min_interval` seconds between uncached requests to the same host;
  * sends a User-Agent string that names the project and a contact address.

Raw responses that are used as data must also be saved to data/raw/ and logged
in data/PROVENANCE.md; the HTTP cache is a convenience, not an archive.
"""

from __future__ import annotations

import os
import time
from pathlib import Path
from urllib.parse import urlparse

import requests_cache

REPO_ROOT = Path(__file__).resolve().parents[2]
CACHE_PATH = REPO_ROOT / "cache" / "http_cache"

USER_AGENT = (
    "WarDeathsConscriptionPilot/0.1 "
    "(academic research, non-commercial; contact: "
    + os.environ.get("PROJECT_CONTACT_EMAIL", "see README")
    + ")"
)

# Conservative defaults, in seconds between uncached requests to one host.
DEFAULT_MIN_INTERVAL = 2.0


class ThrottledSession(requests_cache.CachedSession):
    """CachedSession that sleeps between uncached requests to the same host."""

    def __init__(self, *args, min_interval: float = DEFAULT_MIN_INTERVAL, **kwargs):
        super().__init__(*args, **kwargs)
        self.min_interval = min_interval
        self._last_request: dict[str, float] = {}

    def request(self, method, url, *args, **kwargs):
        host = urlparse(url).netloc
        # Only throttle when the response is not already cached.
        if not self.cache.contains(request=self._prepare(method, url, kwargs)):
            wait = self.min_interval - (time.monotonic() - self._last_request.get(host, 0.0))
            if wait > 0:
                time.sleep(wait)
            self._last_request[host] = time.monotonic()
        return super().request(method, url, *args, **kwargs)

    def _prepare(self, method, url, kwargs):
        import requests

        req = requests.Request(
            method=method,
            url=url,
            params=kwargs.get("params"),
            headers={**self.headers, **(kwargs.get("headers") or {})},
        )
        return self.prepare_request(req)


def polite_session(min_interval: float = DEFAULT_MIN_INTERVAL,
                   cache_path: Path = CACHE_PATH) -> ThrottledSession:
    cache_path.parent.mkdir(parents=True, exist_ok=True)
    session = ThrottledSession(
        str(cache_path),
        backend="sqlite",
        expire_after=-1,  # never expire: historical records do not change
        allowable_codes=(200, 404),
        min_interval=min_interval,
    )
    session.headers["User-Agent"] = USER_AGENT
    return session
