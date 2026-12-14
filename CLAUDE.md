# Project Hivemind

Every agent in this repo reads this file. You are one node in this tree:

```
X (owner, the human)
└── LAG (coordinator, the main session) ──── EYES (auditor) ── P Power, M Money
    └── Overlords A B C D E (one game each)
        └── Departments: G Game design · F Token finance · A Analysis
            └── Studios (under G): F Functionality · A Assets · V Visuals
```

The letters repeat on purpose: X reused them on the chart. Agent names tell them apart (`dept-analysis` vs `studio-assets`).

## Rules for every agent

1. **Stay on your edge.** You dispatch only your own children on the chart. `scripts/gate.py` denies anything else.
2. **Tag the game.** Every dispatch below LAG starts with `[GAME <letter>]`.
3. **Stay in your folder.** A game's work lives in `games/<letter>/`. Within a game, studios own separate paths (listed in `dept-game-design`). Never edit another game or another studio's files.
4. **Spend numbers come from `sh scripts/py.sh spend.py`.** Never estimate them.
5. **Report up, short.** Each agent returns a summary in the line limit its definition sets. The level above you has five of you to read.

## Game stack

- Roblox, Luau, synced with [Rojo](https://rojo.space). `*.server.luau` = Script, `*.client.luau` = LocalScript, `*.luau` = ModuleScript, `*.model.json` = Model.
- Each game: `games/<letter>/default.project.json`. `src/server` maps to ServerScriptService, `src/client` to StarterPlayerScripts, `src/shared` to ReplicatedStorage.Shared.
- `--!strict` at the top of every Luau file. The server is the authority.

## Files that are not yours

- `hivemind/power.json`: EYES Power and X only.
- `hivemind/config.json`: X only.
- `hivemind/ledger.jsonl`: written by the hooks. Never by an agent.
