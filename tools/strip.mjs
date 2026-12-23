/* What stays of a game's own file: a list of what may stay. A field that stands on no list stops the run and is named.
   clean(lines, public number, {place: lasting number}, Set of numbers whose name must not be shown) gives the game for pack(). */
const S = (s) => new Set(s.split(' '));
const PLAYER = S('id name team flag potatoFlag clutchFlag dead jukeJuice grip speed tagpro bomb up down left right rx ry lx ly a ra ms ac den directSet score s-tags s-pops s-grabs s-returns s-captures s-drops s-support s-hold s-prevent s-powerups skill tier subTier');
const PLAYER_OUT = S('sessionId userId auth flair degree playTime tagcoins points newPlayer afk pending important selfDestructSoon oscore dscore s-flaccids s-handoffs s-goodHandoffs');
const LINES = { mapupdate: S('x y v'), time: S('time state'), score: S('r b'), spawn: S('x y t w'), splat: S('x y t temp'), bomb: S('x y type'), object: S('id type rx ry lx ly a ra draw'), end: S('winner ranked isMercy'), playerLeft: null, removeQuitter: null };
const LINES_OUT = S('chat replayPlayerMessage connect clientInfo teamNames spectators groupId arrivedInGame id postGameStats');
const META = S('duration finished mapName mapType gameMode private maptest ranked minigame voided winner started teams players ranked_data'), META_OUT = S('uuid serverName serverHostname serverPort gameId follow');
const NONE = new Set(), WINNER = S('red blue tie');
export class Unknown extends Error {}
const DEEP = S('teams players ranked_data preGameRating postGameRating');
function only(where, d, keep, out = NONE) {
  const r = {};
  for (const k in d) {
    if (keep.has(k)) { if (d[k] !== null && typeof d[k] === 'object' && !DEEP.has(k)) throw new Unknown(`${where}.${k} is not a plain value`); r[k] = d[k]; } else if (!out.has(k)) throw new Unknown(`${where}: ${k}`);
  }
  return r;
}
/* no text where a number, yes or no is expected */
function plain(where, r, words = NONE) { for (const k in r) if (typeof r[k] === 'string' && !words.has(k) && !/^-?\d+(\.\d+)?$/.test(r[k])) throw new Unknown(`${where}.${k} holds text`); return r; }
const NAME = S('name'), WIN = S('winner'), TYPE = S('type');
export function clean(lines, game, numbers, hidden = NONE) {
  if (lines[0][1] !== 'recorder-metadata') throw new Unknown('the first line is not the metadata');
  const lasting = (i) => numbers[i] ?? 0, shown = (i, name) => (!lasting(i) || hidden.has(lasting(i)) ? `Player ${lasting(i)}` : name);
  const { teams, players, ranked_data, started, ...m } = only('metadata', lines[0][2], META, META_OUT), day = new Date(started).toISOString().slice(0, 10), midnight = Date.parse(day);
  if (!/^(ctf|nf)$/.test(m.mapType)) throw new Unknown('map type');
  const data = only('ranked_data', ranked_data, S('season rankedGameMode players teams'), S('rankedId region voidOccurredAt')), rated = new Map();
  for (const p of data.players) rated.set(p.userId, only('rated player', p, S('userId preGameRating postGameRating disconnected')));
  const rating = (r) => (r ? plain('rating', only('rating', r, S('skill tier subTier'))) : null), clock = (v) => (typeof v === 'number' ? v - started + midnight : null);
  const who = players.map((p) => { only('metadata player', p, S('id team displayName joined left finished userId')); const r = rated.get(p.userId) ?? {}; return { id: p.id, team: p.team, displayName: shown(p.id, p.displayName), number: lasting(p.id), joined: clock(p.joined), left: clock(p.left), finished: p.finished, before: rating(r.preGameRating), after: rating(r.postGameRating), disconnected: r.disconnected ?? null }; });
  const side = (t) => ({ name: t === 'red' ? 'Red' : 'Blue', score: only('team', teams[t], S('name score')).score }), chance = (t) => plain('chance', only('chance', data.teams[t], S('averageSkill winProbability')));
  const meta = { ...m, started: midnight, teams: { red: side('red'), blue: side('blue') }, players: who, season: data.season, rankedGameMode: data.rankedGameMode, chance: { red: chance('red'), blue: chance('blue') } };
  const out = []; let map = null;
  for (const [t, kind, d] of lines.slice(1)) {
    if (LINES_OUT.has(kind)) continue;
    if (kind === 'p') {
      const all = [];
      for (const o of d) { const { id, ...q } = plain('p', only('p', o, PLAYER, PLAYER_OUT), NAME); if ('name' in q) q.name = shown(id, q.name); if (Object.keys(q).length) all.push({ id, ...q }); }
      if (all.length) out.push([t, 'p', all]);
    } else if (kind === 'map') {
      if (map) throw new Unknown('two maps'); for (const k in d) if (!/^(tiles|info|splats|id)$/.test(k)) throw new Unknown(`map: ${k}`);
      for (const row of d.tiles) for (const v of row) if (!Number.isFinite(+v)) throw new Unknown('tile'); map = { info: only('map info', d.info, S('name author gameMode')), tiles: d.tiles };
    } else if (kind === 'playerLeft' || kind === 'removeQuitter') { if (!Number.isInteger(d)) throw new Unknown(`${kind} is not a number`); out.push([t, kind, d]); } else {
      if (!Object.hasOwn(LINES, kind)) throw new Unknown(`line ${kind}`);
      const one = (x) => { const r = plain(kind, only(kind, x, LINES[kind]), kind === 'object' ? TYPE : WIN); if (kind === 'object' && (Object.keys(r)[0] !== 'id' || ('type' in r && r.type !== 'marsball'))) throw new Unknown('object type'); if (typeof r.winner === 'string' && !WINNER.has(r.winner)) throw new Unknown('winner'); return r; }; out.push([t, kind, Array.isArray(d) ? d.map(one) : one(d)]);
    }
  }
  if (!map) throw new Unknown('no map'); return { head: { format: 'ranked replay 1', game, day, meta, map }, lines: out };
}
