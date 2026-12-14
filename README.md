# xQc Hivemind Project

![Project Hivemind: xQc's agent org chart with X, LAG, EYES, overlords A to E, departments and studios, now runnable in Claude Code](assets/social-preview.png)

A Claude Code harness that runs the agent org chart xQc sketched on stream as **Project Hivemind**: one human, one coordinator, five games built in parallel by a swarm of agents, with an auditor holding the power and the money.

> "Instead of making one game with one type of thing, we cook five or 10 games at once. And every once in a while, we check in with what I call studios."
>
> xQc, on stream ([clip](https://www.youtube.com/shorts/YkvXDtTE_8U))

Every name below is the one he wrote on the chart. Unofficial fan build; not affiliated with xQc.

## Start here (no coding needed)

**You need:**

- a Windows PC or a Mac
- a paid Claude plan. Pro ($20 a month) is enough to try it. A swarm uses a lot of your plan, so start with 1 game.
- [Roblox Studio](https://create.roblox.com/) (free), if you want to play what it builds

### 1. Install Claude Code

**Windows:** press Start, type `PowerShell`, open it, paste this and press Enter:

```
irm https://claude.ai/install.ps1 | iex
```

**Mac:** press Cmd + Space, type `Terminal`, open it, paste this and press Enter:

```
curl -fsSL https://claude.ai/install.sh | bash
```

When it finishes, close the window and open a new one.

### 2. Log in

Type `claude` and press Enter. Your browser opens; log in with your Claude account.

### 3. Let Claude set up the rest

Paste this into Claude and press Enter:

```
Set up Project Hivemind for me. I am new to this, so explain each step in one line and ask before you install anything. Check that Git and Python 3 are installed and install whatever is missing. Clone https://github.com/nicolavalenti/xqc-hivemind-project into my home folder. Install Rojo so I can open the games in Roblox Studio. When everything is ready, tell me the exact commands to start Hivemind.
```

Say yes when it asks to install things. On Windows it will install Git for Windows; Hivemind needs it.

### 4. Start the swarm

Type `/exit`, then:

```
cd xqc-hivemind-project
claude
```

When Claude asks if you trust this folder, choose yes. You are now talking to **LAG**. Type:

```
/hivemind just 1 game: an obby for 8 year olds
```

Swap in any idea. Leave out "just 1 game" to cook all five at once.

### 5. Check in with the boys

```
/checkin
```

LAG shows what every game has built, what it cost so far, and whether to keep it, pivot or kill it. You decide.

### 6. Play it

```
/showroom
```

It tells you how to open each game in Roblox Studio and walk the showroom: one room per studio, with a miniature of what it built.

**Stuck?** Paste the error into Claude and ask "what does this mean and how do I fix it". It will walk you through it.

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

## Run it (if you already use Claude Code)

You need [Claude Code](https://code.claude.com) (a version with nested subagents), Python 3, on Windows Git for Windows, and for playing the games [Rojo](https://rojo.space) plus Roblox Studio.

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
| `sh scripts/py.sh spend.py` | Spend so far, per game and per role |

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
- **The gate fails open inside, closed outside.** If `gate.py` hits a bug, the dispatch goes through and the error is printed, so a typo cannot freeze 35 agents; a config.json that will not parse is reported on every dispatch. If the gate cannot start at all (no Python, no Git Bash on Windows), every dispatch is blocked with an install message, so a missing install never means a missing budget.
- **Depth is exactly 3 layers**, the Claude Code default: overlord, department, studio. A fourth level would need `CLAUDE_CODE_MAX_SUBAGENT_SPAWN_DEPTH` raised.
- **Haiku 5.5 is priced at its under 100k token rate**, and cache writes at the 5 minute rate. Both make the ledger read slightly low in those cases.
- **Studios build with Parts and code.** No meshes or uploaded art; that needs Roblox Studio and a human.
- **More than 5 games:** copy `overlord-e.md` to `overlord-f.md`, change the letter and color, add `"F"` to `games` in the config. The gate accepts A to J, because he said "five or 10".

## Reuse the pattern for anything

Nothing in the harness is Roblox specific except the studios. The pattern underneath is general:

- **An orchestrator tree on nested subagents.** Claude Code lets a subagent spawn its own subagents, three layers deep by default. `lag` → `overlord-*` → `dept-*` → `studio-*` uses all three.
- **An auditor outside the tree.** EYES takes no orders from the tree it watches. Its decisions live in a file that a hook enforces, so an agent cannot talk its way past them.
- **Hook enforced org structure.** `gate.py` is about 100 lines and works for any tree: edit the `TREE` dict.
- **Per agent cost tracking.** `ledger.py` prices every finished subagent from its own transcript, so you see spend per role and per workstream.

Swap the three studios for `frontend`, `backend` and `tests`, or `research`, `draft` and `edit`, and you have a parallel swarm for software or content with the same budget and kill switch.

## FAQ

### What is xQc's Project Hivemind?

An org chart xQc drew on stream for running AI coding agents as a swarm. Instead of building one Roblox game, he wanted 5 or 10 games built at once by teams of agents, with him checking in on "studios" every once in a while. This repo turns that chart into a working Claude Code setup.

### What do X, LAG, EYES, P and M mean on the chart?

X is the owner (him, the human). LAG is the coordinator that splits work across the games. EYES is a separate box beside LAG that watches the swarm, with P for Power and M for Money under it. The overlords A to E each run one game. Under each overlord: G (game design), F (token finance), A (analysis). Under game design: F (functionality), A (assets), V (visuals).

### Does it actually build Roblox games?

The studios write Luau code and Rojo project files that sync into Roblox Studio: server gameplay code, a map built from Parts, client UI, and a showroom with a room per studio. They do not make meshes or upload art. How good the games are depends on the brief and the budget.

### How much does it cost to run?

You set it. The default cap is $100 for the whole swarm and $20 per game, enforced by a hook. Every finished agent is priced from its transcript at API list prices, and `sh scripts/py.sh spend.py` shows the total. xQc mentioned loading $100,000 on stream.

### Can I use Codex or another harness?

The agent definitions are Claude Code subagents and the enforcement uses Claude Code hooks. The prompts in `.claude/agents/` are plain markdown and port to other harnesses, but the gate and ledger would need that harness's hook system.

### Is this affiliated with xQc?

No. It is a fan build of a chart he showed on stream. The names are his; the code is MIT.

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
assets/                  social preview image and its HTML source
games/                   the swarm's output                (gitignored)
```

## License

MIT
