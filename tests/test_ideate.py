"""The Claude Code path, driven by a fake CLI. Nothing here spends usage."""
import json
import re
from datetime import timedelta

import pytest

from radar import ideate, rank
from radar.models import now
from tests.test_report import seed

CARD = {"what_it_is": "An inference server.", "technical_depth": 4,
        "depth_reason": "custom kv cache", "frontier": "multi-node",
        "adjacent_ideas": ["a", "b"], "low_substance": False}

class FakeClaude:
    """Stands in for `_invoke`: answers auth checks and structured calls."""

    def __init__(self, logged_in=True, shallow=(), bad_first=False):
        self.logged_in = logged_in
        self.shallow = set(shallow)
        self.bad_first = bad_first
        self.calls = []

    def __call__(self, args, stdin, timeout):
        self.calls.append((args, stdin))
        if args[1:3] == ["auth", "status"]:
            return json.dumps({"loggedIn": self.logged_in, "authMethod": "claude.ai"})
        if not self.logged_in:
            return json.dumps({"is_error": True, "result": "Not logged in · Please run /login"})
        schema = json.loads(args[args.index("--json-schema") + 1])
        if self.bad_first:
            self.bad_first = False
            return json.dumps({"is_error": False, "structured_output": {"nope": 1}})
        if "cards" in schema["properties"]:
            ids = re.findall(r"ITEM ID: (\w+)", stdin)
            cards = [{**CARD, "id": i,
                      "technical_depth": 1 if i in self.shallow else 4,
                      "low_substance": i in self.shallow} for i in ids]
            return json.dumps({"is_error": False, "structured_output": {"cards": cards}})
        # A plain-text JSON answer (no structured_output) must be accepted too.
        return json.dumps({"is_error": False, "result": "```json\n" + json.dumps(
            {"id": "x", "what_it_is": "y"}) + "\n```"})


@pytest.fixture
def fake(monkeypatch, cfg):
    f = FakeClaude()
    monkeypatch.setattr(ideate, "_invoke", f)
    monkeypatch.setattr(ideate, "find_claude", lambda cfg: "claude")
    return f


def test_cards_are_written(store, cfg, fake):
    seed(store, cfg)
    assert ideate.make_cards(cfg, store) == 3        # cards.count = 3 in the test config
    carded = [r for r in store.items() if r["card"]]
    assert len(carded) == 3
    assert all(json.loads(r["card"])["carded_at"] for r in carded)


def test_fresh_cards_are_not_redone(store, cfg, fake):
    seed(store, cfg)
    ideate.make_cards(cfg, store)
    first = {r["id"] for r in store.items() if r["card"]}
    n_calls = len(fake.calls)
    ideate.make_cards(cfg, store)                      # tops up from the uncarded rest
    resent = set()
    for args, stdin in fake.calls[n_calls:]:
        resent |= set(re.findall(r"ITEM ID: (\w+)", stdin))
    assert resent and not (resent & first)


def test_expired_cards_are_redone(store, cfg, fake):
    seed(store, cfg)
    ideate.make_cards(cfg, store)
    old = (now() - timedelta(days=90)).isoformat()
    for r in store.items():
        if r["card"]:
            store.set_card(r["id"], {**json.loads(r["card"]), "carded_at": old})
    assert ideate.make_cards(cfg, store) == 3


def test_invalid_answer_is_retried(store, cfg, monkeypatch):
    f = FakeClaude(bad_first=True)
    monkeypatch.setattr(ideate, "_invoke", f)
    monkeypatch.setattr(ideate, "find_claude", lambda cfg: "claude")
    seed(store, cfg)
    assert ideate.make_cards(cfg, store, limit=2) == 2


def test_the_models_explanation_reaches_the_error(store, cfg, monkeypatch):
    def refuses(args, stdin, timeout):
        if args[1:3] == ["auth", "status"]:
            return json.dumps({"loggedIn": True, "authMethod": "claude.ai"})
        return json.dumps({"is_error": False, "result": "The schema contradicts itself on `title`."})
    monkeypatch.setattr(ideate, "_invoke", refuses)
    monkeypatch.setattr(ideate, "find_claude", lambda cfg: "claude")
    seed(store, cfg)
    exe = ideate.require_login(cfg)
    with pytest.raises(ideate.ClaudeCodeError, match="contradicts itself"):
        ideate.run_claude(cfg, exe, "sys", "prompt", ideate.CardBatch)


def test_token_refresh_race_is_waited_out(store, cfg, monkeypatch):
    """The first run of a day: every process races to refresh the login token."""
    good = FakeClaude()
    state = {"failures": 2}

    def racing(args, stdin, timeout):
        if "-p" in args and state["failures"]:
            state["failures"] -= 1
            return json.dumps({"is_error": True, "result":
                               "Failed to refresh OAuth token: another Claude Code "
                               "process is refreshing it or exited mid-refresh."})
        return good(args, stdin, timeout)

    slept = []
    monkeypatch.setattr(ideate, "_invoke", racing)
    monkeypatch.setattr(ideate, "find_claude", lambda cfg: "claude")
    monkeypatch.setattr(ideate, "_sleep", slept.append)
    seed(store, cfg)
    assert ideate.make_cards(cfg, store) == 3
    assert slept == [20, 60]          # waited it out instead of failing the batch


def test_first_card_batch_runs_before_the_rest(store, cfg, monkeypatch):
    import threading
    order, lock = [], threading.Lock()
    good = FakeClaude()

    def tracked(args, stdin, timeout):
        if "-p" in args:
            with lock:
                order.append(("start", stdin[:40]))
            out = good(args, stdin, timeout)
            with lock:
                order.append(("end", stdin[:40]))
            return out
        return good(args, stdin, timeout)

    monkeypatch.setattr(ideate, "_invoke", tracked)
    monkeypatch.setattr(ideate, "find_claude", lambda cfg: "claude")
    cfg.raw["cards"]["per_call"] = 1
    seed(store, cfg)
    ideate.make_cards(cfg, store)
    assert order[0][0] == "start" and order[1][0] == "end"   # batch 1 finished alone


def test_not_logged_in_is_a_clear_error(store, cfg, monkeypatch):
    monkeypatch.setattr(ideate, "_invoke", FakeClaude(logged_in=False))
    monkeypatch.setattr(ideate, "find_claude", lambda cfg: "claude")
    with pytest.raises(SystemExit, match="/login"):
        ideate.make_cards(cfg, store)


def test_no_tools_and_schema_are_passed(store, cfg, fake):
    seed(store, cfg)
    ideate.make_cards(cfg, store, limit=1)
    args = next(a for a, _ in fake.calls if "-p" in a)
    assert args[args.index("--tools") + 1] == ""
    schema = json.loads(args[args.index("--json-schema") + 1])
    assert "$defs" not in json.dumps(schema) and "$ref" not in json.dumps(schema)
    assert schema["additionalProperties"] is False


def _satisfiable(schema, path="$"):
    """Every required field is a defined property, all the way down."""
    if isinstance(schema, dict):
        props = schema.get("properties", {})
        for name in schema.get("required", []):
            assert name in props, f"{path}: requires {name!r} but does not define it"
        for name, sub in props.items():
            _satisfiable(sub, f"{path}.{name}")
        if "items" in schema:
            _satisfiable(schema["items"], f"{path}[]")


@pytest.mark.parametrize("model", [ideate.CardBatch])
def test_schemas_are_satisfiable(model):
    schema = ideate._inline_schema(model)
    _satisfiable(schema)
    assert "title" not in schema                      # the display label is gone...


def test_a_field_named_title_survives():
    from pydantic import BaseModel

    class Titled(BaseModel):
        title: str
        body: str

    schema = ideate._inline_schema(Titled)
    assert "title" in schema["properties"] and "title" in schema["required"]   # ...the field is not


def test_chinese_language_rule_reaches_the_prompt(store, cfg, fake):
    cfg.raw["cards"]["language"] = "zh-CN"
    seed(store, cfg)
    ideate.make_cards(cfg, store, limit=1)
    args = next(a for a, _ in fake.calls if "-p" in a)
    assert "简体中文" in args[args.index("--system-prompt") + 1]


def test_finds_the_desktop_apps_packaged_copy(tmp_path, monkeypatch, cfg):
    # A normal terminal sees the MSIX package folder, not the redirected APPDATA.
    pkg = tmp_path / "Local" / "Packages" / "Claude_abc123" / "LocalCache" / "Roaming"
    for ver in ("2.1.9", "2.1.280"):
        exe = pkg / "Claude" / "claude-code" / ver / "claude.exe"
        exe.parent.mkdir(parents=True)
        exe.write_bytes(b"")
    monkeypatch.setenv("LOCALAPPDATA", str(tmp_path / "Local"))
    monkeypatch.setenv("APPDATA", str(tmp_path / "Roaming-empty"))
    monkeypatch.setattr(ideate.shutil, "which", lambda name: None)
    monkeypatch.setattr(ideate.Path, "home", lambda: tmp_path)       # no native install
    assert ideate.find_claude(cfg).endswith("2.1.280" + __import__("os").sep + "claude.exe")


def test_finds_the_newer_layout_with_a_build_hash_folder(tmp_path, monkeypatch, cfg):
    # Since October 2026: claude-code/<version>/<build hash>/claude.exe
    root = tmp_path / "Roaming" / "Claude" / "claude-code"
    for ver, build in (("2.1.286", "635c1867224a"), ("2.1.295", "d2e29494ec83")):
        exe = root / ver / build / "claude.exe"
        exe.parent.mkdir(parents=True)
        exe.write_bytes(b"")
    monkeypatch.setenv("APPDATA", str(tmp_path / "Roaming"))
    monkeypatch.setenv("LOCALAPPDATA", str(tmp_path / "Local-empty"))
    monkeypatch.setattr(ideate.shutil, "which", lambda name: None)
    monkeypatch.setattr(ideate.Path, "home", lambda: tmp_path)       # no native install
    found = ideate.find_claude(cfg)
    assert "2.1.295" in found and found.endswith("claude.exe")


def test_finds_the_native_installers_copy(tmp_path, monkeypatch, cfg):
    # The native installer puts claude in ~/.local/bin without adding it to PATH.
    exe = tmp_path / ".local" / "bin" / "claude.exe"
    exe.parent.mkdir(parents=True)
    exe.write_bytes(b"")
    monkeypatch.setattr(ideate.Path, "home", lambda: tmp_path)
    monkeypatch.setattr(ideate.shutil, "which", lambda name: None)
    assert ideate.find_claude(cfg) == str(exe)


def test_api_key_is_withheld(monkeypatch):
    monkeypatch.setenv("ANTHROPIC_API_KEY", "sk-ant-test")
    monkeypatch.setenv("CLAUDECODE", "1")
    env = ideate._child_env()
    assert "ANTHROPIC_API_KEY" not in env and "CLAUDECODE" not in env


def test_card_penalties_reach_the_score(store, cfg, monkeypatch):
    seed(store, cfg)
    thin = store.get("gh:b/db")["id"]
    f = FakeClaude(shallow={thin})
    monkeypatch.setattr(ideate, "_invoke", f)
    monkeypatch.setattr(ideate, "find_claude", lambda cfg: "claude")
    ideate.make_cards(cfg, store, limit=6)
    rank.rank_all(store, cfg)
    pens = json.loads(store.get("gh:b/db")["breakdown"])["penalties"]
    assert pens["low_substance"] == -2.0 and pens["shallow"] == -0.8
    ok = json.loads(store.get("gh:a/infer")["breakdown"])["penalties"]
    assert "low_substance" not in ok and "shallow" not in ok


EXPIRED = json.dumps({"is_error": True, "result":
                      "Failed to authenticate: OAuth session expired and could not be refreshed"})


def _expired(calls):
    def invoke(args, stdin, timeout):
        if args[1:3] == ["auth", "status"]:          # stored credentials still look fine
            return json.dumps({"loggedIn": True, "authMethod": "claude.ai"})
        calls.append(args)
        return EXPIRED
    return invoke


def test_an_expired_session_stops_the_card_pass_at_once(store, cfg, monkeypatch):
    calls = []
    monkeypatch.setattr(ideate, "_invoke", _expired(calls))
    monkeypatch.setattr(ideate, "find_claude", lambda cfg: "claude")
    monkeypatch.setattr(ideate, "_sleep", lambda s: pytest.fail("must not wait out a login error"))
    cfg.raw["cards"]["per_call"] = 1
    seed(store, cfg)
    with pytest.raises(ideate.ClaudeLoginError, match="/login"):
        ideate.make_cards(cfg, store)
    assert len(calls) == 1                          # first batch only, no retries


def test_an_expired_session_stops_translation(store, cfg, monkeypatch):
    from radar import translate
    calls = []
    monkeypatch.setattr(ideate, "_invoke", _expired(calls))
    monkeypatch.setattr(ideate, "find_claude", lambda cfg: "claude")
    cfg.raw["translate"]["per_call"] = 1
    with pytest.raises(ideate.ClaudeLoginError):
        translate.translate_missing(cfg, store, texts=["a", "b", "c"])
    assert len(calls) == 1


def test_live_check_sees_what_auth_status_cannot(cfg, monkeypatch):
    monkeypatch.setattr(ideate, "find_claude", lambda cfg: "claude")
    monkeypatch.setattr(ideate, "_invoke", _expired([]))
    ok, msg = ideate.live_check(cfg)
    assert not ok and "session expired" in msg
    monkeypatch.setattr(ideate, "_invoke", lambda a, s, t: json.dumps({"is_error": False, "result": "ok"}))
    assert ideate.live_check(cfg) == (True, "answered")


# -- an item the model declines to read ----------------------------------------
def test_a_declined_item_costs_only_itself_and_is_not_retried(store, cfg, monkeypatch):
    good = FakeClaude()
    asked, victim = [], []

    def picky(args, stdin, timeout):
        if "-p" in args:
            titles = re.findall(r"TITLE: (.+)", stdin)
            asked.append(titles)
            victim[:] = victim or titles[:1]             # whatever is read first
            if victim[0] in titles:
                return json.dumps({"is_error": True, "result":
                                   "API Error: Fable's safeguards flagged this message "
                                   "(https://www.anthropic.com/legal/aup)."})
        return good(args, stdin, timeout)

    monkeypatch.setattr(ideate, "_invoke", picky)
    monkeypatch.setattr(ideate, "find_claude", lambda cfg: "claude")
    seed(store, cfg)
    assert ideate.make_cards(cfg, store) == 2            # the other two are carded
    row = next(r for r in store.items() if r["title"] == victim[0])
    declined = json.loads(row["card"])
    assert declined["declined"] is True and "what_it_is" not in declined
    assert rank.card_penalties(row) == {}

    asked.clear()
    ideate.make_cards(cfg, store)
    assert not any(victim[0] in titles for titles in asked)


def test_an_ordinary_failure_is_retried_next_run(store, cfg, monkeypatch):
    def broken(args, stdin, timeout):
        if args[1:3] == ["auth", "status"]:
            return json.dumps({"loggedIn": True})
        return json.dumps({"is_error": True, "result": "boom"})

    monkeypatch.setattr(ideate, "_invoke", broken)
    monkeypatch.setattr(ideate, "find_claude", lambda cfg: "claude")
    seed(store, cfg)
    assert ideate.make_cards(cfg, store) == 0
    assert not [r for r in store.items() if r["card"]]
