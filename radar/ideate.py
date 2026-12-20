"""Signal cards, and the Claude Code CLI plumbing radar uses.

The card pass (batched, parallel) reads the top items and writes a "signal
card" for each -- what it actually is, how much real engineering is in it, and
where its unsolved edges are. It is the last-resort noise filter: regexes
can't tell a serious project from a well-marketed empty one, and the model
can. Cards feed back into ranking as penalties (radar/rank.py).

Everything shells out to `claude -p` (Claude Code's headless mode) and uses
the Claude login you already have. No API key is read or needed; if one is set in
the environment it is deliberately withheld from the child process, so a run
can never be billed to an API account by accident.
"""
from __future__ import annotations

import copy
import glob
import json
import logging
import os
import shutil
import subprocess
import time
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta
from pathlib import Path

from pydantic import BaseModel, Field, ValidationError

from radar import diversify
from radar.config import Config
from radar.models import UTC, now
from radar.rank import explain
from radar.store import Store

log = logging.getLogger("radar.ideate")


# -- schemas -----------------------------------------------------------------
class SignalCard(BaseModel):
    what_it_is: str = Field(description="One or two plain sentences. No marketing language.")
    technical_depth: int = Field(ge=1, le=5, description="1=trivial/wrapper, 5=genuinely hard systems work")
    depth_reason: str = Field(description="Why that number. Cite something concrete.")
    frontier: str = Field(description="What is still unproven, missing, or obviously weak here.")
    low_substance: bool = Field(description="True if this is content marketing, a tutorial, a list, or an empty launch post.")


class KeyedCard(SignalCard):
    id: str = Field(description="The ITEM ID exactly as given.")


class CardBatch(BaseModel):
    cards: list[KeyedCard]


CARD_SYSTEM = """You are triaging signal for a senior software engineer who is \
becoming an independent developer, building AI products on their own.

Judge substance, not popularity. A repo with 20k stars can be hollow; a paper \
with no code can be the most valuable thing on the page. Set low_substance=true \
for tutorials, awesome-lists, prompt collections, course material, and launch \
posts with nothing behind them -- regardless of how much traction they have. A \
small, focused product that real people use is NOT low substance even when its \
engineering is simple: say so in technical_depth instead.

You will get several items. Return exactly one card per item, carrying its ITEM ID \
unchanged. Judge each item on its own; do not let one item's card borrow detail \
from another.

Be concrete and terse. Never pad. If you don't know something, say so rather \
than inventing detail. Work only from the text provided; you have no tools."""

LANGUAGE_RULE = {
    "zh-CN": ("\n\nWrite every prose field in Simplified Chinese (简体中文). Keep "
              "project names, repository names, paper titles, URLs, code identifiers "
              "and standard technical terms (API names, file formats) in their "
              "original form."),
}


# -- the Claude Code CLI -------------------------------------------------------
class ClaudeCodeError(RuntimeError):
    pass


class ClaudeLoginError(ClaudeCodeError):
    """Signed out or the session expired: every further call fails the same
    way, so callers stop instead of working through their batches."""


# `claude auth status` still says loggedIn when the session has expired; only
# a real call finds out, and it answers with one of these.
LOGIN_MARKERS = ("not logged in", "session expired", "failed to authenticate")


def _is_login_error(msg: str) -> bool:
    low = msg.lower()
    return any(m in low for m in LOGIN_MARKERS)


def find_claude(cfg: Config) -> str | None:
    """Locate the `claude` executable.

    Order: `claude.claude_path` in config, `RADAR_CLAUDE`, PATH, the native
    installer's ~/.local/bin (which it does not always put on PATH), then the
    copy the Claude desktop app bundles on Windows (newest version wins).
    """
    for cand in (cfg.get("claude.claude_path"), os.environ.get("RADAR_CLAUDE")):
        if cand and Path(cand).exists():
            return str(cand)
    on_path = shutil.which("claude")
    if on_path:
        return on_path
    for name in ("claude.exe", "claude"):
        native = Path.home() / ".local" / "bin" / name
        if native.is_file():
            return str(native)
    bundled = bundled_claude_paths()
    if bundled:
        return max(bundled, key=lambda pv: pv[1])[0]
    return None


def _version(name: str) -> tuple:
    return tuple(int(p) if p.isdigit() else 0 for p in name.split("."))


def bundled_claude_paths() -> list[tuple[str, tuple]]:
    """Copies of claude.exe that ship with the Claude desktop app on Windows,
    each with its version.

    The Store/MSIX build redirects the app's %APPDATA% into its package
    folder. Only the app's own processes see the redirected path; a normal
    terminal must look inside LocalAppData\\Packages\\Claude_*\\LocalCache.
    Both places are searched so radar works from either.

    Two layouts exist: claude-code/<version>/claude.exe, and since October
    2026 claude-code/<version>/<build hash>/claude.exe. The version is always
    the folder directly under claude-code.
    """
    roots = []
    if os.environ.get("APPDATA"):
        roots.append(os.path.join(os.environ["APPDATA"], "Claude", "claude-code"))
    if os.environ.get("LOCALAPPDATA"):
        roots += glob.glob(os.path.join(os.environ["LOCALAPPDATA"], "Packages", "Claude_*",
                                        "LocalCache", "Roaming", "Claude", "claude-code"))
    found = []
    for root in roots:
        for pattern in (("*", "claude.exe"), ("*", "*", "claude.exe")):
            for p in glob.glob(os.path.join(root, *pattern)):
                if os.path.isfile(p):
                    version = Path(p).relative_to(root).parts[0]
                    found.append((p, _version(version)))
    return found


def _child_env() -> dict:
    env = dict(os.environ)
    # Never let a stray key turn a subscription run into a billed API run.
    for var in ("ANTHROPIC_API_KEY", "ANTHROPIC_AUTH_TOKEN"):
        env.pop(var, None)
    # Lets radar itself be launched from inside a Claude Code session.
    env.pop("CLAUDECODE", None)
    return env


def _invoke(args: list[str], stdin: str, timeout: float) -> str:
    """Run the CLI and return stdout. Split out so tests can replace it."""
    proc = subprocess.run(
        args, input=stdin, capture_output=True, text=True, encoding="utf-8",
        errors="replace", timeout=timeout, env=_child_env(),
    )
    if proc.returncode != 0 and not proc.stdout.strip():
        raise ClaudeCodeError(f"claude exited {proc.returncode}: {proc.stderr.strip()[:400]}")
    return proc.stdout


def live_check(cfg: Config) -> tuple[bool, str]:
    """One minimal real call, the only way to see an expired session.
    Costs a few tokens of the Claude plan, so `radar doctor` makes it only
    with --live."""
    exe = find_claude(cfg)
    if not exe:
        return False, "Claude Code not found"
    args = [exe, "-p", "--output-format", "json", "--tools", "",
            "--strict-mcp-config", "--no-session-persistence"]
    try:
        raw = json.loads(_invoke(args, "Reply with the single word: ok", 120))
    except (ValueError, subprocess.TimeoutExpired, ClaudeCodeError) as exc:
        return False, str(exc)[:200]
    if raw.get("is_error"):
        return False, str(raw.get("result") or "unknown error")[:200]
    return True, "answered"


def auth_status(cfg: Config) -> dict:
    """`claude auth status` as a dict, plus the executable path. Free to call."""
    exe = find_claude(cfg)
    if not exe:
        return {"found": False}
    try:
        out = _invoke([exe, "auth", "status"], "", timeout=60)
        data = json.loads(out)
    except (ClaudeCodeError, ValueError, subprocess.TimeoutExpired, OSError) as exc:
        return {"found": True, "path": exe, "loggedIn": False, "error": str(exc)}
    return {"found": True, "path": exe, **data}


def require_login(cfg: Config) -> str:
    """The executable path, or a SystemExit explaining how to get there."""
    st = auth_status(cfg)
    if not st.get("found"):
        raise SystemExit(
            "Claude Code not found. Install it (https://claude.com/claude-code), or set\n"
            "  claude.claude_path in config.toml to the claude executable.")
    if not st.get("loggedIn"):
        raise SystemExit(
            f"Claude Code is not logged in ({st['path']}).\n"
            "  Run `claude` in a terminal and use /login once, then retry.")
    return st["path"]


def _inline_schema(model: type[BaseModel]) -> dict:
    """JSON schema with $refs resolved and extra keys forbidden.

    Kept self-contained so it doesn't depend on how the CLI resolves $defs.
    """
    schema = model.model_json_schema()
    defs = schema.pop("$defs", {})

    def walk(node):
        if isinstance(node, dict):
            if "$ref" in node:
                return walk(copy.deepcopy(defs[node["$ref"].split("/")[-1]]))
            out = {}
            for k, v in node.items():
                if k == "properties" and isinstance(v, dict):
                    # Field names, not schema keywords: a field may be called
                    # "title". Stripping it here once produced a schema that
                    # required `title` while forbidding it, and every answer
                    # was rejected.
                    out[k] = {name: walk(sub) for name, sub in v.items()}
                elif k == "title" and isinstance(v, str):
                    continue          # pydantic's display label, not a field
                else:
                    out[k] = walk(v)
            if out.get("type") == "object":
                out["additionalProperties"] = False
            return out
        if isinstance(node, list):
            return [walk(v) for v in node]
        return node

    return walk(schema)


def run_claude(cfg: Config, exe: str, system: str, prompt: str,
               model: type[BaseModel], *, tools: tuple[str, ...] = (),
               effort: str | None = None, timeout: float | None = None) -> BaseModel:
    """One headless call with a structured answer, validated. Retries once.

    `tools` is the complete set Claude Code may use, all pre-approved (in
    print mode anything unapproved is refused). Empty means no tools at all:
    the card pass works only from the text it is given.
    """
    args = [
        exe, "-p", "--output-format", "json",
        "--tools", ",".join(tools), "--strict-mcp-config", "--no-session-persistence",
        "--system-prompt", system,
        "--json-schema", json.dumps(_inline_schema(model)),
    ]
    if tools:
        args += ["--allowedTools", *tools]
    if cfg.get("claude.model"):
        args += ["--model", str(cfg.get("claude.model"))]
    effort = effort or cfg.get("cards.effort")
    if effort:
        args += ["--effort", str(effort)]
    timeout = float(timeout or cfg.get("claude.timeout_seconds", 1200))

    last: Exception | None = None
    waits = list(TRANSIENT_WAITS)
    attempt = 0
    while attempt < 2:
        try:
            raw = json.loads(_invoke(args, prompt, timeout))
        except (ValueError, subprocess.TimeoutExpired) as exc:
            last = exc
            attempt += 1
            continue
        if raw.get("is_error"):
            msg = str(raw.get("result") or raw.get("terminal_reason") or "unknown error")
            if _is_login_error(msg):
                raise ClaudeLoginError(f"{msg} -- run `claude`, then /login")
            last = ClaudeCodeError(msg)
            if _is_transient(msg) and waits:
                # Waiting does not use up a real attempt: these clear on their own.
                wait = waits.pop(0)
                log.warning("transient Claude Code error, retrying in %ss: %s", wait, msg[:160])
                _sleep(wait)
                continue
            attempt += 1
            continue
        attempt += 1
        payload = raw.get("structured_output")
        if payload is None:
            payload = _json_from_text(raw.get("result") or "")
        if payload is None:
            # No answer at all. The model usually says why in plain text; that
            # explanation is the only useful diagnostic, so carry it through.
            said = " ".join(str(raw.get("result") or "").split())[:400]
            last = ClaudeCodeError(f"no structured answer. Claude Code said: {said}")
            log.warning("attempt %d: %s", attempt, last)
            continue
        try:
            return model.model_validate(payload)
        except ValidationError as exc:
            last = exc
            log.warning("attempt %d: answer did not match the schema: %s", attempt,
                        str(exc)[:300])
    raise ClaudeCodeError(f"no valid answer after 2 attempts: {last}")


# Errors that clear on their own: several Claude Code processes refreshing the
# same login token at once (the first run after the token expires), or load.
TRANSIENT_MARKERS = ("refresh oauth token", "refreshing it", "overloaded",
                     "rate limit", "temporarily unavailable")
TRANSIENT_WAITS = (20, 60)       # seconds before the 1st and 2nd extra try
_sleep = time.sleep              # replaced in tests


# A refusal on content grounds. Retrying next run would only be refused again.
DECLINE_MARKERS = ("safeguards flagged", "usage policy", "legal/aup")
DECLINED = "declined"            # stands in for a card the model would not write


def _is_declined(msg: str) -> bool:
    low = msg.lower()
    return any(m in low for m in DECLINE_MARKERS)


def _is_transient(msg: str) -> bool:
    low = msg.lower()
    return any(m in low for m in TRANSIENT_MARKERS)


def _json_from_text(text: str):
    text = text.strip()
    if text.startswith("```"):
        text = text.split("\n", 1)[-1].rsplit("```", 1)[0]
    try:
        return json.loads(text)
    except ValueError:
        return None


def _language_rule(cfg: Config) -> str:
    return LANGUAGE_RULE.get(str(cfg.get("cards.language", "en")), "")


# -- signal cards -------------------------------------------------------------
def _item_context(store: Store, row) -> str:
    item = store.to_item(row)
    breakdown = json.loads(row["breakdown"] or "{}")
    lines = [
        f"ITEM ID: {row['id']}",
        f"URL: {item.url}",
        f"TITLE: {item.title}",
        f"SOURCES: {', '.join(sorted(item.sources))}",
        f"LANGUAGE: {item.lang or 'n/a'}",
        f"TOPICS: {', '.join(item.topics) or 'n/a'}",
        f"METRICS: {json.dumps(item.metrics, default=str)}",
        f"WHY IT SURFACED: {explain(breakdown)}",
    ]
    if item.evidence:
        lines.append("EVIDENCE:\n  - " + "\n  - ".join(item.evidence[:6]))
    if item.summary:
        lines.append(f"DESCRIPTION:\n{item.summary}")
    if item.readme:
        lines.append(f"README (truncated):\n{item.readme}")
    return "\n".join(lines)


def card_is_fresh(card_json: str | None, ttl_days: float) -> bool:
    """A stored card counts until it is older than `cards.ttl_days`."""
    if not card_json:
        return False
    try:
        stamp = json.loads(card_json).get("carded_at")
        when = datetime.fromisoformat(stamp).astimezone(UTC) if stamp else None
    except (ValueError, TypeError, AttributeError):
        return False
    # Cards written before the timestamp existed are treated as expired.
    return bool(when) and now() - when < timedelta(days=ttl_days)


def make_cards(cfg: Config, store: Store, limit: int | None = None) -> int:
    """Card the top items. Skips items whose card is still fresh."""
    exe = require_login(cfg)
    limit = limit or int(cfg.get("cards.count", 18))
    ttl = float(cfg.get("cards.ttl_days", 60))
    # Diversify before spending usage: carding five near-identical inference
    # engines wastes calls and makes pass B synthesize from a narrow board.
    pool = [r for r in store.items(limit=limit * 4) if not card_is_fresh(r["card"], ttl)]
    rows = diversify.diversified(store, pool, cfg, limit)
    if not rows:
        log.info("every top item already has a fresh card")
        return 0

    per_call = max(1, int(cfg.get("cards.per_call", 6)))
    batches = [rows[i:i + per_call] for i in range(0, len(rows), per_call)]
    system = CARD_SYSTEM + _language_rule(cfg)

    def one(batch) -> list[tuple[list, object]]:
        prompt = (f"Triage these {len(batch)} items.\n\n"
                  + "\n\n---\n\n".join(_item_context(store, r) for r in batch))
        try:
            return [(batch, run_claude(cfg, exe, system, prompt, CardBatch))]
        except ClaudeLoginError:
            raise
        except ClaudeCodeError as exc:
            # One item the model declines to read (a jailbreak kit in the AI
            # security lane) fails the whole call. Split until it is alone, so
            # it costs nothing but itself, then remember it: an item with no
            # card is retried every run.
            if len(batch) > 1:
                log.warning("card batch of %d failed, splitting: %s", len(batch), str(exc)[:160])
                mid = len(batch) // 2
                return one(batch[:mid]) + one(batch[mid:])
            log.warning("no card for %s: %s", batch[0]["title"][:60], str(exc)[:200])
            return [(batch, _is_declined(str(exc)) and DECLINED)]

    made = 0
    stamp = now().isoformat()
    workers = max(1, int(cfg.get("cards.max_workers", 3)))
    # The first batch runs alone. If the login token needs refreshing, one
    # process refreshes it; starting all batches at once made every process
    # race for the refresh and all of them fail.
    results = one(batches[0])
    with ThreadPoolExecutor(max_workers=workers) as pool_:
        for part in pool_.map(one, batches[1:]):
            results += part
    for batch, result in results:
        if result is DECLINED:
            store.set_card(batch[0]["id"], {"declined": True, "carded_at": stamp})
            continue
        if not result:
            continue
        wanted = {r["id"] for r in batch}
        for card in result.cards:
            if card.id not in wanted:
                log.warning("ignoring a card for an item not in the batch: %s", card.id)
                continue
            data = card.model_dump(exclude={"id"})
            data["carded_at"] = stamp
            store.set_card(card.id, data)
            made += 1
    log.info("wrote %d signal cards", made)
    return made
