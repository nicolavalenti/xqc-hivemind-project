# xQc Hivemind Project

A Claude Code harness that runs the agent org chart xQc sketched on stream as **Project Hivemind**: one human, one coordinator, five games built in parallel by a swarm of agents, with an auditor holding the power and the money.

> "Instead of making one game with one type of thing, we cook five or 10 games at once. And every once in a while, we check in with what I call studios."
>
> xQc, on stream ([clip](https://www.youtube.com/shorts/YkvXDtTE_8U))

Every name below is the one he wrote on the chart. Unofficial fan build; not affiliated with xQc.

## The chart

```mermaid
graph TD
  X((X<br/>owner)) --> LAG((LAG<br/>coordinator))
  LAG --- EYES[EYES]
  EYES --> P((P<br/>Power))
  EYES --> M((M<br/>Money))
  LAG --> A((A)) & B((B)) & C((C)) & D((D)) & E((E))
  A --> G((G<br/>Game design)) & F((F<br/>Token finance)) & AN((A<br/>Analysis))
  G --> SF((F<br/>Functionality)) & SA((A<br/>Assets)) & SV((V<br/>Visuals))
  style A fill:#f2d00f,color:#000
  style B fill:#f08a24,color:#000
  style C fill:#3aa845,color:#000
  style D fill:#3346c4,color:#fff
  style E fill:#f4a6c0,color:#000
```

B to E get the same departments and studios as A. On the chart that is the ditto marks under D and E.

| Level on the chart | Name | Agent in this repo | What it does |
|---|---|---|---|
| Owner | X | you | Gives the brief, checks in, decides keep, pivot or kill |
| Coordinator | LAG | `lag` (the main session) | Splits the brief into 5 distinct games, dispatches overlords, reports to X |
| Overlords | A B C D E | `overlord-a` … `overlord-e` | Each owns one game end to end. Same playbook, chart colors |
| Dept | G, Game design | `dept-game-design` | Designs the game, runs the 3 studios in parallel, integrates |
| Dept | F, Token finance | `dept-token-finance` | Splits the game's token budget, flags overspend |
| Dept | A, Analysis | `dept-analysis` | "Game reason for success or failure + market research". Keep, pivot or kill verdict |
| Studios | F, Functionality | `studio-functionality` | Gameplay code, server rules, Remotes |
| Studios | A, Assets | `studio-assets` | The map, props, and showroom miniatures |
| Studios | V, Visuals | `studio-visuals` | UI, HUD, lighting, feedback |
| Beside LAG | EYES | `eyes` | Auditor outside the chain of command |
| Under EYES | P, Power | `eyes-power` | Decides which games may keep running |
| Under EYES | M, Money | `eyes-money` | Tracks spend against the budget |

That is 5 × 7 = 35 agents under LAG when every game is running, plus EYES.

## What is enforced, not just prompted

Prompts alone would make EYES a suggestion. Here it is a hook.

- **The tree.** `scripts/gate.py` runs before every agent dispatch, at any depth. An edge that is not on the chart is denied: LAG cannot skip to a studio, a studio cannot spawn anything, Analysis cannot run builders.
- **Power.** `hivemind/power.json` holds `run`, `paused` or `killed` per game. The gate blocks all new work for a game that is not `run`. Power can pause; only X kills.
- **Money.** `scripts/ledger.py` runs when any agent finishes, reads its transcript, prices the tokens and logs them to `hivemind/ledger.jsonl`. The gate blocks dispatches once the swarm passes `budget_usd` or a game passes `per_game_cap_usd`. EYES itself is never blocked, so the auditor can always report.
- **Isolation.** Each game lives in `games/<letter>/`. Inside a game, each studio owns separate paths, so three studios building in parallel never edit the same file.

The game letter travels as a `[GAME X]` tag at the start of every dispatch prompt. The chart reuses letters (A is an overlord, a department and a studio), so the tag is how a shared department knows whose budget it is spending.

## Run it

You need [Claude Code](https://code.claude.com) (a version with nested subagents), Python 3, and for playing the games [Rojo](https://rojo.space) plus Roblox Studio.

```bash
git clone https://github.com/nicolavalenti/xqc-hivemind-project
cd xqc-hivemind-project
claude
```

Open it interactively once and accept the trust dialog, or the project permissions are ignored. The session starts as LAG (`"agent": "lag"` in `.claude/settings.json`).

| Command | What happens |
|---|---|
| `/hivemind obby games for 8 year olds` | LAG writes 5 different pitches, then dispatches all 5 overlords in parallel |
| `/checkin` | EYES audits, LAG reads every showroom card and gives you one table |
| `/showroom` | Compiles `showroom/INDEX.md` and tells you how to walk the in-game showroom |
| `python3 scripts/spend.py` | Spend so far, per game and per role |

### The showroom

xQc wanted results "presented to me like a showroom... little rooms that are miniatures of what they're doing so I don't have to walk around the whole map". Every game ships `src/server/Showroom.server.luau`: three rooms 60 studs from spawn, one per studio, each with a live status board and that studio's miniature on a plinth.

```bash
rojo serve games/A/default.project.json
```

Connect from the Rojo plugin in Studio and press Play.

## Budget

`hivemind/config.json` ships with `budget_usd: 100` and `per_game_cap_usd: 20`. xQc said on stream he loaded **$100,000** ("Forget about the tokens... We are going to be token burning it. The swarm will not rest."). That figure comes from auto captions, so treat it as approximate. Set your own number.

Prices are API list prices (Opus 5.5, Sonnet 5.5, Haiku 5.5, Fable 5.2), checked 14 Dec 2026. On a subscription plan you are not billed per token; read the ledger as "what this would cost on the API", which still works for comparing games.

Model choice per role: LAG on Opus, overlords, design, analysis and studios on Sonnet, Token finance and EYES on Haiku. Change the `model:` line in any `.claude/agents/*.md`.

## Limits worth knowing

- **Spend is counted when an agent finishes.** A long running studio can overshoot a cap by whatever it is spending right now. The cap stops the next dispatch, not the current one.
- **The gate fails open.** If `gate.py` crashes, the dispatch goes through and the error is printed, so a typo cannot freeze 35 agents. A config.json that will not parse is reported on every dispatch.
- **Depth is exactly 3 layers**, the Claude Code default: overlord, department, studio. A fourth level would need `CLAUDE_CODE_MAX_SUBAGENT_SPAWN_DEPTH` raised.
- **Haiku 5.5 is priced at its under 100k token rate**, and cache writes at the 5 minute rate. Both make the ledger read slightly low in those cases.
- **Studios build with Parts and code.** No meshes or uploaded art; that needs Roblox Studio and a human.
- **More than 5 games:** copy `overlord-e.md` to `overlord-f.md`, change the letter and color, add `"F"` to `games` in the config. The gate accepts A to J, because he said "five or 10".

## Layout

```
.claude/
  settings.json          LAG as main session, hooks, permissions
  agents/                15 agents, one per box on the chart
  skills/                /hivemind, /checkin, /showroom, overlord-playbook
CLAUDE.md                the rules every agent reads
hivemind/
  config.json            budget, caps, prices          (X only)
  power.json             run / paused / killed          (Power and X)
  ledger.jsonl           spend, written by hooks        (gitignored)
scripts/
  gate.py                PreToolUse: tree, Power, Money
  ledger.py              SubagentStop + Stop: prices each finished agent
  spend.py               spend report
  new_game.py            scaffold games/<letter> from the template
templates/game/          Rojo project + showroom, copied per game
games/                   the swarm's output                (gitignored)
```

## License

MIT
