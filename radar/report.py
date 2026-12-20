"""Static HTML dashboard + markdown digest. No server, no build step.

The whole feed is rendered into the page with data attributes, and filtering,
sorting, grouping and paging all happen client-side. That keeps it a single
file you can open from disk, mail to yourself, or keep open in a tab while a
scheduled run rewrites it underneath.

Two languages. Every piece of interface text, and the content through
radar.translate, is rendered in English and Simplified Chinese (`data-en` /
`data-zh`); the page's toggle switches without a rebuild and
`report.language` picks the default. Repo names stay as written.

The markup and styles live in radar/templates.
"""
from __future__ import annotations

import json
from collections import Counter
from datetime import datetime
from pathlib import Path

from jinja2 import Environment
from markupsafe import Markup

from radar import axis, diversify, rank, themes
from radar.config import Config
from radar.models import now
from radar.rank import explain
from radar.store import Store

LANGS = ("en", "zh")


def norm_lang(value) -> str:
    """'zh-CN', 'zh_CN', 'ZH' and 'zh' all mean Simplified Chinese."""
    v = str(value or "en").lower().replace("_", "-")
    return "zh" if v.startswith("zh") else "en"


# The page lives in radar/templates: dashboard.html (Jinja) and dashboard.css,
# spliced in at __CSS__ so the output stays one self-contained file.
TEMPLATES = Path(__file__).resolve().parent / "templates"
TEMPLATE = (TEMPLATES / "dashboard.html").read_text(encoding="utf-8")


def _both(en: str, zh: str) -> dict:
    return {"en": en, "zh": zh}


def _metrics_line(metrics: dict) -> dict:
    en, zh = [], []
    if metrics.get("stars"):
        en.append(f"{int(metrics['stars']):,}*"); zh.append(f"{int(metrics['stars']):,} 星")
    if metrics.get("stars_per_day_recent") is not None:
        r = metrics["stars_per_day_recent"]
        en.append(f"{r}/day now"); zh.append(f"近期 {r}/天")
    elif metrics.get("stars_per_day"):
        en.append(f"{metrics['stars_per_day']}/day"); zh.append(f"{metrics['stars_per_day']}/天")
    if metrics.get("hn_points"):
        en.append(f"HN {int(metrics['hn_points'])}"); zh.append(f"HN {int(metrics['hn_points'])} 分")
    if metrics.get("lobsters_score"):
        en.append(f"lob {int(metrics['lobsters_score'])}"); zh.append(f"Lobsters {int(metrics['lobsters_score'])} 分")
    if metrics.get("hf_upvotes"):
        en.append(f"HF {int(metrics['hf_upvotes'])}"); zh.append(f"HF {int(metrics['hf_upvotes'])} 赞")
    if metrics.get("hf_likes"):
        en.append(f"HF {int(metrics['hf_likes'])} likes"); zh.append(f"HF {int(metrics['hf_likes'])} 赞")
    if metrics.get("bsky_likes"):
        en.append(f"bsky {int(metrics['bsky_likes'])}"); zh.append(f"Bluesky {int(metrics['bsky_likes'])} 赞")
    if metrics.get("starred_by"):
        who = ",".join(metrics["starred_by"][:4])
        en.append("watched by " + who); zh.append("关注者 star：" + who)
    if metrics.get("worked_on_by"):
        who = ",".join(metrics["worked_on_by"][:4])
        en.append("built by " + who); zh.append("关注者在做：" + who)
    if metrics.get("days_since_push") is not None:
        d = metrics["days_since_push"]
        en.append(f"push {d}d ago"); zh.append(f"{d} 天前推送")
    return _both("  ".join(en), "  ".join(zh))


def _reason(item, sources: list[str], is_new: bool, signals: dict | None = None) -> dict:
    """Why this item is worth a glance, built from signals already computed.

    Deterministic on purpose: it has to say something useful without any
    Claude Code pass having run.
    """
    en, zh = [], []
    if is_new:
        en.append("new this run"); zh.append("本次新增")
    m = item.metrics
    sig = signals or {}
    if sig.get("stars_per_day_recent") is not None:
        r = sig["stars_per_day_recent"]
        en.append(f"{r}/day lately"); zh.append(f"近期每天 {r} 星")
        if sig.get("accel", 0) >= 2:
            en.append(f"{sig['accel']}x its usual pace"); zh.append(f"是平常的 {sig['accel']} 倍")
    elif m.get("stars_per_day"):
        en.append(f"{m['stars_per_day']}/day"); zh.append(f"每天 {m['stars_per_day']} 星")
    if m.get("stars"):
        en.append(f"{int(m['stars']):,} stars"); zh.append(f"{int(m['stars']):,} 星")
    if m.get("hn_points"):
        en.append(f"{int(m['hn_points'])} HN points"); zh.append(f"HN {int(m['hn_points'])} 分")
    if m.get("hf_upvotes"):
        en.append(f"{int(m['hf_upvotes'])} HF upvotes"); zh.append(f"Hugging Face {int(m['hf_upvotes'])} 赞")
    if m.get("params"):
        from radar.sources.huggingface import size_label
        en.append(f"{size_label(m['params'])} parameters"); zh.append(f"{size_label(m['params'])} 参数")
    if m.get("hf_likes"):
        kind = "Space" if m.get("hf_kind") == "space" else "model"
        en.append(f"{int(m['hf_likes'])} likes on the HF {kind}")
        zh.append(f"Hugging Face {'Space' if kind == 'Space' else '模型'} {int(m['hf_likes'])} 赞")
    if m.get("hf_downloads"):
        en.append(f"{int(m['hf_downloads']):,} downloads"); zh.append(f"下载 {int(m['hf_downloads']):,} 次")
    if m.get("bsky_likes"):
        en.append(f"{int(m['bsky_likes'])} Bluesky likes"); zh.append(f"Bluesky {int(m['bsky_likes'])} 赞")
    if m.get("starred_by"):
        who = ", ".join(m["starred_by"][:3])
        en.append("starred by " + who); zh.append(who + " 已 star")
    if m.get("worked_on_by"):
        who = ", ".join(m["worked_on_by"][:3])
        en.append("built by " + who); zh.append(who + " 正在开发")
    if len(sources) > 1:
        en.append(f"{len(sources)} sources agree"); zh.append(f"{len(sources)} 个来源共同提到")
    if m.get("arxiv_category"):
        en.append(m["arxiv_category"]); zh.append(m["arxiv_category"])
    if m.get("impl_checked_at"):
        if m.get("impl_count"):
            repo = (m.get("impl_repos") or ["?"])[0]
            en.append(f"has code: {repo}"); zh.append(f"已有代码：{repo}")
        else:
            en.append("no code found"); zh.append("未找到代码")
    return _both(" · ".join(en), " · ".join(zh))


LANES = {
    "saved": (_both("Saved", "已保存"),
              _both("what you marked worth keeping", "你标记为值得保留的条目")),
    "new": (_both("New this run", "本次新增"),
            _both("highest-scoring things that were not here last time", "上次没有、这次得分最高的条目")),
    "indie": (_both("Solo-built AI", "个人开发者的 AI 作品"),
              _both("AI projects under a personal account, and Show HN launches: what one person can ship",
                    "个人账号下的 AI 项目和 Show HN 发布：一个人能做出什么")),
    "fastest": (_both("Moving fastest", "增长最快"),
                _both("star velocity against the rest of the corpus, famous repos excluded",
                      "相对整个语料库的星增速，不含已成名的仓库")),
    "agree": (_both("Several sources agree", "多个来源共同提到"),
              _both("independent corroboration is the strongest signal here", "多个来源独立印证是这里最强的信号")),
    "breakout": (_both("Breaking out", "正在爆发"),
                 _both("growing at least twice as fast as its lifetime average, measured between runs",
                       "两次运行之间测得的增速，至少是其历史平均的两倍")),
    "watchlist": (_both("From your watchlist", "来自你的关注列表"),
                  _both("engineers whose taste you chose to borrow", "你选择借鉴其眼光的工程师")),
    "papers": (_both("Papers nobody has implemented", "尚无人实现的论文"),
               _both("checked: no code on Hugging Face or GitHub. The gap is the project",
                     "已核实：Hugging Face 和 GitHub 上都没有代码。空白本身就是项目")),
    "papers_unchecked": (_both("Papers, not yet checked for code", "论文，尚未核实是否有代码"),
                         _both("run radar gaps to check which have no implementation",
                               "运行 radar gaps 核实哪些还没有实现")),
}


def _highlights(store: Store, cfg: Config, since: str | None,
                per_lane: int = 4) -> list[dict]:
    """A few small lanes, each answering a different question.

    One ranked list cannot say "this is moving fast" and "several sources
    independently agree" and "someone whose taste you trust starred this" at
    once -- those are different reasons to look, and collapsing them into a
    single score is exactly what loses the reason.
    """
    pool = store.items(limit=400)
    prepared = []
    for row in pool:
        item = store.to_item(row)
        bd = json.loads(row["breakdown"] or "{}")
        penalties = bd.get("penalties", {})
        prepared.append({
            "row": row, "item": item,
            "sources": sorted(item.sources),
            "is_new": bool(since and (row["first_seen"] or "") >= since),
            "mega": "mega" in penalties,
            "signals": bd.get("signals", {}),
        })

    def entry(p) -> dict:
        item = p["item"]
        ax = axis.of_item(item)
        th = themes.primary_of(item)
        return {
            "title": item.title, "url": item.url, "key": item.key,
            "summary": (item.summary or "").strip(),
            "score": p["row"]["score"],
            "axis": _both(axis.label(ax), axis.label(ax, "zh")),
            "theme": _both(th, themes.label(th, "zh")),
            "reason": _reason(item, p["sources"], p["is_new"], p["signals"]),
        }

    topics = _topic_lanes(cfg)
    titles = {**LANES, **{f"topic:{t['key']}": (t["title"], t["note"]) for t in topics}}
    used: set[str] = set()

    def take(candidates, n=per_lane):
        out = []
        for p in candidates:
            key = p["row"]["id"]
            if key in used:
                continue
            used.add(key)
            out.append(entry(p))
            if len(out) >= n:
                break
        return out

    by_score = sorted(prepared, key=lambda p: -p["row"]["score"])
    lanes = [
        ("saved", take([p for p in by_score if p["row"]["status"] == "saved"], n=6)),
        # Subjects you chose to follow come before the generic lanes, which
        # would otherwise claim their items first.
        *[(f"topic:{t['key']}", take([p for p in by_score if _on_topic(p["item"], t)], n=6))
          for t in topics],
        ("new", take([p for p in by_score if p["is_new"]])),
        ("indie", take([p for p in by_score if not p["mega"] and rank.indie(p["item"])
                        and axis.of_item(p["item"]) != axis.NON_AI], n=6)),
        # A 200k-star repo is the fastest thing on the page and the least
        # useful: you can't do frontier work where everyone already is.
        ("fastest", take(sorted(
            [p for p in prepared if p["item"].metrics.get("stars_per_day") and not p["mega"]],
            key=lambda p: -p["item"].metrics["stars_per_day"]))),
        ("breakout", take(sorted(
            [p for p in prepared if not p["mega"]
             and (p["signals"].get("accel") or 0) >= 2
             and (p["signals"].get("stars_per_day_recent") or 0) >= 5],
            key=lambda p: -p["signals"]["stars_per_day_recent"]))),
        ("agree", take([p for p in by_score if len(p["sources"]) > 1])),
        ("watchlist", take([p for p in by_score
                            if p["item"].metrics.get("starred_by") or p["item"].metrics.get("worked_on_by")])),
    ]
    papers = [p for p in by_score if p["row"]["key"].startswith("arxiv:")]
    checked = [p for p in papers if p["item"].metrics.get("impl_checked_at")]
    if checked:
        lanes.append(("papers", take([p for p in checked if not p["item"].metrics.get("impl_count")])))
    else:
        lanes.append(("papers_unchecked", take(papers)))
    return [{"key": k, "title": titles[k][0], "note": titles[k][1], "items": i}
            for k, i in lanes if i]


def _topic_lanes(cfg: Config) -> list[dict]:
    """Lanes for subjects you follow, from `[[report.topic_lanes]]` in config.toml."""
    out = []
    for t in cfg.get("report.topic_lanes", []) or []:
        terms = [x.lower() for x in t.get("terms", []) if x.strip()]
        wanted = {x for x in t.get("themes", []) if x}
        if not (t.get("key") and (terms or wanted)):
            continue
        en, zh = t.get("en") or t["key"], t.get("zh") or t.get("en") or t["key"]
        out.append({"key": t["key"], "terms": terms, "themes": wanted,
                    "ai_only": bool(t.get("ai_only", True)),
                    "feed_min": int(t.get("feed_min", 40)),
                    "title": _both(en, zh),
                    "note": _both(t.get("note_en", ""), t.get("note_zh") or t.get("note_en", ""))})
    return out


def _on_topic(item, topic: dict) -> bool:
    """A theme from radar/themes.py, or a term in the name, description or
    topics. Never the README: its boilerplate "Security" section would put
    half the corpus in a security lane."""
    text = " ".join([item.title or "", item.summary or "", " ".join(item.topics)]).lower()
    if not (topic["themes"] & themes.of_item(item)
            or any(rank.term_pattern(term).search(text) for term in topic["terms"])):
        return False
    return not topic["ai_only"] or axis.of_item(item) != axis.NON_AI


def _badges(item, is_new: bool, on_topics: list[dict]) -> list[dict]:
    """Short labels for the signal column: why to look, before the numbers."""
    out = []
    if is_new:
        out.append({**_both("new", "新"), "cls": "new"})
    if item.metrics.get("show_hn"):
        out.append({**_both("Show HN", "Show HN"), "cls": "indie"})
    elif rank.indie(item):
        out.append({**_both("solo-built", "个人作品"), "cls": "indie"})
    for t in on_topics:
        out.append({**t["title"], "cls": "topic"})
    if item.metrics.get("starred_by") or item.metrics.get("worked_on_by"):
        out.append({**_both("watchlist", "关注列表"), "cls": "watch"})
    return out


def _quick_views(rows: list[dict], cfg: Config) -> list[dict]:
    """One-click slices of the feed along the lines the profile cares about.
    Empty slices are left out; "all" always comes first."""
    views = [("indie", _both("Solo-built AI", "个人 AI 作品"))]
    views += [(f"topic:{t['key']}", t["title"]) for t in _topic_lanes(cfg)]
    views += [("new", _both("New this run", "本次新增")), ("saved", _both("Saved", "已保存"))]
    out = [{"key": "", **_both("All", "全部"), "n": len(rows)}]
    for key, title in views:
        n = sum(1 for r in rows if key in r["quick"].split())
        if n:
            out.append({"key": key, **title, "n": n})
    return out


def _card(row) -> dict | None:
    """What Claude wrote after reading the item, for the feed's fold-out.

    `adjacent_ideas` on older cards is left out on purpose: radar reports what
    a project is, not what to build next to it.
    """
    try:
        card = json.loads(row["card"] or "null")
    except ValueError:
        return None
    if not isinstance(card, dict) or not card.get("what_it_is"):
        return None
    depth_ = card.get("technical_depth")
    return {"what": card["what_it_is"], "depth": depth_ if isinstance(depth_, int) else None,
            "depth_reason": card.get("depth_reason") or "", "open": card.get("frontier") or "",
            "thin": bool(card.get("low_substance"))}


def _observations(store: Store) -> list[dict]:
    """This run's observations with the items they cite, still resolvable."""
    from radar import observe
    out = []
    for ob in (observe.load(store) or {}).get("observations", []):
        refs = []
        for key in ob.get("keys", []):
            row = store.get(key)
            if row is not None and row["status"] != "dismissed":
                refs.append({"key": key, "title": row["title"], "url": row["url"]})
        if refs:
            out.append({"headline": ob["headline"], "detail": ob["detail"], "refs": refs})
    return out


def _why(reasons: list[dict], seed: str) -> list[dict]:
    """A hit's evidence as short bilingual lines."""
    out = []
    tags = [r["topic"] for r in reasons if r.get("kind") == "topic"]
    for r in reasons:
        kind = r.get("kind")
        if kind == "costar" and r.get("via") == "forks":
            out.append(_both(f"{r['n']} of the {r['of']} people who forked {seed} also starred it",
                             f"fork 了 {seed} 的 {r['of']} 人里，{r['n']} 人也 star 了它"))
        elif kind == "costar":
            out.append(_both(f"{r['n']} of {seed}'s {r['of']} latest stargazers also starred it",
                             f"最近 star {seed} 的 {r['of']} 人里，{r['n']} 人也 star 了它"))
        elif kind == "query":
            out.append(_both(f"found by searching “{r['q']}”", f"搜索“{r['q']}”找到"))
        elif kind == "corpus":
            out.append(_both("already in radar, described alike", "radar 库里已有，描述相近"))
    if tags:
        out.insert(0, _both("shares the tag" + ("s " if len(tags) > 1 else " ") + ", ".join(tags),
                            "同标签：" + "、".join(tags)))
    return out


def _seeds(store: Store) -> list[dict]:
    """Seeds and the similar projects found for each, for the Similar view."""
    from radar import discover
    run = store.current_fetch()
    out = []
    for s in discover.seeds(store):
        short = s["title"].split("/")[-1]
        hits = [{**h, "new": h["run"] == run, "why": _why(h["reasons"], short),
                 "summary_is_title": h["summary"].strip() == h["title"].strip()}
                for h in s["hits"]]
        out.append({**s, "hits": hits, "new": sum(1 for h in hits if h["new"])})
    return out


def _trends(store: Store, cfg: Config) -> dict:
    from radar import trends
    t = dict(trends.build(store, cfg))
    t["peak"] = max([s for r in t["themes"] for s in r["shares"]] + [1.0])
    return t


def _rows(store: Store, cfg: Config, limit: int, since: str | None = None) -> list[dict]:
    """Feed rows in curated (redundancy-filtered) order.

    The client can re-sort by raw score, so curated order is emitted as a
    position index rather than being the only thing available.

    Topics you follow (`[[report.topic_lanes]]`) each keep up to `feed_min`
    of their best items in the feed even below the cut, appended after the
    curated list: a niche you asked for should not vanish because it trends
    less than inference engines.
    """
    topics = _topic_lanes(cfg)
    ranked = store.items(limit=max(limit * 2, limit + 60))
    ordered = diversify.diversified(store, ranked, cfg, limit)
    if topics:
        have = {r["key"] for r in ordered}
        for t in topics:
            want = t["feed_min"] - sum(1 for r in ordered if _on_topic(store.to_item(r), t))
            for r in store.items(limit=3000) if want > 0 else []:
                if want <= 0:
                    break
                if r["key"] not in have and _on_topic(store.to_item(r), t):
                    ordered.append(r); have.add(r["key"]); want -= 1

    items = [store.to_item(r) for r in ordered]
    theme_sets = [themes.of_item(it) for it in items]

    out = []
    for row, item, tset in zip(ordered, items, theme_sets):
        breakdown = json.loads(row["breakdown"] or "{}")
        age = None
        if item.created_at:
            age = (now() - item.created_at).total_seconds() / 86400
        ax = axis.of_item(item)
        is_new = bool(since and (row["first_seen"] or "") >= since)
        on_topics = [t for t in topics if _on_topic(item, t)]
        out.append({
            "key": item.key, "status": row["status"], "note": row["note"] or "",
            "score": row["score"], "title": item.title, "url": item.url,
            "summary": item.summary or "", "lang": item.lang,
            "topics": item.topics, "sources": sorted(item.sources),
            "themes": sorted(tset),
            "theme_labels": [_both(t, themes.label(t, "zh")) for t in sorted(tset)],
            "primary": themes.primary_of(item),
            "axis": ax,
            "axis_label": _both(axis.label(ax), axis.label(ax, "zh")),
            "why": _both(explain(breakdown), explain(breakdown, "zh")),
            "metrics_line": _metrics_line({**item.metrics, **breakdown.get("signals", {})}),
            "reason": _reason(item, sorted(item.sources), False, breakdown.get("signals", {})),
            "badges": _badges(item, is_new, on_topics),
            "card": _card(row),
            # Most trending repos sit under a personal account, so the quick
            # view narrows to solo-built AI work, as the Overview lane does.
            "quick": " ".join(["indie"] * bool(rank.indie(item) and ax != axis.NON_AI)
                              + ["new"] * is_new
                              + [f"topic:{t['key']}" for t in on_topics]
                              + ["saved"] * (row["status"] == "saved")),
            "velocity": round(breakdown.get("components", {}).get("velocity", 0), 4),
            "age_days": round(age, 1) if age is not None else 99999,
            "stars": int(item.metrics.get("stars") or 0),
        })
    return out


def build(cfg: Config, store: Store, run_id: str | None = None,
          feed_limit: int = 250, api_token: str | None = None,
          record: set | None = None) -> tuple[Path, Path]:
    """Write the dashboard and digest.

    `api_token` is set only by `radar serve`: the page then talks to the local
    server. The published page never carries one and stays fully static.

    `record` is for radar.translate: render without writing anything, adding
    every content string the page shows to the set.
    """
    from radar.translate import Translator
    tr = Translator(store, record)
    lang = norm_lang(cfg.get("report.language", "en"))
    run_id = run_id or store.latest_run() or "adhoc"
    from radar import track as tk
    run_no = store.current_fetch()
    tracks = []
    for t in tk.tracks(store):
        t["new"] = tk.new_hits(t, run_no)
        tracks.append(t)
    since = store.run_started(run_id)
    rows = _rows(store, cfg, feed_limit, since)
    highlights = _highlights(store, cfg, since)
    observations = _observations(store)
    trend = _trends(store, cfg)
    counts_axis = Counter(r["axis"] for r in rows)
    mix = {
        # "new" counts the whole run, not just what reached the highlights.
        "new": store.count_since(since) if since else 0,
        "infra": counts_axis.get("ai-infra", 0),
        "applied": counts_axis.get("ai-application", 0),
        "nonai": counts_axis.get("non-ai", 0),
        "agree": sum(1 for r in rows if len(r["sources"]) > 1),
    }
    source_names = sorted({s for r in rows for s in r["sources"]})
    theme_ids = sorted({t for r in rows for t in r["themes"]})
    theme_names = [{"id": t, "en": t, "zh": themes.label(t, "zh")} for t in theme_ids]
    languages = sorted({r["lang"] for r in rows if r["lang"]})
    quick = _quick_views(rows, cfg)
    counts = store.counts()
    # "Tracked" is what recent runs still see; forgotten items are not in play.
    stats = {"total": len(store.items(include_dismissed=True)),
             "sources": source_names, **counts}
    generated = datetime.now().strftime("%Y-%m-%d %H:%M")

    env = Environment(autoescape=True)

    def T(text):
        """Content in both languages; Chinese falls back to the original."""
        if not text:
            return ""
        zh = tr(text) or text
        return Markup('<span data-en="{0}" data-zh="{1}">{2}</span>').format(
            text, zh, zh if lang == "zh" else text)

    def TT(title, key):
        # Repo names are names; headlines and paper titles are prose.
        return title if str(key or "").startswith("gh:") else T(title)

    env.globals.update(T=T, TT=TT, tr=tr)
    html = env.from_string(TEMPLATE.replace("__CSS__", CSS)).render(
        generated=generated, run_id=run_id, rows=rows,
        api=api_token, tracks=tracks, run_no=run_no,
        source_names=source_names, theme_names=theme_names, languages=languages,
        theme_labels=themes.LABELS_ZH, lang=lang,
        axes=[{"id": a, "en": axis.label(a), "zh": axis.label(a, "zh")} for a in axis.ALL_AXES],
        stats=stats, highlights=highlights, mix=mix, quick=quick,
        observations=observations, trends=trend, seeds=_seeds(store),
        has_trends=bool(trend["terms"] or trend["themes"] or trend["builders"]),
    )
    if record is not None:
        return None, None
    if api_token:
        # Never overwrite index.html with a page carrying the local API token:
        # index.html is what `radar publish` ships.
        served = cfg.out_dir / "served.html"
        served.write_text(html, encoding="utf-8")
        return served, None
    html_path = cfg.out_dir / "index.html"
    html_path.write_text(html, encoding="utf-8")

    md_path = cfg.out_dir / f"digest-{datetime.now():%Y-%m-%d}.md"
    md_path.write_text(_markdown(rows, generated, highlights, mix, lang,
                                 (lambda t: (tr(t) or t) if t else t) if lang == "zh" else None,
                                 observations),
                       encoding="utf-8")
    return html_path, md_path


MD = {
    "en": {"digest": "radar digest", "new": "new", "infra": "AI infra", "applied": "AI applied",
           "nonai": "no AI", "worth": "Worth a look", "obs": "This run, in short", "difficulty": "difficulty", "novelty": "novelty", "weeks": "weeks",
           "why_now": "Why now.", "hard": "Hard parts", "learn": "You will learn",
           "milestones": "Milestones", "prior": "Prior art", "kill": "Kill criteria.",
           "sources": "Sources", "ranked": "Ranked signal"},
    "zh": {"digest": "radar 摘要", "new": "本次新增", "infra": "AI 基础设施", "applied": "AI 应用",
           "nonai": "非 AI", "worth": "值得一看", "obs": "本期观察", "difficulty": "难度", "novelty": "新颖度", "weeks": "周",
           "why_now": "为什么是现在。", "hard": "难点", "learn": "你会学到",
           "milestones": "里程碑", "prior": "已有工作", "kill": "放弃标准。",
           "sources": "来源", "ranked": "排名信号"},
}


def _markdown(rows: list[dict], generated: str,
              highlights: list[dict] | None = None, mix: dict | None = None,
              lang: str = "en", tr=None, observations: list[dict] | None = None) -> str:
    W = MD.get(lang, MD["en"])
    t = tr or (lambda x: x)
    L = [f"# {W['digest']} - {generated}", ""]
    if mix:
        L += [f"`{mix['new']} {W['new']}` · `{mix['infra']} {W['infra']}` · "
              f"`{mix['applied']} {W['applied']}` · `{mix['nonai']} {W['nonai']}`", ""]
    if observations:
        L += [f"## {W['obs']}", ""]
        for o in observations:
            refs = " · ".join(f"[{r['title'].replace('|', chr(92) + '|')}]({r['url']})"
                              for r in o["refs"])
            L += [f"- **{t(o['headline'])}** {t(o['detail'])}", f"  <br>{refs}"]
        L.append("")
    if highlights:
        L += ["<details open>", f"<summary><b>{W['worth']}</b></summary>", ""]
        for lane in highlights:
            L += [f"### {lane['title'][lang]}", f"*{lane['note'][lang]}*", ""]
            for it in lane["items"]:
                # Repo names stay; paper and headline titles are translated.
                title = it["title"] if str(it.get("key", "")).startswith("gh:") else t(it["title"])
                L.append(f"- **[{title.replace('|', chr(92) + '|')}]({it['url']})** "
                         f"`{it['score']:.2f}` — {it['reason'][lang]}")
                if it["summary"]:
                    L.append(f"  <br>{t(it['summary'][:150])}")
            L.append("")
        L += ["</details>", "", "---", ""]
    # Group the digest by theme -- reads far better than a flat 60-row table.
    L += [f"## {W['ranked']}", ""]
    by_theme: dict[str, list[dict]] = {}
    for r in rows[:80]:
        by_theme.setdefault(r["primary"], []).append(r)

    def order(kv):
        theme, group = kv
        # Unclassified last; otherwise best-scoring theme first.
        return (theme == themes.UNCLASSIFIED, -max(r["score"] for r in group))

    for theme, group in sorted(by_theme.items(), key=order):
        L += [f"### {themes.label(theme, lang)}  ({len(group)})", ""]
        for r in group:
            title = (r["title"] if r["key"].startswith("gh:") else t(r["title"])).replace("|", "\\|")
            L.append(f"- **{r['score']:.2f}** [{title}]({r['url']}) — {r['why'][lang]}")
        L.append("")
    return "\n".join(L) + "\n"


CSS = (TEMPLATES / "dashboard.css").read_text(encoding="utf-8")
