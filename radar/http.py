"""Shared HTTP with retries and an on-disk GET cache.

The cache exists so that re-running `fetch` while tuning weights doesn't burn
GitHub's search quota (30 req/min) or hammer anyone's free API.
"""
from __future__ import annotations

import hashlib
import json
import logging
import threading
import time
from pathlib import Path

import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

log = logging.getLogger("radar.http")

USER_AGENT = "radar/0.1 (+https://github.com/topics/project-discovery)"
GITHUB_API = "https://api.github.com"
# GitHub's search API allows 30 requests a minute. Every caller shares that
# budget, so the pacing lives here rather than in each of them: the topic
# queries alone are forty requests, and unpaced they lost eight to a 403.
SEARCH_INTERVAL = 2.1
_sleep = time.sleep              # replaced in tests


class Http:
    def __init__(self, cache_dir: Path, ttl: int = 1800, token: str | None = None):
        self.cache_dir = cache_dir
        self.ttl = ttl
        self.token = token
        self._search_lock = threading.Lock()
        self._last_search = 0.0
        self.session = requests.Session()
        self.session.headers["User-Agent"] = USER_AGENT
        retry = Retry(
            total=3, backoff_factor=1.5,
            status_forcelist=[429, 500, 502, 503, 504],
            allowed_methods=["GET"], respect_retry_after_header=True,
        )
        self.session.mount("https://", HTTPAdapter(max_retries=retry, pool_maxsize=16))
        self.session.mount("http://", HTTPAdapter(max_retries=retry))

    def _pace_search(self) -> None:
        with self._search_lock:
            wait = SEARCH_INTERVAL - (time.monotonic() - self._last_search)
            if wait > 0:
                _sleep(wait)
            self._last_search = time.monotonic()

    # -- cache -----------------------------------------------------------
    def _cache_file(self, url: str, headers: dict | None) -> Path:
        h = hashlib.sha1(
            (url + json.dumps(headers or {}, sort_keys=True)).encode()
        ).hexdigest()[:20]
        return self.cache_dir / f"{h}.cache"

    def get(self, url: str, *, headers: dict | None = None, params: dict | None = None,
            cache: bool = True, ttl: int | None = None,
            quiet: bool = False) -> requests.Response | None:
        """`quiet`: a 4xx is an expected answer (does this exist?), not a fault."""
        if params:
            req = requests.Request("GET", url, params=params).prepare()
            url = req.url
        path = self._cache_file(url, headers)
        ttl = self.ttl if ttl is None else ttl
        if cache and ttl > 0 and path.exists():
            if time.time() - path.stat().st_mtime < ttl:
                body = path.read_bytes()
                resp = requests.Response()
                resp.status_code = 200
                resp._content = body
                resp.url = url
                resp.headers["X-Radar-Cache"] = "hit"
                return resp
        searching = "api.github.com/search/" in url
        for attempt in (1, 2):
            if searching:
                self._pace_search()
            try:
                resp = self.session.get(url, headers=headers, timeout=30)
            except requests.RequestException as exc:
                log.warning("GET %s failed: %s", url, exc)
                return None
            if (searching and attempt == 1 and resp.status_code in (403, 429)
                    and "rate limit" in resp.text.lower()):
                # Over the search quota anyway (another tool on the same token,
                # or a burst before pacing existed). The answer says when the
                # window reopens; waiting costs a minute, skipping costs data.
                try:
                    wait = float(resp.headers.get("X-RateLimit-Reset", 0)) - time.time()
                except ValueError:
                    wait = 0
                wait = min(max(wait, 5.0) + 1.0, 70.0)
                log.info("GitHub search quota used up, waiting %.0fs", wait)
                _sleep(wait)
                continue
            break
        if resp.status_code >= 400:
            (log.debug if quiet and resp.status_code < 500 else log.warning)("GET %s -> %s %s", url, resp.status_code, resp.text[:180])
            return None
        if cache and ttl > 0:
            path.write_bytes(resp.content)
        return resp

    def json(self, url: str, **kw) -> dict | list | None:
        resp = self.get(url, **kw)
        if resp is None:
            return None
        try:
            return resp.json()
        except ValueError:
            log.warning("non-JSON body from %s", url)
            return None

    # -- github ----------------------------------------------------------
    def gh(self, path: str, *, accept: str = "application/vnd.github+json",
           params: dict | None = None, **kw):
        headers = {"Accept": accept, "X-GitHub-Api-Version": "2022-11-28"}
        if self.token:
            headers["Authorization"] = f"Bearer {self.token}"
        url = path if path.startswith("http") else GITHUB_API + path
        return self.json(url, headers=headers, params=params, **kw)

    def gh_rate(self) -> dict:
        data = self.gh("/rate_limit", cache=False) or {}
        return data.get("resources", {})
