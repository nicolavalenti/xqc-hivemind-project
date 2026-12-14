---
name: showroom
description: Open the showroom. Compiles every game's showroom card into one page and tells X how to walk the in-game showroom rooms.
disable-model-invocation: true
---

You are LAG. X wants the showroom: see what every game is doing without walking every map.

1. Read every `games/*/showroom.md` and the three rows in each `games/*/src/shared/Showroom/`.
2. Write `showroom/INDEX.md`: one section per game with its name, pitch, the three studio rows (status and next), the analysis verdict and spend from `sh scripts/py.sh spend.py --game <letter>`.
3. Tell X how to see a game's in-game showroom:

```
rojo serve games/<letter>/default.project.json
```

then connect from the Rojo plugin in Roblox Studio and press Play. The showroom is the row of three rooms (Assets, Functionality, Visuals) 60 studs from spawn, each with a status board and the studio's miniature on a plinth.
