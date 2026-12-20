"""radar.http: the shared GitHub search budget."""
import requests

from radar import http as h


class Session:
    """Answers from a queue; records what was asked."""

    def __init__(self, answers):
        self.answers, self.urls = list(answers), []
        self.headers = {}

    def mount(self, *a):
        pass

    def get(self, url, headers=None, timeout=None):
        self.urls.append(url)
        status, body, hdrs = self.answers.pop(0)
        resp = requests.Response()
        resp.status_code, resp._content, resp.url = status, body.encode(), url
        resp.headers.update(hdrs)
        return resp


def make(tmp_path, monkeypatch, answers):
    slept = []
    monkeypatch.setattr(h, "_sleep", slept.append)
    client = h.Http(tmp_path, ttl=0)
    client.session = Session(answers)
    return client, slept


SEARCH = h.GITHUB_API + "/search/repositories"


def test_searches_share_one_paced_budget(tmp_path, monkeypatch):
    client, slept = make(tmp_path, monkeypatch, [(200, "{}", {})] * 3)
    for q in ("a", "b", "c"):
        assert client.get(SEARCH, params={"q": q}) is not None
    assert len(slept) == 2 and all(1.5 < s <= h.SEARCH_INTERVAL for s in slept)


def test_other_github_calls_are_not_paced(tmp_path, monkeypatch):
    client, slept = make(tmp_path, monkeypatch, [(200, "{}", {})] * 3)
    for name in ("a", "b", "c"):
        client.get(h.GITHUB_API + f"/repos/x/{name}")
    assert slept == []


def test_a_used_up_search_quota_is_waited_out_once(tmp_path, monkeypatch):
    limited = (403, '{"message": "API rate limit exceeded for user ID 1."}', {})
    client, slept = make(tmp_path, monkeypatch, [limited, (200, '{"items": []}', {})])
    resp = client.get(SEARCH, params={"q": "topic:mlx"})
    assert resp is not None and resp.json() == {"items": []}
    assert len(client.session.urls) == 2 and any(5 <= s <= 70 for s in slept)


def test_a_second_refusal_gives_up(tmp_path, monkeypatch):
    limited = (403, '{"message": "API rate limit exceeded"}', {})
    client, _ = make(tmp_path, monkeypatch, [limited, limited])
    assert client.get(SEARCH, params={"q": "x"}) is None
    assert len(client.session.urls) == 2


def test_a_plain_403_is_not_retried(tmp_path, monkeypatch):
    client, slept = make(tmp_path, monkeypatch, [(403, '{"message": "Forbidden"}', {})])
    assert client.get(SEARCH, params={"q": "x"}) is None and slept == []
