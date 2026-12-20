"""Labels: Claude's reading of what an item is about, with a fake CLI."""
import json
import re

import pytest

from radar import axis, ideate, label, rank, report, themes, trends
from tests.conftest import repo
from tests.test_report import seed


class FakeClaude:
    """Files everything as graphics-media / ai-application unless told otherwise."""

    def __init__(self, answers=None):
        self.answers, self.calls = answers or {}, []

    def __call__(self, args, stdin, timeout):
        if args[1:3] == ["auth", "status"]:
            return json.dumps({"loggedIn": True})
        self.calls.append(stdin)
        labels = []
        for ident, title in re.findall(r"ITEM ID: (\w+)\n  (.+)", stdin):
            labels.append({"id": ident, "primary": "graphics-media", "also": [],
                           "axis": "ai-application", **self.answers.get(title, {})})
        return json.dumps({"is_error": False, "structured_output": {"labels": labels}})


@pytest.fixture
def fake(monkeypatch):
    f = FakeClaude()
    monkeypatch.setattr(ideate, "_invoke", f)
    monkeypatch.setattr(ideate, "find_claude", lambda cfg: "claude")
    return f


def engine(store, cfg):
    """A modeling engine the patterns file under MCP because it ships a server."""
    with store.tx():
        store.upsert(repo("w/sculpt", "A pure-Rust 3D modeling engine with an MCP server",
                          topics=["mcp-server"], stars=900))
    rank.rank_all(store, cfg)
    return store.to_item(store.get("gh:w/sculpt"))


def test_a_label_wins_over_the_patterns(store, cfg, fake):
    before = engine(store, cfg)
    assert themes.primary_of(before) == "mcp"
    assert label.make(cfg, store) == 1
    after = store.to_item(store.get("gh:w/sculpt"))
    assert themes.primary_of(after) == "graphics-media"
    assert themes.of_item(after) == {"graphics-media"}
    assert axis.of_item(after) == axis.APPLICATION
    # The pattern answer is still there for counts that must stay comparable.
    assert themes.primary_of(after, labels=False) == "mcp"


def test_labelled_items_are_not_sent_again(store, cfg, fake):
    engine(store, cfg)
    label.make(cfg, store)
    n = len(fake.calls)
    assert label.make(cfg, store) == 0 and len(fake.calls) == n
    with store.tx():                                    # a refresh keeps the label
        store.upsert(repo("w/sculpt", "A pure-Rust 3D modeling engine with an MCP server"))
    assert store.to_item(store.get("gh:w/sculpt")).label["primary"] == "graphics-media"


def test_themes_radar_does_not_know_are_refused(store, cfg, fake):
    fake.answers["w/sculpt"] = {"primary": "blockchain", "also": ["mcp"]}
    engine(store, cfg)
    assert label.make(cfg, store) == 0
    assert store.get("gh:w/sculpt")["label"] is None


def test_also_keeps_two_known_themes(store, cfg, fake):
    fake.answers["w/sculpt"] = {"also": ["mcp", "nonsense", "graphics-media", "wasm", "web"],
                                "axis": "sideways"}
    engine(store, cfg)
    label.make(cfg, store)
    item = store.to_item(store.get("gh:w/sculpt"))
    assert item.label["also"] == ["mcp", "wasm"] and item.label["axis"] is None
    assert themes.of_item(item) == {"graphics-media", "mcp", "wasm"}
    assert axis.of_item(item) in axis.ALL_AXES          # falls back to the patterns


def test_other_means_no_theme_at_all(store, cfg, fake):
    fake.answers["w/sculpt"] = {"primary": "other"}
    engine(store, cfg)
    label.make(cfg, store)
    item = store.to_item(store.get("gh:w/sculpt"))
    assert themes.of_item(item) == set() and themes.primary_of(item) == themes.UNCLASSIFIED


def test_the_page_groups_by_the_label(store, cfg, fake):
    engine(store, cfg)
    label.make(cfg, store)
    page = report.build(cfg, store)[0].read_text(encoding="utf-8")
    row = page[page.index('data-key="gh:w/sculpt"'):]
    assert 'data-primary="graphics-media"' in row[:600]


def test_trends_keep_counting_by_pattern(store, cfg, fake):
    engine(store, cfg)
    label.make(cfg, store)
    assert "labels=False" in open(trends.__file__, encoding="utf-8").read()


def test_the_prompt_explains_every_theme(store, cfg, fake):
    system = label._system()
    assert all(f"- {name}:" in system for name in themes.ALL_THEMES)
    assert "not mcp" in system
