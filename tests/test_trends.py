"""radar.trends: what changed between runs, counted from the store."""
from datetime import timedelta

from radar import themes, trends
from radar.models import Item, canonical_key, now
from tests.conftest import repo


def run(store, run_id: str, days_ago: float, items) -> int:
    """A run that happened `days_ago`, first seeing whichever items are new."""
    at = (now() - timedelta(days=days_ago, seconds=30)).isoformat()
    store.conn.execute("INSERT INTO runs (id, started_at) VALUES (?, ?)", (run_id, at))
    store.conn.execute("INSERT OR REPLACE INTO meta VALUES ('fetch_at', ?)",
                       ((now() - timedelta(days=400)).isoformat(),))
    seq = store.begin_fetch()
    known = {r["key"] for r in store.conn.execute("SELECT key FROM items")}
    with store.tx():
        for it in items:
            store.upsert(it, seq)
        for it in items:
            if it.key not in known:
                store.conn.execute("UPDATE items SET first_seen = ? WHERE key = ?", (at, it.key))
    return seq


def old_repos(n=20, **kw):
    return [repo(f"old{i}/thing{i}", "A columnar database engine", topics=["rust"], **kw)
            for i in range(n)]


def hf(name: str, tags) -> Item:
    url = f"https://huggingface.co/{name}"
    return Item(key=canonical_key(url), url=url, title=name, source="hf_models",
                summary="A text to speech model", topics=list(tags),
                created_at=now(), metrics={"hf_kind": "model", "hf_likes": 50})


def term_lines(store, cfg) -> list[list[str]]:
    return [c["terms"] for c in trends.build(store, cfg)["terms"]]


def test_a_tag_several_authors_start_using_is_a_new_word(store, cfg):
    run(store, "r1", 30, old_repos())
    run(store, "r2", 0, [repo(f"u{i}/q{i}", "Runs the new model", topics=["qwen9", "rust"])
                         for i in range(3)])
    assert term_lines(store, cfg) == [["qwen9"]]         # "rust" was common before
    line = trends.build(store, cfg)["terms"][0]
    assert line["n"] == 3 and line["before"] == 0
    assert {e["title"] for e in line["examples"]} == {"u0/q0", "u1/q1", "u2/q2"}


def test_one_author_tagging_three_repos_is_not_a_trend(store, cfg):
    run(store, "r1", 30, old_repos())
    run(store, "r2", 0, [repo(f"same/p{i}", "Mine", topics=["my-brand"]) for i in range(3)])
    assert term_lines(store, cfg) == []


def test_tags_that_travel_together_share_a_line(store, cfg):
    run(store, "r1", 30, old_repos())
    run(store, "r2", 0, [repo(f"u{i}/doc{i}", "Parses documents",
                              topics=["docparse", "layout-analysis"]) for i in range(3)])
    lines = term_lines(store, cfg)
    assert len(lines) == 1 and set(lines[0]) == {"docparse", "layout-analysis"}


def test_a_new_source_does_not_make_its_tags_new(store, cfg):
    # Hugging Face was never read before this run: its tags have no history to
    # be compared with, so nothing about them can be called new.
    run(store, "r1", 30, old_repos())
    run(store, "r2", 0, [hf(f"lab{i}/tts{i}", ["text-to-speech"]) for i in range(3)])
    assert term_lines(store, cfg) == []


def test_structural_tags_are_not_words(store, cfg):
    run(store, "r1", 30, old_repos())
    run(store, "r2", 0, [repo(f"u{i}/m{i}", "A model", topics=["cs.cr", "safetensors"])
                         for i in range(4)])
    assert term_lines(store, cfg) == []


def test_theme_shares_count_only_sources_nobody_configures(store, cfg):
    infer, mcp, db = ("LLM inference server with kv cache", "An MCP server for Postgres",
                      "A columnar database engine")
    name = lambda text: themes.primary(themes.classify(text))  # noqa: E731
    assert len({name(infer), name(mcp), name(db)}) == 3
    t = dict(source="github_trending")
    run(store, "r1", 60, [repo(f"a{i}/i{i}", infer, **t) for i in range(10)]
        + [repo(f"a{i}/d{i}", db, **t) for i in range(10)])
    run(store, "r2", 30, [repo(f"b{i}/i{i}", infer, **t) for i in range(10)]
        + [repo(f"b{i}/d{i}", db, **t) for i in range(10)])
    run(store, "r3", 0, [repo(f"c{i}/i{i}", infer, stars=i, **t) for i in range(16)]
        + [repo(f"c{i}/d{i}", db, **t) for i in range(4)]
        # A topic search added to config.toml: forty hits that say nothing
        # about what the world is doing.
        + [repo(f"s{i}/m{i}", mcp, source="github_search") for i in range(40)])
    rows = {r["id"]: r for r in trends.build(store, cfg)["themes"]}
    assert name(mcp) not in rows
    up, down = rows[name(infer)], rows[name(db)]
    assert up["shares"] == [50.0, 50.0, 80.0] and up["trend"] == "up" and up["delta"] == 30.0
    assert down["counts"] == [10, 10, 4] and down["trend"] == "down"
    assert up["top"]["title"].startswith("c") and "/i" in up["top"]["title"]


def test_builders_are_solo_accounts_with_several_ai_projects(store, cfg):
    ai = "An AI agent that reviews pull requests"
    user = dict(owner_type="User")
    run(store, "r1", 0, [
        repo("Maker/one", ai, stars=900, **user), repo("Maker/two", ai, stars=40, **user),
        repo("Once/only", ai, **user),                              # a single project
        repo("BigCo/a", ai, owner_type="Organization"),
        repo("BigCo/b", ai, owner_type="Organization"),
        repo("Plain/x", "A columnar database engine", **user),      # no AI in it
        repo("Plain/y", "A columnar database engine", **user),
        repo("alice/a", ai, **user), repo("alice/b", ai, **user),   # already watched
    ])
    from radar import rank
    rank.rank_all(store, cfg)
    builders = trends.build(store, cfg)["builders"]
    assert [b["login"] for b in builders] == ["Maker"]
    b = builders[0]
    assert b["url"] == "https://github.com/Maker" and b["n"] == 2 and b["new"] == 2
    assert {r["name"] for r in b["repos"]} == {"one", "two"}


def test_one_run_has_nothing_to_compare_with(store, cfg):
    run(store, "r1", 0, old_repos(5))
    t = trends.build(store, cfg)
    assert t["terms"] == [] and t["themes"] == [] and t["new"] == 5


def test_fetches_close_together_are_one_run(store, cfg):
    for run_id, hours in (("a", 30), ("b", 29), ("c", 2)):
        store.conn.execute("INSERT INTO runs (id, started_at) VALUES (?, ?)",
                           (run_id, (now() - timedelta(hours=hours)).isoformat()))
    assert len(trends.run_starts(store)) == 2


def test_a_tag_already_common_before_is_not_a_new_word(store, cfg):
    # 300 earlier items make any tag look rare by rate alone.
    run(store, "r1", 30, old_repos(300)
        + [repo(f"g{i}/gui{i}", "A GUI toolkit", topics=["gui"]) for i in range(8)])
    run(store, "r2", 0, [repo(f"n{i}/gui{i}", "A GUI toolkit", topics=["gui"]) for i in range(3)])
    assert term_lines(store, cfg) == []
