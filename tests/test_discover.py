"""`radar discover`: more projects like a seed, with fake GitHub and Claude."""
import json
import re
from datetime import timedelta

import pytest

from radar import discover as dv
from radar import ideate, rank, report
from radar.models import now
from tests.conftest import repo
from tests.test_report import seed as seed_corpus


def gh_repo(name, desc="", stars=100, topics=(), **kw):
    return {"full_name": name, "html_url": f"https://github.com/{name}", "description": desc,
            "stargazers_count": stars, "topics": list(topics), **kw}


SEED = gh_repo("me/kev", "Small decision models with calibrated probabilities", 900,
               ["decision-model", "llm", "python"])
RELATIVE = gh_repo("x/jiwo", "Small decision models for latency critical scenarios", 320,
                   ["decision-model"])
BIG = gh_repo("big/agent", "The agent framework everyone stars", 400_000)


class FakeHttp:
    """Routes by path; search routes by the `q` parameter."""

    def __init__(self, routes, stargazers=True):
        self.routes, self.calls, self.stargazers = routes, [], stargazers

    def gh(self, path, **kw):
        params = kw.get("params") or {}
        self.calls.append((path, params.get("q")))
        if path.endswith("/stargazers") and not self.stargazers:
            return None                                   # the endpoint 404s for this token
        if path == "/search/repositories":
            return self.routes.get(("search", params["q"]))
        return self.routes.get(path)


def routes(extra=None):
    fans = [{"login": f"fan{i}"} for i in range(20)]
    r = {
        "/repos/me/kev": SEED,
        "/repos/me/kev/stargazers": fans,
        "/repos/me/kev/readme": None,
        ("search", "topic:decision-model stars:>2"): {"total_count": 40, "items": [SEED, RELATIVE]},
    }
    for i in range(20):
        # Everyone starred the big repo; five also starred the relative,
        # two an unrelated small one.
        r[f"/users/fan{i}/starred"] = ([BIG] + [RELATIVE] * (i < 5)
                                       + [gh_repo("y/noise", "A todo app", 50)] * (i < 2))
    r.update(extra or {})
    return r


class FakeClaude:
    def __init__(self, reject=()):
        self.reject, self.prompts = set(reject), []

    def __call__(self, args, stdin, timeout):
        if args[1:3] == ["auth", "status"]:
            return json.dumps({"loggedIn": True})
        self.prompts.append(stdin)
        schema = json.loads(args[args.index("--json-schema") + 1])
        if "queries" in schema["properties"]:
            out = {"kind": "Small models that answer typed questions with probabilities.",
                   "queries": ["decision model calibrated", "small llm classifier"]}
        else:
            out = {"verdicts": [
                {"id": i, "same_kind": title not in self.reject,
                 "relation": "" if title in self.reject else f"Also a decision model: {title}."}
                for i, title in re.findall(r"CANDIDATE ID: (c\d+)\n  (\S+)", stdin)]}
        return json.dumps({"is_error": False, "structured_output": out})


@pytest.fixture
def fake(monkeypatch):
    f = FakeClaude()
    monkeypatch.setattr(ideate, "_invoke", f)
    monkeypatch.setattr(ideate, "find_claude", lambda cfg: "claude")
    return f


def titles(found):
    return [c.title for c in found]


def test_a_seed_can_be_a_name_a_url_a_key_or_an_item(store, cfg):
    http = FakeHttp(routes())
    assert dv.add_seed(store, http, "me/kev")["key"] == "gh:me/kev"
    assert dv.add_seed(store, http, "https://github.com/me/kev")["key"] == "gh:me/kev"
    assert len(dv.seeds(store)) == 1
    seed_corpus(store, cfg)
    assert dv.add_seed(store, http, "gh:a/infer")["title"] == "a/infer"
    with pytest.raises(ValueError):
        dv.add_seed(store, http, "nobody/nothing")
    assert dv.remove_seed(store, "me/kev") and [s["title"] for s in dv.seeds(store)] == ["a/infer"]


def test_tags_and_costars_agree_on_the_relative(store, cfg):
    http = FakeHttp(routes())
    found = dv.find(cfg, store, http, dv.add_seed(store, http, "me/kev"), llm=False)
    assert titles(found)[0] == "x/jiwo" and "me/kev" not in titles(found)
    kinds = {r["kind"] for r in found[0].reasons}
    assert kinds == {"costar", "topic"}
    costar = next(r for r in found[0].reasons if r["kind"] == "costar")
    assert (costar["n"], costar["of"], costar["via"]) == (5, 20, "stargazers")
    # Two fans in common is background noise, and "llm" is not a tag worth searching.
    assert "y/noise" not in titles(found)
    assert ("/search/repositories", "topic:llm stars:>2") not in http.calls


def test_a_repo_everyone_stars_ranks_below_a_specific_one(store, cfg):
    http = FakeHttp(routes())
    found = dv.find(cfg, store, http, dv.add_seed(store, http, "me/kev"), llm=False)
    assert titles(found).index("x/jiwo") < titles(found).index("big/agent")


def test_forks_stand_in_when_stargazers_are_not_served(store, cfg):
    forks = [{"owner": {"login": f"fan{i}"}} for i in range(20)]
    http = FakeHttp(routes({"/repos/me/kev/forks": forks}), stargazers=False)
    found = dv.find(cfg, store, http, dv.add_seed(store, http, "me/kev"), llm=False)
    costar = next(r for r in found[0].reasons if r["kind"] == "costar")
    assert costar["via"] == "forks" and costar["n"] == 5


def test_a_tag_on_thousands_of_repos_finds_nothing(store, cfg):
    common = {"total_count": 90_000, "items": [gh_repo("z/any", "Anything", 9)]}
    http = FakeHttp(routes({("search", "topic:decision-model stars:>2"): common}))
    found = dv.find(cfg, store, http, dv.add_seed(store, http, "me/kev"), llm=False)
    assert "z/any" not in titles(found)


def test_look_alikes_already_in_radar_are_found(store, cfg):
    with store.tx():
        store.upsert(repo("q/decider", "Small decision models with calibrated probabilities "
                                       "for routing", stars=40))
        store.upsert(repo("q/db", "A columnar database engine"))
    http = FakeHttp(routes())
    found = dv.find(cfg, store, http, dv.add_seed(store, http, "me/kev"), llm=False)
    hit = next(c for c in found if c.title == "q/decider")
    assert {"kind": "corpus"} in hit.reasons and "q/db" not in titles(found)


def test_claude_writes_searches_and_keeps_only_relatives(store, cfg, fake):
    fake.reject = {"big/agent"}
    found_by_search = gh_repo("s/calib", "Calibrated decision model server", 12)
    http = FakeHttp(routes({
        ("search", "decision model calibrated stars:>2"): {"items": [found_by_search]}}))
    found = dv.find(cfg, store, http, dv.add_seed(store, http, "me/kev"))
    assert set(titles(found)) == {"x/jiwo", "s/calib"}
    assert found[0].relation.startswith("Also a decision model")
    stored = dv.seeds(store)[0]
    assert stored["kind"].startswith("Small models") and len(stored["queries"]) == 2
    assert {h["title"] for h in stored["hits"]} == {"x/jiwo", "s/calib"}
    assert "SEED: me/kev" in fake.prompts[-1] and "Write in English" in dv.JUDGE_SYSTEM


def test_a_judged_pass_removes_what_an_unjudged_one_let_through(store, cfg, fake):
    http = FakeHttp(routes())
    seed = dv.add_seed(store, http, "me/kev")
    dv.find(cfg, store, http, seed, llm=False)
    assert "big/agent" in {h["title"] for h in dv.seeds(store)[0]["hits"]}
    fake.reject = {"big/agent"}
    dv.find(cfg, store, http, dv.seeds(store)[0])
    assert {h["title"] for h in dv.seeds(store)[0]["hits"]} == {"x/jiwo"}


def test_seeds_are_rechecked_only_when_due(store, cfg):
    http = FakeHttp(routes())
    dv.add_seed(store, http, "me/kev")
    assert dv.check_due(cfg, store, http, llm=False) == {"me/kev": 2}
    assert dv.check_due(cfg, store, http, llm=False) == {}
    store.conn.execute("UPDATE seeds SET checked_at = ?",
                       ((now() - timedelta(days=8)).isoformat(),))
    assert list(dv.check_due(cfg, store, http, llm=False)) == ["me/kev"]


def test_saved_items_become_seeds(store, cfg):
    seed_corpus(store, cfg)
    store.set_status("gh:a/infer", "saved")
    http = FakeHttp({"/repos/a/infer": gh_repo("a/infer", "LLM inference server", 5000)})
    dv.check_due(cfg, store, http, llm=False)
    assert [s["key"] for s in dv.seeds(store)] == ["gh:a/infer"]


def test_the_page_lists_each_seed_with_its_evidence(store, cfg):
    seed_corpus(store, cfg)
    page = report.build(cfg, store, run_id="r1")[0].read_text(encoding="utf-8")
    assert 'id="view-discover"' not in page and 'data-cmd="discover"' in page
    http = FakeHttp(routes())
    dv.find(cfg, store, http, dv.add_seed(store, http, "me/kev"), llm=False)
    page = report.build(cfg, store, run_id="r1")[0].read_text(encoding="utf-8")
    view = page[page.index('id="view-discover"'):]
    assert 'href="https://github.com/x/jiwo"' in view
    assert "5 of kev&#39;s 20 latest stargazers also starred it" in view
    assert "shares the tag decision-model" in view and 'data-go="discover"' in page
