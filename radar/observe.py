"""Observations: what this run's items add up to.

The feed shows items one at a time, and a reader who opens it every few weeks
has to notice for themselves that six of them are the same story. This pass
hands Claude the run -- what is new, what is still climbing, and the counts
from radar.trends -- and asks for a handful of observations, each resting on
named items from the input.

They describe; they do not advise. No "you could build", no forecasts: radar
reports what is out there. An observation that cites nothing radar holds is
dropped, so every claim on the page leads to items the reader can open.

Written in English and translated with the rest of the page, like summaries.
"""
from __future__ import annotations

import json
import logging

from pydantic import BaseModel, Field

from radar import themes, trends
from radar.config import Config
from radar.ideate import ClaudeCodeError, require_login, run_claude
from radar.models import now
from radar.store import Store

log = logging.getLogger("radar.observe")

META_KEY = "observations"


class Observation(BaseModel):
    headline: str = Field(description="One plain sentence, at most 14 words, saying what is happening.")
    detail: str = Field(description="Two or three sentences of evidence: names, numbers, "
                                    "what the items have in common. No advice.")
    item_ids: list[str] = Field(description="2 to 5 ITEM IDs from the input that this rests on, "
                                            "strongest first.")


class Observations(BaseModel):
    observations: list[Observation]


SYSTEM = """You write the "what happened this run" notes for radar, a tool one \
independent AI developer opens every few weeks to see what engineers are \
building. They follow AI products made by one person, small-model innovation \
and AI security most closely.

You get this run's new items, older items that are still climbing, and counts \
radar computed (new terms, theme shares, people with several projects on the \
board). Write {n} observations. Each one is a pattern across several items, or \
one development that several items confirm: a release and the wave of work \
built on it, a technique showing up in unrelated projects, a kind of tool that \
suddenly has five implementations, something that used to be common and is \
missing.

Rules:
- Describe what is happening. Never advise, never suggest what to build, never \
predict. The reader wants information, not proposals.
- Every observation cites 2 to 5 ITEM IDs from the input and names those items \
in the detail. Do not cite an item that does not support the claim.
- Be specific: project names, sizes, star counts, numbers from the input. A \
sentence that would be true of any month is not an observation.
- Prefer what is new or surprising over what is merely large. One observation \
may cover the biggest story; the rest should be things a reader skimming the \
top of the feed would miss.
- If the evidence is thin, say so in the detail rather than inflating it. The \
counts come from radar's own sources, not the whole world.
- Plain words. No hype, no "landscape", no "ecosystem", no rhetorical questions.

Work only from the text provided; you have no tools."""


def _line(store: Store, row) -> str:
    from radar.report import _metrics_line
    item = store.to_item(row)
    breakdown = json.loads(row["breakdown"] or "{}")
    card = json.loads(row["card"] or "{}") if row["card"] else {}
    what = card.get("what_it_is") or item.summary or ""
    facts = [themes.primary(themes.of_item(item)), "+".join(sorted(item.sources))]
    if item.metrics.get("owner_type") == "User" or item.metrics.get("show_hn"):
        facts.append("solo")
    if item.metrics.get("params"):
        facts.append(f"{item.metrics['params']:,} params")
    line = _metrics_line({**item.metrics, **breakdown.get("signals", {})})["en"]
    return (f"ITEM ID: {row['id']}\n  {item.title}  [{'; '.join(f for f in facts if f)}]"
            + (f"\n  {line}" if line else "")
            + (f"\n  {' '.join(what.split())[:260]}" if what else ""))


def _context(store: Store, cfg: Config, since: str | None) -> tuple[str, dict[str, str]]:
    """The prompt, and ITEM ID -> key for everything offered in it."""
    n_new = int(cfg.get("observe.items", 90))
    n_more = int(cfg.get("observe.titles", 120))
    n_old = int(cfg.get("observe.climbing", 25))
    rows = store.items()
    new = [r for r in rows if since and (r["first_seen"] or "") >= since]
    fresh, more = new[:n_new], new[n_new:n_new + n_more]
    fresh_ids = {r["id"] for r in new}

    def velocity(r) -> float:
        return json.loads(r["breakdown"] or "{}").get("components", {}).get("velocity", 0.0)

    older = sorted((r for r in rows[:600] if r["id"] not in fresh_ids),
                   key=velocity, reverse=True)[:n_old]
    offered = {str(r["id"]): r["key"] for r in fresh + more + older}
    by_key = {key: ident for ident, key in offered.items()}

    def brief(r) -> str:
        item = store.to_item(r)
        return f"  {r['id']}  {item.title}  [{themes.primary(themes.of_item(item))}]"

    t = trends.build(store, cfg)
    parts = [f"NEW THIS RUN ({t['new']} items first seen; the top {len(fresh)} by score):\n"
             + ("\n".join(_line(store, r) for r in fresh) or "  (nothing new)")]
    if more:
        parts.append("ALSO NEW, LOWER DOWN (ITEM ID, title, theme):\n"
                     + "\n".join(brief(r) for r in more))
    if older:
        parts.append("SEEN BEFORE, STILL CLIMBING:\n" + "\n".join(_line(store, r) for r in older))
    if t["terms"]:
        lines = []
        for c in t["terms"]:
            ids = [by_key[e["key"]] for e in c["examples"] if e["key"] in by_key]
            lines.append(f"  {', '.join(c['terms'])}: {c['n']} now / {c['before']} before; e.g. "
                         + "; ".join(e["title"] for e in c["examples"])
                         + (f"  (ITEM IDs {', '.join(ids)})" if ids else ""))
        parts.append("TAGS THAT ARE NEW OR SUDDENLY COMMON (items this run / in all earlier "
                     "runs):\n" + "\n".join(lines))
    if t["themes"]:
        parts.append(
            f"THEME SHARE OF NEW ITEMS, runs {' -> '.join(t['runs'])} (percent; GitHub "
            "trending, HN, Lobsters and HF papers only):\n"
            + "\n".join(f"  {r['id']}: {' -> '.join(str(s) for s in r['shares'])}"
                        + (f"  [{r['trend']}]" if r["trend"] != "flat" else "")
                        for r in t["themes"]))
    if t["builders"]:
        parts.append(
            "PEOPLE WITH SEVERAL AI PROJECTS ON THE BOARD (not on the watchlist):\n"
            + "\n".join(f"  {b['login']}: "
                        + ", ".join(f"{r['name']} ({r['stars']:,}*)" for r in b["repos"])
                        for b in t["builders"][:8]))
    return "\n\n".join(parts), offered


def load(store: Store) -> dict | None:
    """Stored observations, only if they were written for the current run."""
    raw = store.meta(META_KEY)
    if not raw:
        return None
    try:
        data = json.loads(raw)
    except ValueError:
        return None
    return data if data.get("fetch") == store.current_fetch() else None


def make(cfg: Config, store: Store, *, force: bool = False) -> int:
    """Write this run's observations. Returns how many were kept."""
    if not force and load(store):
        log.info("this run already has observations")
        return 0
    exe = require_login(cfg)
    since = store.run_started(store.latest_run())
    prompt, offered = _context(store, cfg, since)
    if len(offered) < 8:
        log.info("too few items to observe anything")
        return 0
    want = str(cfg.get("observe.count", "4 to 6"))
    result = run_claude(cfg, exe, SYSTEM.format(n=want), prompt, Observations,
                        effort=str(cfg.get("observe.effort", "high")))
    kept = []
    for ob in result.observations:
        keys = list(dict.fromkeys(offered[i] for i in ob.item_ids if i in offered))
        if not keys:
            log.warning("dropping an observation that cites nothing radar holds: %s",
                        ob.headline[:80])
            continue
        kept.append({"headline": ob.headline.strip(), "detail": ob.detail.strip(), "keys": keys[:5]})
    if not kept:
        raise ClaudeCodeError("no observation cited an item from the input")
    store.set_meta(META_KEY, json.dumps(
        {"fetch": store.current_fetch(), "at": now().isoformat(), "observations": kept}))
    log.info("wrote %d observations", len(kept))
    return len(kept)
