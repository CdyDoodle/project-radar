"""`radar discover`: more projects like one you picked.

The feed finds what is loud. A project you actually like -- a small decision
model with three hundred stars -- has relatives that will never trend, and no
topic query in config.toml will bring them in. A seed is such a project; for
each seed radar looks in four places:

1. co-stars: what the people who recently starred the seed also starred. The
   classic "similar repositories" signal, and the one that reaches small
   projects, since it does not care how many stars a repo has;
2. tags: other repos carrying the seed's specific topics;
3. searches: GitHub queries Claude writes after reading the seed, for
   relatives that share neither a tag nor an audience yet;
4. radar's own corpus: items whose description reads alike.

Candidates are scored by how specific each signal is and how many agree. Then
Claude reads the shortlist next to the seed, drops what is not the same kind
of project, and says in a sentence how each survivor relates. Without Claude
Code the shortlist is shown as scored, with no relation line.

What comes out is a list of projects that exist, with the evidence for each.
It does not say what to build.
"""
from __future__ import annotations

import json
import logging
import math
import re
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass, field
from datetime import timedelta

from pydantic import BaseModel, Field

from radar.config import Config
from radar.diversify import Similarity
from radar.http import Http
from radar.models import now
from radar.store import Store, _dt

log = logging.getLogger("radar.discover")

WEEK = 7 * 86400
# Topics that say nothing about what kind of project this is.
GENERIC_TOPICS = frozenset("""
ai llm llms ml machine-learning deep-learning artificial-intelligence nlp genai
generative-ai agent agents ai-agents ai-agent chatgpt openai gpt claude anthropic gemini
python typescript javascript rust go golang java cpp swift nodejs react nextjs
open-source opensource awesome cli tool tools library framework api sdk app
pytorch transformers huggingface llama ollama langchain local-llm
hacktoberfest linux macos windows docker web desktop
""".split())
TOPIC_TOO_COMMON = 4000          # a tag on this many repos describes nothing
# Tags and look-alike descriptions are the precise signals. Co-stars reach
# further but carry whatever else is trending, so they count for less alone.
WEIGHTS = {"costar": 0.6, "topic": 0.8, "query": 0.7, "corpus": 0.8}
# IDF-weighted cosine between two short descriptions: relatives of a seed sit
# around 0.12-0.2, unrelated items below 0.1.
CORPUS_FLOOR, CORPUS_FULL = 0.11, 0.25
AGREEMENT = 0.35                 # added for each further signal that agrees


@dataclass
class Candidate:
    key: str
    url: str
    title: str
    summary: str = ""
    stars: int = 0
    topics: list[str] = field(default_factory=list)
    reasons: list[dict] = field(default_factory=list)
    parts: dict[str, float] = field(default_factory=dict)
    relation: str = ""

    @property
    def score(self) -> float:
        base = sum(WEIGHTS[k] * v for k, v in self.parts.items())
        return base + AGREEMENT * (len(self.parts) - 1) if self.parts else 0.0


# -- seeds --------------------------------------------------------------------
def _repo_name(ident: str) -> str | None:
    """owner/repo out of a key, a URL or a bare name."""
    m = re.search(r"(?:^gh:|github\.com/|^)([\w.-]+/[\w.-]+?)(?:\.git)?/?$", ident.strip())
    return m.group(1) if m and "://" not in m.group(1) else None


def seeds(store: Store, active_only: bool = True) -> list[dict]:
    sql = "SELECT * FROM seeds" + (" WHERE active = 1" if active_only else "") + " ORDER BY added_at"
    out = []
    for r in store.conn.execute(sql):
        d = dict(r)
        d["queries"] = json.loads(d["queries"] or "[]")
        d["hits"] = [{**dict(h), "reasons": json.loads(h["reasons"] or "[]")}
                     for h in store.conn.execute(
                         "SELECT * FROM seed_hits WHERE seed_key = ? ORDER BY score DESC",
                         (r["key"],))]
        out.append(d)
    return out


def add_seed(store: Store, http: Http, ident: str) -> dict:
    """Make an item, a repo name or a GitHub URL a seed. Returns the seed row."""
    row = store.get(ident)
    name = _repo_name(ident)
    if row is None and name:
        row = store.get(f"gh:{name.lower()}")
    if row is not None:
        key, url, title, summary = row["key"], row["url"], row["title"], row["summary"] or ""
    elif name:
        repo = http.gh(f"/repos/{name}", ttl=WEEK)
        if not isinstance(repo, dict) or not repo.get("full_name"):
            raise ValueError(f"no such GitHub repository: {name}")
        full = repo["full_name"]
        key, url, title = f"gh:{full.lower()}", repo.get("html_url") or f"https://github.com/{full}", full
        summary = (repo.get("description") or "").strip()
    else:
        raise ValueError(f"not an item radar holds or a GitHub repository: {ident}")
    store.conn.execute(
        "INSERT INTO seeds (key, url, title, summary, added_at) VALUES (?,?,?,?,?) "
        "ON CONFLICT(key) DO UPDATE SET active = 1",
        (key, url, title, summary, now().isoformat()))
    store.conn.commit()
    return next(s for s in seeds(store) if s["key"] == key)


def remove_seed(store: Store, ident: str) -> bool:
    name = _repo_name(ident)
    keys = {ident, f"gh:{name.lower()}" if name else ident}
    row = store.get(ident)
    if row is not None:
        keys.add(row["key"])
    cur = store.conn.execute(
        f"UPDATE seeds SET active = 0 WHERE key IN ({','.join('?' * len(keys))})", tuple(keys))
    store.conn.commit()
    return cur.rowcount > 0


def seed_saved(store: Store, http: Http, limit: int = 5) -> int:
    """Saved items become seeds: saving is the one way a reader says "more of this"."""
    have = {s["key"] for s in seeds(store, active_only=False)}
    rows = store.conn.execute(
        "SELECT key FROM items WHERE status = 'saved' ORDER BY last_seen DESC").fetchall()
    added = 0
    for r in rows:
        if r["key"] not in have and added < limit:
            add_seed(store, http, r["key"])
            added += 1
    return added


# -- the four places ----------------------------------------------------------
def _from_repo(repo: dict) -> Candidate | None:
    full = repo.get("full_name")
    if not full or repo.get("fork") or repo.get("archived"):
        return None
    return Candidate(
        key=f"gh:{full.lower()}", url=repo.get("html_url") or f"https://github.com/{full}",
        title=full, summary=(repo.get("description") or "").strip(),
        stars=int(repo.get("stargazers_count") or 0),
        topics=[t.lower() for t in (repo.get("topics") or [])])


def audience(http: Http, full: str, stars: int, users: int) -> tuple[list[str], str]:
    """People who showed interest in the seed, most recent first where the API
    allows: its recent stargazers, or failing that the owners of its newest forks.

    The stargazer list is not served to every token (it answers 404 for some
    accounts whatever the repository), so forks are the fallback. A fork is a
    stronger sign of interest than a star, from fewer people.
    """
    # Stargazers come oldest first; the recent ones are on the last pages,
    # and GitHub serves at most 400 pages.
    last = max(1, min(math.ceil(max(stars, 1) / 100), 400))
    logins: list[str] = []
    for page in (last, last - 1):
        if page < 1 or len(logins) >= users:
            break
        data = http.gh(f"/repos/{full}/stargazers", params={"per_page": 100, "page": page},
                       ttl=WEEK, quiet=True)
        if isinstance(data, list):
            logins = [u["login"] for u in data if u.get("login")] + logins
    logins = list(dict.fromkeys(logins))
    if logins:
        return logins[-users:], "stargazers"
    data = http.gh(f"/repos/{full}/forks", params={"per_page": min(users, 100), "sort": "newest"},
                   ttl=WEEK, quiet=True)
    forks = [(f.get("owner") or {}).get("login") for f in data] if isinstance(data, list) else []
    return [u for u in dict.fromkeys(forks) if u][:users], "forks"


def costars(http: Http, full: str, stars: int, users: int = 100,
            per_user: int = 100) -> tuple[dict[str, tuple[int, dict]], int, str]:
    """{repo: (how many of the seed's audience starred it, repo)}, how many
    people were read, and who they were ("stargazers" or "forks")."""
    logins, via = audience(http, full, stars, users)

    def starred(login: str) -> list[dict]:
        data = http.gh(f"/users/{login}/starred", params={"per_page": per_user}, ttl=WEEK,
                       quiet=True)
        return data if isinstance(data, list) else []

    with ThreadPoolExecutor(max_workers=8) as ex:
        lists = list(ex.map(starred, logins))
    seen: dict[str, tuple[int, dict]] = {}
    read = 0
    for repos in lists:
        read += bool(repos)
        for name in {r.get("full_name") for r in repos if r.get("full_name")}:
            repo = next(r for r in repos if r.get("full_name") == name)
            seen[name] = (seen.get(name, (0, repo))[0] + 1, repo)
    return seen, read, via


def specific_topics(topics: list[str], limit: int = 5) -> list[str]:
    """The seed's tags that could identify a kind of project, longest first:
    'decision-model' says more than 'qwen'."""
    own = [t for t in dict.fromkeys(t.lower() for t in topics) if t not in GENERIC_TOPICS]
    return sorted(own, key=lambda t: (-t.count("-"), -len(t)))[:limit]


def by_topic(http: Http, topic: str, per: int = 30) -> tuple[list[dict], int]:
    data = http.gh("/search/repositories",
                   params={"q": f"topic:{topic} stars:>2", "sort": "stars", "per_page": per},
                   ttl=86400)
    if not isinstance(data, dict):
        return [], 0
    return data.get("items") or [], int(data.get("total_count") or 0)


def by_query(http: Http, query: str, per: int = 15) -> list[dict]:
    data = http.gh("/search/repositories",
                   params={"q": f"{query} stars:>2", "per_page": per}, ttl=86400)
    return (data.get("items") or []) if isinstance(data, dict) else []


def in_corpus(store: Store, seed_text: str, skip: str, limit: int = 15,
              floor: float = CORPUS_FLOOR) -> list[tuple[float, Candidate]]:
    rows = [r for r in store.items(include_forgotten=True) if r["key"] != skip]
    texts = [" ".join([r["title"] or "", r["summary"] or "",
                       " ".join(json.loads(r["topics"] or "[]"))]) for r in rows]
    sim = Similarity(texts + [seed_text])
    target = sim.vector(seed_text)
    scored = sorted(((sim.between(target, sim.vector(t)), r) for t, r in zip(texts, rows)),
                    key=lambda p: -p[0])
    out = []
    for s, r in scored[:limit]:
        if s < floor:
            break
        metrics = json.loads(r["metrics"] or "{}")
        out.append((s, Candidate(key=r["key"], url=r["url"], title=r["title"],
                                 summary=r["summary"] or "", stars=int(metrics.get("stars") or 0),
                                 topics=json.loads(r["topics"] or "[]"))))
    return out


# -- Claude: describe the seed, judge the shortlist ---------------------------
class Kind(BaseModel):
    kind: str = Field(description="One sentence: what kind of project this is, specifically "
                                  "enough that a different project of the same kind would "
                                  "fit and an unrelated one would not.")
    queries: list[str] = Field(description="3 to 5 GitHub repository search queries, 2 to 4 "
                                           "plain keywords each, that would find OTHER "
                                           "projects of this kind. No project names from "
                                           "the input, no qualifiers like stars: or topic:.")


class Verdict(BaseModel):
    id: str = Field(description="The CANDIDATE ID exactly as given.")
    same_kind: bool = Field(description="True only if this is the same kind of project as "
                                        "the seed.")
    relation: str = Field(description="One sentence: what it shares with the seed and how "
                                      "it differs. Empty if same_kind is false.")


class Verdicts(BaseModel):
    verdicts: list[Verdict]


KIND_SYSTEM = """You help a developer find more projects like one they picked. \
Read the project and say what KIND of project it is: the idea that a relative \
would share, not its name, language or popularity. Write in English. Then write search queries \
that would surface other projects of that kind on GitHub. Prefer the words \
such projects use to describe themselves. Work only from the text provided."""

JUDGE_SYSTEM = """A developer picked a project (the SEED) and wants more of the \
same kind. You get candidates found by several signals, most of which are \
noise: popular repos everyone stars, projects that share a tag by accident.

For each candidate decide whether it is the same kind of project as the seed: \
it tackles the same problem or takes the same approach, so someone who liked \
the seed for what it is would want to look at this too. Sharing a language, an \
author's audience, or the word "AI" is not enough. Be strict; a short list of \
real relatives is the goal.

For the ones that are, write one plain sentence saying what it shares with the \
seed and how it differs. Write in English. Describe; do not recommend, rank or \
suggest what to build. Work only from the text provided."""


def _seed_text(seed: dict, topics: list[str], readme: str = "") -> str:
    return "\n".join(filter(None, [
        f"NAME: {seed['title']}", f"DESCRIPTION: {seed['summary']}" if seed["summary"] else "",
        f"TAGS: {', '.join(topics)}" if topics else "",
        f"README (truncated):\n{readme[:6000]}" if readme else ""]))


def describe(cfg: Config, exe: str, seed: dict, topics: list[str], readme: str) -> Kind:
    from radar.ideate import run_claude
    return run_claude(cfg, exe, KIND_SYSTEM, _seed_text(seed, topics, readme), Kind,
                      effort=str(cfg.get("discover.effort", "medium")))


def judge(cfg: Config, exe: str, seed: dict, kind: str, cands: list[Candidate]) -> dict[str, str]:
    """{key: relation} for the candidates Claude calls the same kind."""
    from radar.ideate import run_claude
    ids = {f"c{i}": c for i, c in enumerate(cands)}
    lines = [f"SEED: {seed['title']}\n  {seed['summary']}"
             + (f"\n  Kind: {kind}" if kind else ""), "", "CANDIDATES"]
    for i, c in ids.items():
        lines.append(f"CANDIDATE ID: {i}\n  {c.title}  ({c.stars:,} stars)"
                     + (f"\n  tags: {', '.join(c.topics[:8])}" if c.topics else "")
                     + (f"\n  {' '.join(c.summary.split())[:260]}" if c.summary else ""))
    out = run_claude(cfg, exe, JUDGE_SYSTEM, "\n".join(lines), Verdicts,
                     effort=str(cfg.get("discover.effort", "medium")))
    return {ids[v.id].key: v.relation.strip()
            for v in out.verdicts if v.id in ids and v.same_kind}


# -- one seed -----------------------------------------------------------------
def find(cfg: Config, store: Store, http: Http, seed: dict, *, llm: bool = True) -> list[Candidate]:
    """Search the four places for one seed, store what holds up, return it."""
    from radar.ideate import ClaudeCodeError, require_login
    from radar.sources.github import fetch_readme
    conf = cfg.get("discover", {}) or {}
    name = seed["key"][3:] if seed["key"].startswith("gh:") else None
    row = store.get(seed["key"])
    topics = json.loads(row["topics"] or "[]") if row is not None else []
    readme = (row["readme"] or "") if row is not None else ""
    stars = 0
    if name:
        repo = http.gh(f"/repos/{name}", ttl=86400)
        if isinstance(repo, dict):
            name = repo.get("full_name") or name
            stars = int(repo.get("stargazers_count") or 0)
            topics = list(dict.fromkeys(topics + [t.lower() for t in repo.get("topics") or []]))
        readme = readme or fetch_readme(http, name, max_chars=6000) or ""

    exe = None
    if llm:
        try:
            exe = require_login(cfg)
        except SystemExit as exc:
            log.warning("discovering without Claude Code: %s", str(exc).splitlines()[0])
    kind, queries = seed.get("kind") or "", list(seed.get("queries") or [])
    if exe and not queries:
        try:
            k = describe(cfg, exe, seed, topics, readme)
            kind = k.kind.strip()
            queries = [" ".join(q.split()[:5]) for q in k.queries if q.strip()][:5]
        except ClaudeCodeError as exc:
            log.warning("could not describe %s: %s", seed["title"], str(exc)[:160])

    pool: dict[str, Candidate] = {}

    def take(cand: Candidate | None, part: str, value: float, reason: dict) -> None:
        if cand is None or cand.key == seed["key"]:
            return
        mine = pool.setdefault(cand.key, cand)
        # Two tags, or two searches, agreeing count for more than one.
        mine.parts[part] = 1.0 - (1.0 - mine.parts.get(part, 0.0)) * (1.0 - min(value, 1.0))
        if reason not in mine.reasons:
            mine.reasons.append(reason)

    if name:
        seen, read, via = costars(http, name, stars, users=int(conf.get("stargazers", 100)),
                             per_user=int(conf.get("per_user", 100)))
        # People who fork or star one trending repo fork and star them all:
        # two or three in common is the background, not a relation.
        floor = max(3, math.ceil(read * 0.05))
        strength = {full: n / math.sqrt(int(repo.get("stargazers_count") or 0) + 300)
                    for full, (n, repo) in seen.items() if n >= floor}
        top = max(strength.values(), default=1.0)
        for full, s in strength.items():
            n, repo = seen[full]
            take(_from_repo(repo), "costar", s / top, {"kind": "costar", "n": n, "of": read, "via": via})
        for topic in specific_topics(topics):
            repos, total = by_topic(http, topic)
            if not repos or total > TOPIC_TOO_COMMON:
                continue
            rarity = min(1.0, 1.5 / math.log10(total + 10))
            for repo in repos:
                take(_from_repo(repo), "topic", rarity, {"kind": "topic", "topic": topic})
    for q in queries:
        for rank_, repo in enumerate(by_query(http, q)):
            # Earlier results match the query better.
            take(_from_repo(repo), "query", 0.7 * (1.0 - rank_ / 30), {"kind": "query", "q": q})
    for s, cand in in_corpus(store, _seed_text(seed, topics), seed["key"]):
        take(cand, "corpus", s / CORPUS_FULL, {"kind": "corpus"})

    ranked = sorted(pool.values(), key=lambda c: (-c.score, c.key))
    shortlist = ranked[:int(conf.get("shortlist", 40))]
    kept = shortlist[:int(conf.get("show", 20))]
    judged = False
    if exe and shortlist:
        try:
            verdicts = judge(cfg, exe, seed, kind, shortlist)
            kept = [c for c in shortlist if c.key in verdicts][:int(conf.get("show", 20))]
            for c in kept:
                c.relation = verdicts[c.key]
            judged = True
        except ClaudeCodeError as exc:
            log.warning("could not judge candidates for %s: %s", seed["title"], str(exc)[:160])

    _store(store, seed, kind, queries, kept, replace=judged)
    return kept


def _store(store: Store, seed: dict, kind: str, queries: list[str], kept: list[Candidate],
           replace: bool) -> None:
    stamp, run = now().isoformat(), store.current_fetch()
    with store.tx():
        if replace:
            # Claude read the shortlist: what it did not keep is not similar,
            # including anything an earlier unjudged pass let through.
            keys = [c.key for c in kept]
            store.conn.execute(
                "DELETE FROM seed_hits WHERE seed_key = ?"
                + (f" AND key NOT IN ({','.join('?' * len(keys))})" if keys else ""),
                (seed["key"], *keys))
        for c in kept:
            store.conn.execute(
                "INSERT INTO seed_hits (seed_key, key, url, title, summary, stars, score, "
                "reasons, relation, found_at, run) VALUES (?,?,?,?,?,?,?,?,?,?,?) "
                "ON CONFLICT(seed_key, key) DO UPDATE SET url=excluded.url, "
                "title=excluded.title, summary=excluded.summary, stars=excluded.stars, "
                "score=excluded.score, reasons=excluded.reasons, "
                "relation=CASE WHEN excluded.relation != '' THEN excluded.relation "
                "ELSE seed_hits.relation END",
                (seed["key"], c.key, c.url, c.title, c.summary, c.stars, round(c.score, 4),
                 json.dumps(c.reasons), c.relation, stamp, run))
        store.conn.execute("UPDATE seeds SET kind = ?, queries = ?, checked_at = ? WHERE key = ?",
                           (kind, json.dumps(queries), stamp, seed["key"]))


def due(store: Store, cfg: Config) -> list[dict]:
    """Seeds never checked, or not within `discover.recheck_days`."""
    gap = timedelta(days=float(cfg.get("discover.recheck_days", 7)))
    return [s for s in seeds(store)
            if not (at := _dt(s["checked_at"])) or now() - at >= gap]


def check_due(cfg: Config, store: Store, http: Http, *, llm: bool = True,
              force: bool = False) -> dict[str, int]:
    """Refresh every seed that is due. Returns {seed title: hits kept}."""
    if cfg.get("discover.seed_saved", True):
        seed_saved(store, http)
    out = {}
    for seed in (seeds(store) if force else due(store, cfg)):
        out[seed["title"]] = len(find(cfg, store, http, seed, llm=llm))
    return out
