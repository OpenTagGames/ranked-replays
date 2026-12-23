/* node tools/compare.mjs <folder with own files> <ids.json> <pack> [how many]: takes games out of a pack and holds every value against the original file. */
import fs from 'node:fs'; import path from 'node:path'; import { gunzipSync } from 'node:zlib'; import { unpack } from '../docs/lib/replay.js';
const [from, idFile, pack, many = '200'] = process.argv.slice(2), ids = JSON.parse(fs.readFileSync(idFile)), rows = JSON.parse(fs.readFileSync(pack + '.json')), all = fs.readFileSync(pack), file = new Map(Object.entries(ids).map(([f, v]) => [v[0], f]));
let values = 0, games = 0; const fault = (g, what) => { throw new Error(`game ${g}: ${what}`); }, step = Math.max(1, Math.floor(rows.length / +many));
for (let i = 0; i < rows.length && games < +many; i += step) {
  const r = rows[i], raw = gunzipSync(fs.readFileSync(path.join(from, file.get(r[0]) + '.ndjson.gz'))).toString().trimEnd().split('\n').map((l) => JSON.parse(l)), { head, lines } = await unpack(all.subarray(r[7], r[7] + r[8])); let at = 0;
  const text = JSON.stringify({ head, lines }), secret = new Set();
  for (const l of raw) { if (l[1] === 'chat' && l[2].message?.length > 12) secret.add(l[2].message); if (l[1] === 'p') for (const o of l[2]) for (const k of ['userId', 'sessionId']) if (o[k]) secret.add(o[k]); }
  for (const k of ['uuid', 'gameId', 'serverHostname']) secret.add(raw[0][2][k]); for (const s of secret) if (text.includes(JSON.stringify(s).slice(1, -1))) fault(r[0], 'something that must be out is in');
  for (const [t, kind, d] of lines) {
    const fits = (o, n) => (o && typeof o === 'object' ? Object.entries(n).every(([k, v]) => o[k] === v || (k === 'name' && v === `Player ${ids[file.get(r[0])][1][n.id]}`)) : o === n);
    const same = (l) => l[0] === t && l[1] === kind && (Array.isArray(d) ? Array.isArray(l[2]) && d.every((n) => (l[2].some((o) => o.id === n.id && o.x === n.x && o.y === n.y && fits(o, n)))) : fits(l[2], d));
    while (at < raw.length && !same(raw[at])) at++; if (at === raw.length) fault(r[0], `no line like ${JSON.stringify([t, kind, d]).slice(0, 200)}`); at++; values += Array.isArray(d) ? d.reduce((a, o) => a + Object.keys(o).length, 0) : 1;
  }
  // nothing lost: every place, speed and key of the original is there
  const count = (L) => { let n = 0; for (const [, k, d] of L) if (k === 'p') for (const o of d) for (const q of ['rx', 'ry', 'lx', 'ly', 'a', 'ra', 'up', 'down', 'left', 'right', 'flag', 'dead']) if (q in o) n++; return n; }; if (count(lines) !== count(raw)) fault(r[0], 'values are missing');
  for (const p of raw[0][2].ranked_data.players) { const place = raw[0][2].players.find((q) => q.userId === p.userId)?.id, q = head.meta.players.find((x) => x.id === place); if (q && (q.before.skill !== p.preGameRating?.skill || q.after.skill !== p.postGameRating?.skill)) fault(r[0], 'a rating'); }
  games++;
}
console.log(`${games} games, ${values} values equal to the originals`);
