"""What changed between runs: themes, new terms, recurring solo builders.

The feed ranks single items. This module looks across them, so a pattern does
not depend on the reader noticing it: sixteen repos tagged with a model name
nobody used a run ago, a theme taking twice its usual share of what is new, a
person whose third project just showed up.

Everything is counted from the store. Nothing here calls a model, and nothing
is a forecast: each number says what radar saw, compared with what it saw
before.

A run's "new" items are the ones first seen in it. Run sizes differ, so
themes are compared by share, and only among items from sources nobody
configures by topic (see ORGANIC): adding a search query for MCP servers must
not read as "MCP is heating up". New terms are measured against earlier items
of the same kind (code, papers, Hugging Face).
"""
from __future__ import annotations

import math
import re
from bisect import bisect_right
from collections import Counter, defaultdict
from datetime import timedelta

from radar import axis, themes
from radar.config import Config
from radar.store import Store, _dt

RUNS_SHOWN = 4          # theme shares for this many runs, newest last
THEME_MIN = 8           # a theme needs this many new items in a compared run
SHIFT_POINTS = 2.5      # share change (percentage points) that counts as a move
SHIFT_RATIO = 1.3       # ...and it must also be this much relative to before
# Sources that show what the world is doing, whatever config.toml asks for.
# Topic searches, the watchlist and arXiv categories are all chosen by hand.
ORGANIC = frozenset({"github_trending", "hackernews", "lobsters", "hf_papers"})
TERM_MIN_ITEMS = 3
TERM_MIN_OWNERS = 2     # one author tagging three repos is not a trend
TERM_MIN_LIFT = 4.0
BUILDER_MIN_REPOS = 2

# arXiv categories and file-format tags say what kind of thing an item is, not
# what it is about.
_NOT_A_TERM = re.compile(
    r"^(?:(?:cs|stat|math|eess|physics|econ|q-bio|q-fin)\.[a-z]{2}"
    r"|safetensors|transformers|gguf|onnx|pytorch|diffusers|gradio|docker|static"
    r"|hf-space|custom_code|endpoints_compatible|autotrain_compatible"
    r"|text-generation-inference|conversational|\d+)$")


# Headlines and business news are things to read, not kinds of project.
_NOT_A_SUBJECT = frozenset({themes.DISCUSSION, themes.UNCLASSIFIED, "industry"})


def run_starts(store: Store) -> list:
    """When each run began, oldest first. Fetches close together are one run."""
    gap = timedelta(hours=store.run_gap_hours)
    out: list = []
    for (stamp,) in store.conn.execute("SELECT started_at FROM runs ORDER BY started_at"):
        at = _dt(stamp)
        if at and (not out or at - out[-1] > gap):
            out.append(at)
    return out


def _run_of(starts: list, first_seen: str | None) -> int:
    at = _dt(first_seen)
    if at is None or not starts:
        return 0
    return max(0, bisect_right(starts, at) - 1)


def _family(item) -> str:
    """Terms are compared within a kind of source: a Hugging Face tag is not
    new just because radar only recently started reading Hugging Face."""
    if item.metrics.get("hf_kind"):
        return "hf"
    if item.key.startswith("arxiv:"):
        return "paper"
    return "code"


def _owner(item) -> str:
    key = item.key
    if key.startswith("gh:"):
        return key[3:].split("/")[0].lower()
    m = re.search(r"huggingface\.co/(?:spaces/)?([^/]+)/", item.url or "")
    return f"hf:{m.group(1).lower()}" if m else key


def _ref(row, item) -> dict:
    return {"key": item.key, "title": item.title, "url": item.url,
            "score": row["score"] or 0.0}


def build(store: Store, cfg: Config) -> dict:
    """Themes, terms and builders for the latest run. Empty lists when there
    is no earlier run to compare with."""
    stamp = (store.current_fetch(),
             store.conn.execute("SELECT COUNT(*), MAX(last_seen) FROM items").fetchone()[:])
    cached = getattr(store, "_trends", None)
    if cached and cached[0] == stamp:       # the page is rendered twice to translate
        return cached[1]
    out = _build(store, cfg)
    store._trends = (stamp, out)
    return out


def _build(store: Store, cfg: Config) -> dict:
    starts = run_starts(store)
    last = len(starts) - 1
    first_shown = max(0, last - RUNS_SHOWN + 1)
    rows = store.conn.execute("SELECT * FROM items WHERE status != 'dismissed'").fetchall()
    watch = {str(u).lower() for u in cfg.get("sources.github_starred.users", []) or []}

    totals: Counter = Counter()                       # run -> new organic items
    new_n = 0
    theme_n: dict[str, Counter] = defaultdict(Counter)
    theme_best: dict[str, tuple] = {}                 # theme -> best new item now
    fam_now: Counter = Counter()
    fam_old: Counter = Counter()
    term_old: dict[str, Counter] = defaultdict(Counter)   # term -> family -> items
    term_now: dict[str, list] = defaultdict(list)         # term -> (row, item)
    by_owner: dict[str, list] = defaultdict(list)

    for row in rows:
        item = store.to_item(row)
        run = _run_of(starts, row["first_seen"])
        is_new = last >= 0 and run == last
        if run >= first_shown and item.sources & ORGANIC:
            # One theme per item, the primary one, so the shares add up and
            # a project that touches five subjects is not counted five times.
            t = themes.primary_of(item, labels=False)    # patterns: comparable across runs
            if t and t not in _NOT_A_SUBJECT:
                totals[run] += 1
                theme_n[t][run] += 1
                if is_new and (t not in theme_best or (row["score"] or 0) > theme_best[t][0]):
                    theme_best[t] = (row["score"] or 0, row, item)

        new_n += is_new
        fam = _family(item)
        (fam_now if is_new else fam_old)[fam] += 1
        for term in {t.lower().strip() for t in item.topics}:
            if len(term) < 3 or _NOT_A_TERM.match(term):
                continue
            if is_new:
                term_now[term].append((row, item))
            else:
                term_old[term][fam] += 1

        if (item.key.startswith("gh:") and item.metrics.get("owner_type") == "User"
                and store.is_active(row) and axis.of_item(item) != axis.NON_AI):
            by_owner[_owner(item)].append((row, item, is_new))

    span = [i for i in range(last - RUNS_SHOWN + 1, last + 1) if i >= 0]
    return {
        "runs": [starts[i].astimezone().strftime("%m-%d") for i in span],
        "new": new_n,
        "themes": _theme_shifts(theme_n, totals, span, theme_best) if len(span) > 1 else [],
        "terms": _terms(term_now, term_old, fam_now, fam_old) if last > 0 else [],
        "builders": _builders(by_owner, watch),
    }


def _theme_shifts(theme_n, totals, span, best) -> list[dict]:
    out = []
    for theme, counts in theme_n.items():
        ns = [counts[i] for i in span]
        shares = [100.0 * counts[i] / totals[i] if totals[i] else 0.0 for i in span]
        if max(ns[-3:]) < THEME_MIN:
            continue
        before = shares[:-1][-2:]
        base = sum(before) / len(before)
        delta = shares[-1] - base
        trend = "flat"
        if delta >= SHIFT_POINTS and shares[-1] >= base * SHIFT_RATIO:
            trend = "up"
        elif delta <= -SHIFT_POINTS and shares[-1] * SHIFT_RATIO <= base:
            trend = "down"
        top = best.get(theme)
        out.append({
            "id": theme, "zh": themes.label(theme, "zh"),
            "counts": ns, "shares": [round(s, 1) for s in shares],
            "now": ns[-1], "share": round(shares[-1], 1),
            "delta": round(delta, 1), "trend": trend,
            "top": _ref(top[1], top[2]) if top else None,
        })
    order = {"up": 0, "flat": 1, "down": 2}
    out.sort(key=lambda r: (order[r["trend"]], -r["delta"] if r["trend"] != "flat" else -r["now"]))
    return out


def _terms(term_now, term_old, fam_now, fam_old, limit: int = 12) -> list[dict]:
    scored = []
    for term, hits in term_now.items():
        if len(hits) < TERM_MIN_ITEMS:
            continue
        if len({_owner(item) for _, item in hits}) < TERM_MIN_OWNERS:
            continue
        # How many of this run's items would carry the term if it were as
        # common as before, family by family.
        expected = sum(fam_now[f] * (term_old[term][f] + 0.5) / (fam_old[f] + 1)
                       for f in fam_now)
        lift = len(hits) / max(expected, 1e-9)
        if lift < TERM_MIN_LIFT:
            continue
        # A big corpus makes any tag look rare: three "gui" repos against
        # eight in all the runs before is ordinary, not a new word.
        if sum(term_old[term].values()) >= 2 * len(hits):
            continue
        scored.append((math.log2(lift) * math.sqrt(len(hits)), term, hits,
                       sum(term_old[term].values())))
    scored.sort(key=lambda s: (-s[0], s[1]))

    # Tags that travel together are one subject: "docling", "layout-analysis"
    # and "table-recognition" on the same three models is a single line.
    clusters: list[dict] = []
    for _, term, hits, before in scored:
        keys = {item.key for _, item in hits}
        home = next((c for c in clusters if _same_subject(term, keys, hits, c)), None)
        if home is None:
            clusters.append({"terms": [term], "keys": set(keys), "before": before,
                             "hits": {item.key: (row, item) for row, item in hits}})
            continue
        if len(home["terms"]) < 4:
            home["terms"].append(term)
        home["keys"] |= keys
        for row, item in hits:
            home["hits"].setdefault(item.key, (row, item))

    out = []
    for c in clusters[:limit]:
        best = sorted(c["hits"].values(), key=lambda h: -(h[0]["score"] or 0))
        out.append({"terms": c["terms"], "n": len(c["keys"]), "before": c["before"],
                    "examples": [_ref(row, item) for row, item in best[:3]]})
    return out


def _same_subject(term: str, keys: set, hits: list, cluster: dict) -> bool:
    lead = cluster["terms"][0]
    if term.startswith(lead) or lead.startswith(term):          # qwen4 / qwen4_moe
        return True
    if len(keys & cluster["keys"]) / min(len(keys), len(cluster["keys"])) >= 0.6:
        return True
    # A tag whose items are mostly named after the lead term: "llama.cpp" on
    # eleven models, nine of them Qwen4 conversions.
    named = sum(1 for _, item in hits if lead in (item.title or "").lower())
    return named / len(hits) >= 0.6


def _builders(by_owner, watch: set, limit: int = 12) -> list[dict]:
    out = []
    for owner, repos in by_owner.items():
        if owner in watch or len(repos) < BUILDER_MIN_REPOS:
            continue
        repos.sort(key=lambda r: -(r[0]["score"] or 0))
        top = repos[:3]
        login = top[0][1].url.rstrip("/").split("/")[-2]
        out.append({
            "login": login, "url": f"https://github.com/{login}", "n": len(repos),
            "new": sum(1 for r in repos if r[2]),
            "weight": sum(r[0]["score"] or 0 for r in top),
            "repos": [{**_ref(row, item), "name": item.url.rstrip("/").split("/")[-1],
                       "stars": int(item.metrics.get("stars") or 0), "new": is_new}
                      for row, item, is_new in top],
        })
    out.sort(key=lambda b: (-b["weight"], b["login"]))
    return out[:limit]
