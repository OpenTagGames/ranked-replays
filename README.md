# Ranked replays

All 71,557 ranked games of the classic flag game from 7 March to 15 December 2026, to watch, study and train on: every position, speed and key, with names, ratings and scores.

## Download the replays

| Month | Games | Size | |
|---|---|---|---|
| March 2026 | 6,464 | 489 MB | [Download](https://github.com/OpenTagGames/ranked-replays/releases/download/replays-2026-03/ranked-replays-2026-03.zip) |
| April 2026 | 6,960 | 531 MB | [Download](https://github.com/OpenTagGames/ranked-replays/releases/download/replays-2026-04/ranked-replays-2026-04.zip) |
| May 2026 | 7,832 | 597 MB | [Download](https://github.com/OpenTagGames/ranked-replays/releases/download/replays-2026-05/ranked-replays-2026-05.zip) |
| June 2026 | 7,846 | 595 MB | [Download](https://github.com/OpenTagGames/ranked-replays/releases/download/replays-2026-06/ranked-replays-2026-06.zip) |
| July 2026 | 7,534 | 579 MB | [Download](https://github.com/OpenTagGames/ranked-replays/releases/download/replays-2026-07/ranked-replays-2026-07.zip) |
| August 2026 | 9,581 | 729 MB | [Download](https://github.com/OpenTagGames/ranked-replays/releases/download/replays-2026-08/ranked-replays-2026-08.zip) |
| September 2026 | 8,953 | 679 MB | [Download](https://github.com/OpenTagGames/ranked-replays/releases/download/replays-2026-09/ranked-replays-2026-09.zip) |
| October 2026 | 7,176 | 544 MB | [Download](https://github.com/OpenTagGames/ranked-replays/releases/download/replays-2026-10/ranked-replays-2026-10.zip) |
| November 2026 | 5,892 | 443 MB | [Download](https://github.com/OpenTagGames/ranked-replays/releases/download/replays-2026-11/ranked-replays-2026-11.zip) |
| December 2026 (so far) | 3,319 | 251 MB | [Download](https://github.com/OpenTagGames/ranked-replays/releases/download/replays-2026-12/ranked-replays-2026-12.zip) |

Unpack the zip, open the [replay viewer](https://opentaggames.github.io/replay-viewer/) and drop any game from the folder `replays` on it to watch it.

- **Look for a game or a player:** [the table of all games](https://github.com/OpenTagGames/ranked-replays/releases/download/all-games/ranked-replays-all-games.csv) (15 MB, CSV) opens in any spreadsheet and says which zip and file each game is in.
- **Names, ranks and ratings:** [the table of all players](https://github.com/OpenTagGames/ranked-replays/releases/download/all-games/ranked-replays-players.zip) (9 MB, a zipped CSV) has one row for each player of each game, with the name, the team, the rank and the rating before and after it. The same names and ratings are inside every replay: `game["head"]["meta"]["players"]`.
- **Only your own games:** run `python3 games.py --player "your name"` in the unpacked folder. To search several zips at once, put [games.py](https://opentaggames.github.io/ranked-replays/games.py) beside them and run the same line there.
- **Everything with one command** on a Mac or Linux, 5.44 GB in all. If it stops, run it again and it goes on from there.

```
for m in 2026-03 2026-04 2026-05 2026-06 2026-07 2026-08 2026-09 2026-10 2026-11 2026-12; do curl -fL -C - -O https://github.com/OpenTagGames/ranked-replays/releases/download/replays-$m/ranked-replays-$m.zip; done
```

## The original replay files, without the chat

These are the game's own files (`.ndjson.gz`), line for line as the game wrote them. Only the chat, the session numbers and the server addresses are taken out. Names, account numbers, ranks, flairs, sounds and the time of day are all in them. They are about five times as large as the packed files above. 

| Month | Games | Size | |
|---|---|---|---|
| March 2026, part A | 5,302 | 1.93 GB | [Download](https://github.com/OpenTagGames/ranked-replays/releases/download/originals-2026-03/ranked-replays-original-2026-03-a.zip) |
| March 2026, part B | 1,162 | 430 MB | [Download](https://github.com/OpenTagGames/ranked-replays/releases/download/originals-2026-03/ranked-replays-original-2026-03-b.zip) |
| April 2026, part A | 5,265 | 1.93 GB | [Download](https://github.com/OpenTagGames/ranked-replays/releases/download/originals-2026-04/ranked-replays-original-2026-04-a.zip) |
| April 2026, part B | 1,695 | 628 MB | [Download](https://github.com/OpenTagGames/ranked-replays/releases/download/originals-2026-04/ranked-replays-original-2026-04-b.zip) |
| May 2026, part A | 5,267 | 1.93 GB | [Download](https://github.com/OpenTagGames/ranked-replays/releases/download/originals-2026-05/ranked-replays-original-2026-05-a.zip) |
| May 2026, part B | 2,565 | 950 MB | [Download](https://github.com/OpenTagGames/ranked-replays/releases/download/originals-2026-05/ranked-replays-original-2026-05-b.zip) |
| June 2026, part A | 5,274 | 1.93 GB | [Download](https://github.com/OpenTagGames/ranked-replays/releases/download/originals-2026-06/ranked-replays-original-2026-06-a.zip) |
| June 2026, part B | 2,572 | 936 MB | [Download](https://github.com/OpenTagGames/ranked-replays/releases/download/originals-2026-06/ranked-replays-original-2026-06-b.zip) |
| July 2026, part A | 5,226 | 1.93 GB | [Download](https://github.com/OpenTagGames/ranked-replays/releases/download/originals-2026-07/ranked-replays-original-2026-07-a.zip) |
| July 2026, part B | 2,308 | 854 MB | [Download](https://github.com/OpenTagGames/ranked-replays/releases/download/originals-2026-07/ranked-replays-original-2026-07-b.zip) |
| August 2026, part A | 5,288 | 1.93 GB | [Download](https://github.com/OpenTagGames/ranked-replays/releases/download/originals-2026-08/ranked-replays-original-2026-08-a.zip) |
| August 2026, part B | 4,293 | 1.57 GB | [Download](https://github.com/OpenTagGames/ranked-replays/releases/download/originals-2026-08/ranked-replays-original-2026-08-b.zip) |
| September 2026, part A | 5,295 | 1.93 GB | [Download](https://github.com/OpenTagGames/ranked-replays/releases/download/originals-2026-09/ranked-replays-original-2026-09-a.zip) |
| September 2026, part B | 3,658 | 1.33 GB | [Download](https://github.com/OpenTagGames/ranked-replays/releases/download/originals-2026-09/ranked-replays-original-2026-09-b.zip) |
| October 2026, part A | 5,301 | 1.93 GB | [Download](https://github.com/OpenTagGames/ranked-replays/releases/download/originals-2026-10/ranked-replays-original-2026-10-a.zip) |
| October 2026, part B | 1,875 | 700 MB | [Download](https://github.com/OpenTagGames/ranked-replays/releases/download/originals-2026-10/ranked-replays-original-2026-10-b.zip) |
| November 2026, part A | 5,318 | 1.93 GB | [Download](https://github.com/OpenTagGames/ranked-replays/releases/download/originals-2026-11/ranked-replays-original-2026-11-a.zip) |
| November 2026, part B | 574 | 217 MB | [Download](https://github.com/OpenTagGames/ranked-replays/releases/download/originals-2026-11/ranked-replays-original-2026-11-b.zip) |
| December 2026 (so far) | 3,319 | 1.22 GB | [Download](https://github.com/OpenTagGames/ranked-replays/releases/download/originals-2026-12/ranked-replays-original-2026-12.zip) |

## What is in here

| Where | What |
|---|---|
| [Releases](https://github.com/OpenTagGames/ranked-replays/releases) | one zip for each month with one file for each game, about 75 kB a game, and the table of all games |
| `docs/replays/` | 820 games from 11 to 15 December 2026 in packs of up to 100, for the search by name in the viewer; they are in the zip of December too |
| [FORMAT.md](FORMAT.md) | the format on one page, and what was taken out |
| `tools/replay.py` | reads a game in Python, nothing to install |
| `tools/games.py` | takes one player's games out of the zips |
| `docs/lib/replay.js` | reads a game in a page or in Node |

```python
from glob import glob
from replay import unpack     # run it in the unpacked folder of a month
game = unpack(open(glob('replays/*/*.rrp')[0], 'rb').read())
print(game['head']['day'], game['head']['map']['info']['name'], len(game['lines']))
```

Games that also stand in [ranked-games](https://github.com/OpenTagGames/ranked-games) have the same number here, and players have the same lasting number. Both collections have the players' names. Chat is in none of the files; the packed files (`.rrp`) also leave out account numbers and session numbers.

## Licence

The games were played on the public servers of the classic game; its developers agreed to the publication. This collection is under [CC BY 4.0](LICENSE) as far as it is ours, the code under [MIT](LICENSE-CODE). An unofficial fan project.
