#!/usr/bin/env python3
"""EYES Power, enforced. Runs as a PreToolUse hook on every Agent dispatch.

Before any agent in the swarm spawns another, this checks four things:

1. Tree: the edge exists on X's chart (LAG -> overlord, overlord -> department,
   game design -> studio, EYES -> P/M). Nothing else may be dispatched.
2. Tag: work below an overlord names its game with [GAME X].
3. Power: that game is "run" in hivemind/power.json.
4. Money: the swarm is under budget_usd and the game is under per_game_cap_usd.

EYES itself is never blocked by money, so the auditor can always report.

Tradeoff: if this script crashes it fails OPEN (allows the dispatch) and
prints the error, so a typo in config.json cannot freeze the swarm. Spend is
counted when an agent finishes, so a long running agent can overshoot a cap
by whatever it is spending right now.
"""
from __future__ import annotations

import fnmatch
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from hivemind_lib import config, game_of, power, spend  # noqa: E402

TREE = {
    "lag": ["overlord-*", "eyes"],
    "overlord-*": ["dept-game-design", "dept-token-finance", "dept-analysis"],
    "dept-game-design": ["studio-functionality", "studio-assets", "studio-visuals"],
    "eyes": ["eyes-power", "eyes-money"],
}
EYES = {"eyes", "eyes-power", "eyes-money"}


def children_of(caller: str) -> list[str]:
    for pattern, kids in TREE.items():
        if fnmatch.fnmatch(caller, pattern):
            return kids
    return []


def deny(reason: str) -> None:
    print(json.dumps({
        "hookSpecificOutput": {
            "hookEventName": "PreToolUse",
            "permissionDecision": "deny",
            "permissionDecisionReason": f"[hivemind gate] {reason}",
        }
    }))
    sys.exit(0)


def main() -> None:
    data = json.load(sys.stdin)
    tool_input = data.get("tool_input") or {}
    caller = data.get("agent_type") or "lag"  # the main session is LAG
    callee = tool_input.get("subagent_type") or "general-purpose"
    prompt = tool_input.get("prompt") or ""

    # 1. Tree
    allowed = children_of(caller)
    if not any(fnmatch.fnmatch(callee, k) for k in allowed):
        who = ", ".join(allowed) or "nobody"
        deny(f"{caller} may not dispatch {callee}. On the chart, {caller} commands: {who}.")

    if callee in EYES:
        return  # the auditor always runs

    # 2. Tag
    game = game_of(callee, prompt)
    if game is None:
        deny(f"Dispatch to {callee} has no game. Start the prompt with [GAME <letter>].")

    # 3. Power
    state = power().get(game, "run")
    if state != "run":
        deny(f"Game {game} is '{state}' in hivemind/power.json. Only EYES Power or X can set it back to 'run'.")

    # 4. Money
    cfg = config()
    s = spend()
    budget = cfg.get("budget_usd")
    if budget is not None and s["total_usd"] >= budget:
        deny(f"Swarm budget spent: ${s['total_usd']:.2f} of ${budget}. Raise budget_usd in hivemind/config.json to continue.")
    cap = cfg.get("per_game_cap_usd")
    spent = s["per_game"].get(game, 0.0)
    if cap is not None and spent >= cap:
        deny(f"Game {game} hit its cap: ${spent:.2f} of ${cap}. EYES Power should pause it, or X raises per_game_cap_usd.")


if __name__ == "__main__":
    try:
        main()
    except SystemExit:
        raise
    except Exception as exc:
        print(f"hivemind gate error (allowing dispatch): {exc}", file=sys.stderr)
    sys.exit(0)
