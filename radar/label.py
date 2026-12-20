"""Labels: Claude's reading of what an item is about.

radar/themes.py files items by pattern, and a pattern finds a mention, not a
subject. A 3D modeling engine that ships an MCP server is filed under MCP; an
inference server that also does speech lands in voice; "LifeOS" becomes an
operating-system kernel. The patterns are fine for counting six thousand
items and wrong often enough to notice on the three hundred a reader sees.

So the items that reach the page get a second reading: one cheap call per
fifty items, asking for the main theme, up to two others, and whether AI is
the subject, the tool or absent. The answer is stored on the item and wins
over the patterns wherever it exists (themes.of_item, axis.of_item). Items
nobody labelled keep their pattern themes, and radar.trends ignores labels
altogether so that runs stay comparable with each other.
"""
from __future__ import annotations

import json
import logging
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta

from pydantic import BaseModel, Field

from radar import axis, themes
from radar.config import Config
from radar.ideate import ClaudeCodeError, ClaudeLoginError, require_login, run_claude
from radar.models import UTC, now
from radar.store import Store

log = logging.getLogger("radar.label")

# What each theme means, for the model. Keep these about the SUBJECT.
GLOSS = {
    "small-models": "a small or compact model is the point: tiny/small language, speech or "
                    "vision models (roughly 3B parameters or fewer), decision models, "
                    "distilling or training them, running them on a phone or laptop",
    "ai-security": "security OF AI systems: prompt injection, jailbreaks, red teaming, agent "
                   "and MCP security scanners, guardrails, alignment, interpretability",
    "computer-use": "agents that operate a computer, phone or browser through its interface",
    "voice-audio": "speech and audio are the subject: TTS, speech recognition, voice agents, "
                   "dictation, music generation",
    "ai-media": "generating or editing images, video or 3D with models",
    "agent-skills": "skills, plugins, rules and prompt packs that extend a coding agent",
    "coding-agents": "agents that write software, and tools built around them: harnesses, "
                     "terminals, usage meters, orchestration of coding agents",
    "mcp": "the Model Context Protocol itself is the subject: MCP servers whose point is "
           "connecting a service to agents, MCP clients, gateways and registries",
    "llm-inference": "running models: inference engines and servers, quantization, runtimes, "
                     "local LLM apps whose point is serving a model",
    "ai-agents": "general agent frameworks, memory layers, multi-agent systems and personal "
                 "assistants that fit no narrower AI theme",
    "ai-apps": "an end-user product that uses AI to do a job (notes, email, search, sales, "
               "writing) and fits no narrower AI theme",
    "ml-research": "machine learning research with no narrower theme: architectures, "
                   "training methods, benchmarks, evaluation",
    "self-hosted": "self-hosted or local-first software where that is the selling point",
    "compilers-pl": "compilers, interpreters, programming languages, type systems",
    "databases": "database engines, storage engines, query processing",
    "distributed": "distributed systems, consensus, queues, orchestration, sandboxes at scale",
    "concurrency": "concurrency primitives, async runtimes, schedulers",
    "os-kernel": "operating-system kernels, drivers, bootloaders",
    "embedded-hw": "embedded systems, firmware, electronics, FPGAs, radio",
    "virtualization": "virtual machines, hypervisors, containers",
    "gpu-hpc": "GPU programming and high-performance computing as the subject",
    "security": "security that is not about AI: cryptography, vulnerabilities, privacy tools, "
                "reverse engineering",
    "networking": "network protocols, proxies, VPNs, packet processing",
    "observability": "monitoring, tracing, logging, profiling of running systems",
    "emulation": "emulators and re-implementations of consoles, CPUs, old platforms",
    "version-control": "git and other version control tooling",
    "science-compute": "scientific and numerical computing, simulation, physics, biology, "
                       "formal mathematics",
    "robotics": "robots, embodied agents, drones, autonomous driving",
    "theory": "theoretical computer science and mathematics",
    "data-eng": "data pipelines, ETL, analytics, document parsing and conversion",
    "graphics-media": "graphics, rendering, 3D modeling, CAD, games, audio/video tooling "
                      "that is not model-generated",
    "ui-desktop": "desktop apps, GUI toolkits, terminals, window managers",
    "wasm": "WebAssembly is the subject",
    "web": "web frameworks, browsers, front-end tooling, web apps with no narrower theme",
    "devtools": "developer tools with no narrower theme: editors, build systems, CLIs, linters",
    "industry": "business and industry news, pricing, lawsuits, company announcements",
    "discussion": "an essay, opinion piece or thread: something to read, not a project",
}
assert set(GLOSS) == set(themes.ALL_THEMES), set(themes.ALL_THEMES) ^ set(GLOSS)


class Label(BaseModel):
    id: str = Field(description="The ITEM ID exactly as given.")
    primary: str = Field(description="The one theme id that says what the item IS, or 'other'.")
    also: list[str] = Field(description="Up to 2 more theme ids that are central to it. "
                                        "Usually empty.")
    axis: str = Field(description="ai-infra, ai-application or non-ai.")


class LabelBatch(BaseModel):
    labels: list[Label]


SYSTEM = """You file projects, papers and posts under themes for a technical feed.

File each item under the theme that says what it IS: its main subject. Not \
something it mentions, supports, is written in, or ships on the side. A 3D \
modeling engine that also exposes an MCP server is graphics-media, not mcp. An \
inference server that can also do speech is llm-inference, not voice-audio. A \
paper about agents that happens to say "small" is not small-models. When a \
narrow theme and a broad one both fit, choose the narrow one.

`also` is for a second or third theme that is equally central, which is rare. \
Leave it empty rather than listing everything an item touches.

Use `other` when no theme fits; do not force one.

`axis` says where AI sits. The question is who uses the thing:
- ai-infra: the item IS the AI plumbing. It runs, serves, trains, quantizes, \
routes or evaluates models, or it is scaffolding other AI software is built on: \
inference engines, model weights and training code, agent frameworks, harnesses \
and runtimes, vector stores, MCP gateways and registries, evaluation suites, and \
research papers about models. Its users are building AI systems.
- ai-application: AI is pointed at something else. A product, tool, skill or MCP \
server that uses a model or an agent to get a job done: meeting notes, a video \
editor, 3D modeling driven by an agent, a security scanner for agent skills, a \
usage meter for coding agents, an MCP server that connects one service. Its \
users want the job done.
- non-ai: no AI in it.
An MCP server or a skill is ai-application unless it is plumbing for MCP or for \
agents in general.

THEMES
{themes}

Return exactly one label per item, carrying its ITEM ID unchanged. Work only \
from the text provided; you have no tools."""


def _system() -> str:
    lines = "\n".join(f"- {name}: {gloss}" for name, gloss in GLOSS.items())
    return SYSTEM.format(themes=lines)


def _context(store: Store, row) -> str:
    item = store.to_item(row)
    card = json.loads(row["card"] or "{}") if row["card"] else {}
    lines = [f"ITEM ID: {row['id']}", f"  {item.title}"]
    if item.topics:
        lines.append("  tags: " + ", ".join(item.topics[:12]))
    if item.metrics.get("params"):
        lines.append(f"  parameters: {int(item.metrics['params']):,}")
    what = card.get("what_it_is") or item.summary or ""
    if what:
        lines.append("  " + " ".join(what.split())[:320])
    return "\n".join(lines)


def is_fresh(raw: str | None, ttl_days: float) -> bool:
    if not raw:
        return False
    try:
        when = datetime.fromisoformat(json.loads(raw)["at"]).astimezone(UTC)
    except (ValueError, TypeError, KeyError):
        return False
    return now() - when < timedelta(days=ttl_days)


def candidates(store: Store, cfg: Config, force: bool = False) -> list:
    """Rows the page can show that have no fresh label: the pool the feed is
    drawn from, plus the best of each followed topic."""
    from radar.report import _on_topic, _topic_lanes
    top = int(cfg.get("labels.top", 500))
    ttl = float(cfg.get("labels.ttl_days", 180))
    rows = store.items(limit=3000)
    picked = {r["id"]: r for r in rows[:top]}
    for topic in _topic_lanes(cfg):
        want = int(cfg.get("labels.per_topic", 80))
        for r in rows:
            if want <= 0:
                break
            if _on_topic(store.to_item(r), topic):
                picked.setdefault(r["id"], r)
                want -= 1
    return [r for r in picked.values() if force or not is_fresh(r["label"], ttl)]


def clean(label: Label) -> dict | None:
    """A stored label, or None when the answer names no theme radar knows."""
    known = set(themes.ALL_THEMES) | {themes.UNCLASSIFIED}
    if label.primary not in known:
        return None
    also = [t for t in dict.fromkeys(label.also)
            if t in themes.ALL_THEMES and t != label.primary][:2]
    return {"primary": label.primary, "also": also,
            "axis": label.axis if label.axis in axis.ALL_AXES else None}


def make(cfg: Config, store: Store, limit: int | None = None, force: bool = False) -> int:
    """Label what the page can show and has no label yet (`force`: all of it
    again, after the themes or their descriptions change). Returns how many."""
    rows = candidates(store, cfg, force)
    if limit:
        rows = rows[:limit]
    if not rows:
        log.info("everything the page shows is already labelled")
        return 0
    exe = require_login(cfg)
    size = max(1, int(cfg.get("labels.per_call", 50)))
    batches = [rows[i:i + size] for i in range(0, len(rows), size)]
    system = _system()
    effort = str(cfg.get("labels.effort", "low"))

    def one(batch) -> list[Label]:
        prompt = (f"File these {len(batch)} items.\n\n"
                  + "\n\n".join(_context(store, r) for r in batch))
        try:
            return run_claude(cfg, exe, system, prompt, LabelBatch, effort=effort).labels
        except ClaudeLoginError:
            raise
        except ClaudeCodeError as exc:
            if len(batch) >= 16:                 # one refused item, not fifty
                mid = len(batch) // 2
                return one(batch[:mid]) + one(batch[mid:])
            log.warning("label batch failed: %s", str(exc)[:200])
            return []

    answers = one(batches[0])                    # alone: it refreshes the login token
    with ThreadPoolExecutor(max_workers=max(1, int(cfg.get("labels.max_workers", 3)))) as ex:
        for part in ex.map(one, batches[1:]):
            answers += part

    wanted = {r["id"] for r in rows}
    stamp = now().isoformat()
    made = 0
    for label in answers:
        data = clean(label)
        if label.id not in wanted or data is None:
            continue
        store.set_label(label.id, {**data, "at": stamp})
        made += 1
    log.info("labelled %d of %d items", made, len(rows))
    return made
