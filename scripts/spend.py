#!/usr/bin/env python3
"""What the swarm has spent, from hivemind/ledger.jsonl.

  sh scripts/py.sh spend.py                  human summary
  sh scripts/py.sh spend.py --game A         one game
  sh scripts/py.sh spend.py --json           machine readable
  sh scripts/py.sh spend.py --append-checkin record a check-in for burn rate

Prices are API list prices from hivemind/config.json. On a subscription plan
you are not billed per token; read the figure as "what this would cost on the
API", which is still the right number for comparing games.
"""
from __future__ import annotations

import argparse
import json
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from hivemind_lib import CHECKINS, spend  # noqa: E402


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--game")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--append-checkin", action="store_true")
    args = ap.parse_args()

    s = spend()

    if args.append_checkin:
        CHECKINS.parent.mkdir(parents=True, exist_ok=True)
        with open(CHECKINS, "a") as f:
            f.write(json.dumps({
                "time": time.strftime("%Y-%m-%dT%H:%M:%S%z"),
                "total_usd": s["total_usd"],
                "per_game": s["per_game"],
            }) + "\n")

    if args.game:
        g = args.game.upper()
        out = {"game": g, "spent_usd": s["per_game"].get(g, 0.0), "cap_usd": s["per_game_cap_usd"]}
        print(json.dumps(out) if args.json else
              f"Game {g}: ${out['spent_usd']:.2f} of ${out['cap_usd']} cap")
        return

    if args.json:
        print(json.dumps(s, indent=2))
        return

    budget = s["budget_usd"]
    of = f" of ${budget} ({100 * s['total_usd'] / budget:.1f}%)" if budget else " (no budget set)"
    print(f"Swarm: ${s['total_usd']:.2f}{of}, {s['agents_logged']} agents logged")
    for g, v in s["per_game"].items():
        print(f"  game {g}: ${v:.2f}")
    print("By role:")
    for r, v in s["per_role"].items():
        print(f"  {r}: ${v:.2f}")


if __name__ == "__main__":
    main()
