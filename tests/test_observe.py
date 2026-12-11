"""Observations: Claude's notes on a run, driven by a fake CLI."""
import json
import re
from datetime import timedelta

import pytest

from radar import ideate, observe, rank, report
from radar.models import now
from tests.conftest import repo
from tests.test_report import seed


class FakeClaude:
    """Answers with one observation citing the first two items it was shown,
    plus whatever extra ids the test asks for."""

    def __init__(self, extra=(), only=None):
        self.extra, self.only, self.calls = list(extra), only, []

    def __call__(self, args, stdin, timeout):
        self.calls.append((args, stdin))
        if args[1:3] == ["auth", "status"]:
            return json.dumps({"loggedIn": True})
        ids = re.findall(r"ITEM ID: (\w+)", stdin)[:2]
        obs = [{"headline": "Inference servers keep arriving.",
                "detail": "Two of them this run, both with a kv cache.",
                "item_ids": (self.only if self.only is not None else ids + self.extra)}]
        return json.dumps({"is_error": False, "structured_output": {"observations": obs}})


def more(store, cfg):
    seed(store, cfg)
    with store.tx():
        for i in range(6):
            store.upsert(repo(f"x{i}/tool{i}", "An AI agent for the terminal", stars=100 + i))
    rank.rank_all(store, cfg)


@pytest.fixture
def fake(monkeypatch):
    f = FakeClaude()
    monkeypatch.setattr(ideate, "_invoke", f)
    monkeypatch.setattr(ideate, "find_claude", lambda cfg: "claude")
    return f


def test_observations_are_stored_with_the_items_they_cite(store, cfg, fake):
    more(store, cfg)
    assert observe.make(cfg, store) == 1
    ob = observe.load(store)["observations"][0]
    assert ob["headline"] == "Inference servers keep arriving."
    assert len(ob["keys"]) == 2 and all(store.get(k) is not None for k in ob["keys"])


def test_the_prompt_carries_the_run_and_forbids_advice(store, cfg, fake):
    more(store, cfg)
    observe.make(cfg, store)
    args, stdin = fake.calls[-1]
    assert "NEW THIS RUN" in stdin and "a/infer" in stdin
    system = args[args.index("--system-prompt") + 1]
    assert "Never advise" in system and "--tools" in args and args[args.index("--tools") + 1] == ""


def test_ids_the_model_made_up_are_dropped(store, cfg, fake):
    fake.extra = ["deadbeefdeadbeef"]
    more(store, cfg)
    observe.make(cfg, store)
    assert len(observe.load(store)["observations"][0]["keys"]) == 2


def test_an_observation_citing_nothing_real_is_an_error(store, cfg, fake):
    fake.only = ["deadbeefdeadbeef"]
    more(store, cfg)
    with pytest.raises(ideate.ClaudeCodeError):
        observe.make(cfg, store)
    assert observe.load(store) is None


def test_a_run_is_observed_once_unless_forced(store, cfg, fake):
    more(store, cfg)
    observe.make(cfg, store)
    n = len(fake.calls)
    assert observe.make(cfg, store) == 0 and len(fake.calls) == n
    assert observe.make(cfg, store, force=True) == 1


def test_observations_from_an_earlier_run_are_not_shown(store, cfg, fake):
    more(store, cfg)
    observe.make(cfg, store)
    assert observe.load(store)
    store.conn.execute("INSERT OR REPLACE INTO meta VALUES ('fetch_at', ?)",
                       ((now() - timedelta(days=9)).isoformat(),))
    store.begin_fetch()                                  # a new run starts
    assert observe.load(store) is None
    page = report.build(cfg, store, run_id="r1")[0].read_text(encoding="utf-8")
    assert "This run, in short" not in page


def test_too_little_to_observe_spends_nothing(store, cfg, fake):
    seed(store, cfg)                                     # six items
    assert observe.make(cfg, store) == 0
    assert not [c for c in fake.calls if "-p" in c[0]]


def test_the_page_shows_observations_with_links(store, cfg, fake):
    more(store, cfg)
    observe.make(cfg, store)
    page = report.build(cfg, store, run_id="r1")[0].read_text(encoding="utf-8")
    assert "This run, in short" in page and "Inference servers keep arriving." in page
    cited = store.get(observe.load(store)["observations"][0]["keys"][0])
    assert f'class="refs"><a href="{cited["url"]}"' in page


def test_a_dismissed_item_is_not_linked(store, cfg, fake):
    more(store, cfg)
    observe.make(cfg, store)
    for key in observe.load(store)["observations"][0]["keys"]:
        store.set_status(key, "dismissed")
    page = report.build(cfg, store, run_id="r1")[0].read_text(encoding="utf-8")
    assert "Inference servers keep arriving." not in page
