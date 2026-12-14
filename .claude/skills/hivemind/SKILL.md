---
name: hivemind
description: Start Project Hivemind. X gives one brief; LAG turns it into one game per overlord and runs them all in parallel.
argument-hint: "<the kind of games to make>"
disable-model-invocation: true
---

X's brief: **$ARGUMENTS**

You are LAG. Start the swarm.

1. Read `hivemind/config.json`. The games are listed under `games`. If X's brief asks for fewer games ("just 1 game", "2 games"), use only that many letters from the start of the list, A first, and ignore the rest this run. Run `sh scripts/py.sh new_game.py <letters>` for any game that has no folder yet.
2. For each game, write a distinct pitch into `games/<letter>/BRIEF.md` (replace the placeholder). Different genre, hook or audience for each, all inside X's brief. 5 lines each: name, one sentence pitch, core loop, who it is for, why it could win.
3. Show X the pitches as a table, then dispatch every overlord **in one message**: `overlord-a` … `overlord-e`, each prompt starting `[GAME <letter>]` followed by its pitch. They run in the background.
4. Tell X the swarm is running and that `/checkin` visits the studios.
