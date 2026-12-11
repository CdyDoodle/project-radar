"""Chinese content through the translation layer, with a fake Claude Code."""
import json
import re

import pytest

from radar import ideate, report
from radar import translate as tl
from tests.test_report import seed

class FakeClaude:
    def __init__(self):
        self.prompts = []

    def __call__(self, args, stdin, timeout):
        if args[1:3] == ["auth", "status"]:
            return json.dumps({"loggedIn": True, "authMethod": "claude.ai"})
        self.prompts.append(stdin)
        items = [{"id": i, "zh": "中文：" + text}
                 for i, text in re.findall(r"^\[(t\d+)\] (.*)$", stdin, re.M)]
        return json.dumps({"is_error": False, "structured_output": {"items": items}})


@pytest.fixture
def fake(monkeypatch):
    f = FakeClaude()
    monkeypatch.setattr(ideate, "_invoke", f)
    monkeypatch.setattr(ideate, "find_claude", lambda cfg: "claude")
    return f


@pytest.mark.parametrize("text,ok", [
    ("A columnar database engine", True),
    ("a/infer", False),                       # a repo name
    ("https://example.com/x", False),
    ("已经是中文的描述文字", False),
    ("ok", False),
    ("CUDA", False),                          # one word: a name, not prose
])
def test_translatable(text, ok):
    assert tl.translatable(text) is ok


def test_page_content_is_translated_once_and_kept(store, cfg, fake):
    seed(store, cfg)
    todo = tl.missing(cfg, store)
    assert "A columnar database engine" in todo            # feed description
    assert "Restroom Archive" in todo                       # headline title
    assert "a/infer" not in todo                            # repo names stay
    st = tl.translate_missing(cfg, store)
    assert st["translated"] == st["needed"] == len(todo) and st["failed"] == 0
    assert tl.missing(cfg, store) == []                     # stored: nothing left
    n = len(fake.prompts)
    tl.translate_missing(cfg, store)
    assert len(fake.prompts) == n                           # a second pass sends nothing

    cfg.raw["report"] = {"language": "zh-CN"}
    page = report.build(cfg, store, run_id="r1")[0].read_text(encoding="utf-8")
    assert 'data-zh="中文：A columnar database engine"' in page
    assert '>中文：A columnar database engine<' in page           # shown by default
    assert 'data-en="A columnar database engine"' in page          # English kept
    assert "中文：restroom archive" in page                 # searchable in Chinese
    md = (cfg.out_dir / next(p.name for p in cfg.out_dir.glob("digest-*.md"))).read_text(encoding="utf-8")
    assert "中文：A columnar database engine" in md                # the digest is Chinese too


def test_untranslated_content_falls_back_to_english(store, cfg):
    seed(store, cfg)
    cfg.raw["report"] = {"language": "zh-CN"}
    page = report.build(cfg, store, run_id="r1")[0].read_text(encoding="utf-8")
    assert 'data-zh="A columnar database engine"' in page   # no translation: original


def test_a_failed_batch_leaves_the_rest(store, cfg, monkeypatch):
    calls = {"n": 0}
    good = FakeClaude()

    def flaky(args, stdin, timeout):
        if args[1:3] != ["auth", "status"]:
            calls["n"] += 1
            if calls["n"] <= 2:                              # first batch fails twice
                return json.dumps({"is_error": True, "result": "boom"})
        return good(args, stdin, timeout)

    monkeypatch.setattr(ideate, "_invoke", flaky)
    monkeypatch.setattr(ideate, "find_claude", lambda cfg: "claude")
    cfg.raw["translate"] = {"per_call": 2}
    seed(store, cfg)
    st = tl.translate_missing(cfg, store)
    assert 0 < st["translated"] < st["needed"] and st["failed"] == st["needed"] - st["translated"]
    assert len(tl.missing(cfg, store)) == st["failed"]      # the rest is retried next run


def test_ids_left_out_of_an_answer_are_asked_for_again(store, cfg, monkeypatch):
    good, calls = FakeClaude(), {"n": 0}

    def drops_half(args, stdin, timeout):
        out = good(args, stdin, timeout)
        if args[1:3] == ["auth", "status"]:
            return out
        calls["n"] += 1
        data = json.loads(out)
        if calls["n"] == 1:                                  # first answer: half the ids
            items = data["structured_output"]["items"]
            data["structured_output"]["items"] = items[: len(items) // 2]
        return json.dumps(data)

    monkeypatch.setattr(ideate, "_invoke", drops_half)
    monkeypatch.setattr(ideate, "find_claude", lambda cfg: "claude")
    seed(store, cfg)
    st = tl.translate_missing(cfg, store)
    assert st["failed"] == 0 and calls["n"] == 2 and tl.missing(cfg, store) == []


def test_a_refused_string_costs_only_its_neighbours(store, cfg, monkeypatch):
    # One description the model will not touch fails any call it is part of.
    texts = [f"Sentence number {i} about a compiler" for i in range(40)]
    texts[3] = "The poisoned description nobody will translate"
    calls = []

    def invoke(args, stdin, timeout):
        if args[1:3] == ["auth", "status"]:
            return json.dumps({"loggedIn": True})
        calls.append(stdin)
        if "poisoned" in stdin:
            return json.dumps({"is_error": True, "result": "safeguards flagged this message"})
        items = [{"id": i, "zh": "中文：" + text}
                 for i, text in re.findall(r"^\[(t\d+)\] (.*)$", stdin, re.M)]
        return json.dumps({"is_error": False, "structured_output": {"items": items}})

    monkeypatch.setattr(ideate, "_invoke", invoke)
    monkeypatch.setattr(ideate, "find_claude", lambda cfg: "claude")
    st = tl.translate_missing(cfg, store, texts=texts)
    assert st["translated"] == 30 and st["failed"] == 10     # 40 -> 20 -> 10, then stop
    have = store.translations(tl.LANG)
    assert tl.key(texts[30]) in have and tl.key(texts[15]) in have
    assert tl.key(texts[3]) not in have
