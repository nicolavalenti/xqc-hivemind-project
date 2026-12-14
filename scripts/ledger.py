#!/usr/bin/env python3
"""EYES Money feed. Runs as a SubagentStop and Stop hook.

Reads the finished agent's transcript, totals its token usage, prices it with
hivemind/config.json, and appends one line to hivemind/ledger.jsonl.

It never blocks: any error is printed to stderr and the hook exits 0, so a
broken ledger cannot stop the swarm. The gate is where limits are enforced.
"""
from __future__ import annotations

import json
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from hivemind_lib import LEDGER, config, game_of  # noqa: E402


def text_of(content) -> str:
    if isinstance(content, str):
        return content
    if isinstance(content, list):
        return " ".join(b.get("text", "") for b in content if isinstance(b, dict))
    return ""


def read_transcript(path: str):
    """Return (first user prompt, [(model, usage), ...]).

    Streaming can write several lines for one API message with the same
    message id, so usage is keyed by id and the last line wins."""
    first_prompt = ""
    usage_by_msg: dict[str, tuple[str, dict]] = {}
    with open(path) as f:
        for n, line in enumerate(f):
            try:
                e = json.loads(line)
            except ValueError:
                continue
            msg = e.get("message") or {}
            if not first_prompt and e.get("type") == "user":
                first_prompt = text_of(msg.get("content"))
            if e.get("type") == "assistant" and isinstance(msg.get("usage"), dict):
                key = msg.get("id") or e.get("uuid") or f"line{n}"
                usage_by_msg[key] = (msg.get("model") or "", msg["usage"])
    return first_prompt, list(usage_by_msg.values())


def price_for(model: str, prices: dict):
    m = model.lower()
    for family, p in prices.items():
        if family in m:
            return p
    return None


def cost(rows, prices: dict):
    tokens = {"input": 0, "output": 0, "cache_write": 0, "cache_read": 0}
    usd = 0.0
    unpriced = set()
    for model, u in rows:
        t = {
            "input": u.get("input_tokens") or 0,
            "output": u.get("output_tokens") or 0,
            "cache_write": u.get("cache_creation_input_tokens") or 0,
            "cache_read": u.get("cache_read_input_tokens") or 0,
        }
        for k, v in t.items():
            tokens[k] += v
        p = price_for(model, prices)
        if p is None:
            if model and model != "<synthetic>":
                unpriced.add(model)
            continue
        usd += sum(t[k] * p[k] for k in t) / 1_000_000
    return round(usd, 6), tokens, sorted(unpriced)


def main() -> None:
    data = json.load(sys.stdin)
    if data.get("hook_event_name") == "SubagentStop":
        path = data.get("agent_transcript_path")
        key = f"agent:{data.get('agent_id')}"
        agent = data.get("agent_type")
    else:  # Stop: the main session, which is LAG
        path = data.get("transcript_path")
        key = f"main:{data.get('session_id')}"
        agent = data.get("agent_type") or "lag"
    if not path or not Path(path).exists():
        return

    prices = config().get("prices_per_mtok", {})
    first_prompt, rows = read_transcript(path)
    usd, tokens, unpriced = cost(rows, prices)
    entry = {
        "key": key,
        "time": time.strftime("%Y-%m-%dT%H:%M:%S%z"),
        "agent": agent,
        # LAG (the main session) spans every game, so it is never billed to one.
        "game": game_of(agent, first_prompt) if key.startswith("agent:") else None,
        "usd": usd,
        "tokens": tokens,
    }
    if unpriced:
        entry["unpriced_models"] = unpriced
    LEDGER.parent.mkdir(parents=True, exist_ok=True)
    with open(LEDGER, "a") as f:
        f.write(json.dumps(entry) + "\n")


if __name__ == "__main__":
    try:
        main()
    except Exception as exc:  # never break the session over bookkeeping
        print(f"hivemind ledger: {exc}", file=sys.stderr)
    sys.exit(0)
