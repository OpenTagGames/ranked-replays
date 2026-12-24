# The format of a packed replay

The page and the tools read it with `docs/lib/replay.js` (browser and Node) and `tools/replay.py` (Python, nothing to install). You need this page only to write your own reader.

A pack (`.rrp`) is up to 100 games, one after the other. The list beside it (`.rrp.json`) has one row a game: number of the game, day, map, mode, seconds, captures of red, captures of blue, first byte, size in bytes, players, 1 if the game was declared void. A player is: name, lasting number, team (1 red, 2 blue), rating before, rating after, tier, part of the tier. A web page fetches one game with a `Range` request for these bytes, about 80 kB.

The zips of the months have each game as a file of its own, with the same bytes as in a pack. `games.csv` beside them is the list.

## One game

| Bytes | What |
|---|---|
| 4 | `RRP1` |
| 4 | length of the head, little-endian |
| | the head: gzipped JSON |
| | the lines, written by a range coder |

Unpacked, a game is `{head, lines}`. The lines are those of the game's own replay file, `[milliseconds, kind, data]`, without what was taken out. `ownFile(game)` in `replay.js` writes them as such a file again.

**Head:** `game` (number), `day`, `map` (name, author, tiles as columns of tile numbers) and `meta`: score, players with name, lasting `number`, team, `before` and `after` (rating, tier), the chance to win the game had worked out, season. The clock times in `meta` begin at midnight of the day, because the time of day was taken out.

| Kind | Data |
|---|---|
| `p` | a list of players and what changed for them |
| `object` | the same for a loose ball on some maps |
| `mapupdate` | tiles that changed: `x`, `y`, new tile `v` |
| `score` | captures `r`, `b` |
| `spawn`, `splat`, `bomb` | places in pixels, 40 a tile |
| `time` | milliseconds on the clock, and the state of the game |
| `playerLeft`, `removeQuitter`, `end` | a player's place, the winner |

**Fields of a player:** `rx`, `ry` place (times 2.5 gives tiles), `lx`, `ly` speed in the same measure a second, `a` spin, `ra` angle, `up` `down` `left` `right` above 0 while the key is held, `flag`, `dead`, the power-ups `jukeJuice`, `bomb` (rolling bomb), `tagpro`, `speed`, `grip`, `ms` top speed, `ac` push, the counters that begin with `s-`, `score`, `skill`, `tier`, `subTier`. A place comes about four times a second, and at each hit or key.

## What was taken out

Chat, account and session numbers, flairs, degrees, server names and addresses, the game's own identity numbers, the time of day, and sounds. `tools/strip.mjs` holds the list of what may stay. A field on no list stops the run.

## The coder

Every number is written with the binary range coder known from LZMA: chances of 11 bits that begin at 1024, a step of 1/16, a range of 32 bits. A number is first its count of bits (six decisions in a tree), then its bits; the three bits after the first have learned chances, the others are even. Places, speeds, spin and angle are whole hundredths. What is written is the difference to a guess: speed fades by half in a second and grows with the held keys, a place moves with the mean of the two speeds. Keys are a running count of presses. The exact order and the contexts stand in `walk()` in `replay.js`, about 60 lines.
