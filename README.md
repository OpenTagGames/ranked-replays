# Ranked replays

Real ranked games of the classic flag game that you can watch, study and train on: every position, speed and key, with names, ratings and scores.

**[Watch one](https://opentaggames.github.io/replay-viewer/)**: type a name, see all games of that player, watch them or download one or all, also in the game's own file format.

| Where | What |
|---|---|
| `docs/replays/` | 82 games from 2026-12-15 to 2026-12-15, packs of up to 100, about 80 kB a game |
| [FORMAT.md](FORMAT.md) | the format on one page, and what was taken out |
| `tools/replay.py` | reads the packs in Python, nothing to install |
| `docs/lib/replay.js` | the same for a page or Node |

```python
from replay import games, unpack     # run it in tools/
for row in games('../docs/replays/2026-12-15-1'):
    game = unpack(row['bytes']())
    print(row['map'], row['red'], row['blue'], len(game['lines']))
    break
```

Games that also stand in [ranked-games](https://github.com/OpenTagGames/ranked-games) have the same number here, and players have the same lasting number. **The number stands beside the name here, so these files name the players of ranked-games, which has no names of its own.** Chat, account numbers and session numbers are not in here.

## Taking your name out

Open an issue with your lasting number (it stands beside your name in the lists). `tools/nameout.txt` keeps these numbers, and the next build writes "Player" and the number in place of the name everywhere. Copies that others have already downloaded cannot be called back.

## Licence

The games were played on the public servers of the classic game; its developers agreed to the publication. This collection is under [CC BY 4.0](LICENSE) as far as it is ours, the code under [MIT](LICENSE-CODE). An unofficial fan project.
