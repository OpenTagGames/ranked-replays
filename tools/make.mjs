/* node tools/make.mjs <folder with the games' own files> <ids.json> <out folder> <name of the pack> : one pack and its part of the index.
   ids.json: {"<file without ending>": [public number, {place: lasting number}]}. The own files hold chat and account ids; they are only read. */
import fs from 'node:fs'; import path from 'node:path'; import { gunzipSync } from 'node:zlib'; import { pack, unpack } from '../docs/lib/replay.js'; import { clean, Unknown } from './strip.mjs';
const [from, idFile, to, name] = process.argv.slice(2), ids = JSON.parse(fs.readFileSync(idFile)), out = fs.openSync(path.join(to, name + '.part'), 'w'), rows = [], bad = [], unknown = new Map();
const hidden = new Set(fs.readFileSync(new URL('nameout.txt', import.meta.url), 'utf8').split('\n').map((l) => +l.split('#')[0]).filter(Boolean)); let at = 0, checked = 0;
for (const f of Object.keys(ids).sort()) {
  const file = path.join(from, f + '.ndjson.gz'); let raw; if (!fs.existsSync(file)) { bad.push([f, 'no file']); continue; }
  try { raw = gunzipSync(fs.readFileSync(file)).toString().trimEnd().split('\n').map((l) => JSON.parse(l)); } catch (e) { bad.push([f, 'cannot be read']); continue; }
  let game; try { game = clean(raw, ids[f][0], ids[f][1], hidden); } catch (e) { if (!(e instanceof Unknown)) throw e; unknown.set(e.message, (unknown.get(e.message) ?? 0) + 1); continue; }
  const b = await pack(game);
  if (rows.length % 40 === 0) { checked++; if (JSON.stringify(await unpack(b)) !== JSON.stringify(game)) throw new Error('not the same after unpacking: ' + ids[f][0]); }
  const { meta, day, map } = game.head; fs.writeSync(out, b);
  rows.push([ids[f][0], day, meta.mapName, meta.mapType, Math.round(meta.duration / 1000), meta.teams.red.score, meta.teams.blue.score, at, b.length, meta.players.map((p) => [p.displayName, p.number, p.team, p.before?.skill ?? null, p.after?.skill ?? null, p.after?.tier ?? null, p.after?.subTier ?? null]), meta.voided ? 1 : 0]); at += b.length;
}
fs.closeSync(out);
// something new in the files: name all of it and hand out nothing
if (unknown.size) { fs.rmSync(path.join(to, name + '.part')); console.log('UNKNOWN', JSON.stringify([...unknown])); process.exit(3); }
 fs.renameSync(path.join(to, name + '.part'), path.join(to, name)); fs.writeFileSync(path.join(to, name + '.json'), JSON.stringify(rows)); console.log(JSON.stringify({ name, games: rows.length, bytes: at, checked, bad: bad.length }));
