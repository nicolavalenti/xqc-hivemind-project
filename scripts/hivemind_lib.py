"""Shared helpers for the Project Hivemind hooks and CLI.

Standard library only, so the hooks run on any machine with python3.
"""
from __future__ import annotations

import json
import os
import re
import sys
from pathlib import Path

ROOT = Path(os.environ.get("CLAUDE_PROJECT_DIR") or Path(__file__).resolve().parent.parent)
HIVEMIND = ROOT / "hivemind"
CONFIG = HIVEMIND / "config.json"
POWER = HIVEMIND / "power.json"
LEDGER = HIVEMIND / "ledger.jsonl"
CHECKINS = HIVEMIND / "checkins.jsonl"

GAME_TAG = re.compile(r"\[GAME ([A-J])\]")
OVERLORD = re.compile(r"overlord-([a-j])")


def load_json(path: Path, default):
    try:
        return json.loads(path.read_text())
    except FileNotFoundError:
        return default
    except (OSError, ValueError) as exc:
        # Loud on purpose: a broken config silently means "no budget".
        print(f"hivemind: cannot read {path.name} ({exc}); limits in it are OFF", file=sys.stderr)
        return default


def config() -> dict:
    return load_json(CONFIG, {})


def power() -> dict:
    return load_json(POWER, {})


def game_of(agent_type: str | None, text: str | None) -> str | None:
    """Which game an agent works on: overlord-x carries it in its name,
    everyone below an overlord carries it as a [GAME X] tag in the prompt."""
    m = OVERLORD.fullmatch(agent_type or "")
    if m:
        return m.group(1).upper()
    t = GAME_TAG.search(text or "")
    return t.group(1) if t else None


def ledger_entries() -> list[dict]:
    """Latest entry per agent. An agent resumed later is logged again with its
    cumulative transcript, so only its newest line counts."""
    latest: dict[str, dict] = {}
    try:
        with open(LEDGER) as f:
            for line in f:
                try:
                    e = json.loads(line)
                except ValueError:
                    continue
                if "key" in e:
                    latest[e["key"]] = e
    except OSError:
        pass
    return list(latest.values())


def spend() -> dict:
    entries = ledger_entries()
    total = sum(e.get("usd", 0.0) for e in entries)
    per_game: dict[str, float] = {}
    per_role: dict[str, float] = {}
    for e in entries:
        g = e.get("game") or "-"
        per_game[g] = per_game.get(g, 0.0) + e.get("usd", 0.0)
        r = role_of(e.get("agent"))
        per_role[r] = per_role.get(r, 0.0) + e.get("usd", 0.0)
    cfg = config()
    return {
        "total_usd": round(total, 4),
        "budget_usd": cfg.get("budget_usd"),
        "per_game_cap_usd": cfg.get("per_game_cap_usd"),
        "per_game": {k: round(v, 4) for k, v in sorted(per_game.items())},
        "per_role": {k: round(v, 4) for k, v in sorted(per_role.items(), key=lambda kv: -kv[1])},
        "agents_logged": len(entries),
    }


def role_of(agent: str | None) -> str:
    if not agent:
        return "unknown"
    return "overlord" if OVERLORD.fullmatch(agent) else agent
