#!/usr/bin/env python3
"""Create game folders from templates/game and switch them on in power.json.

  sh scripts/py.sh new_game.py A B C D E

Refuses to overwrite a game that already exists.
"""
from __future__ import annotations

import json
import shutil
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from hivemind_lib import POWER, ROOT, power  # noqa: E402

TEMPLATE = ROOT / "templates" / "game"
TEXT = {".md", ".json", ".luau"}


def main(letters: list[str]) -> int:
    if not letters:
        print(__doc__)
        return 2
    state = power()
    for raw in letters:
        g = raw.upper()
        if len(g) != 1 or g not in "ABCDEFGHIJ":
            print(f"skip {raw}: games are single letters A to J")
            continue
        dest = ROOT / "games" / g
        if dest.exists():
            print(f"skip {g}: games/{g} already exists")
            continue
        shutil.copytree(TEMPLATE, dest)
        for f in dest.rglob("*"):
            if f.is_file() and f.suffix in TEXT:
                f.write_text(f.read_text().replace("{{GAME}}", g))
        state.setdefault(g, "run")
        print(f"created games/{g}")
    POWER.write_text(json.dumps(state, indent=2) + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
