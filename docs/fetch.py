#!/usr/bin/env python3
"""Fetches all packs of the ranked replays and unpacks them into single replay files. Python 3, nothing to install.

    python3 fetch.py                         everything into ./replays
    python3 fetch.py --player "some name"    only the games of one player
    python3 fetch.py --month 2026-12         only one month
    python3 fetch.py --packs-only            only load the packs, do not unpack
    python3 fetch.py --plain                 .ndjson instead of .ndjson.gz (about 8 times as large)

Run it again at any time: what is there already is left alone, a pack cut off in the middle goes on where it stopped.
replay.py has to lie beside this file. In a clone of the repository the packs of the clone are used."""
import argparse, gzip, json, multiprocessing, os, re, sys, urllib.request

SITE = 'https://opentaggames.github.io/ranked-replays/'
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, 'tools')]
from replay import COLUMNS, unpack


def ask(url, at=0):
    return urllib.request.urlopen(urllib.request.Request(url, headers={'Range': f'bytes={at}-'} if at else {}), timeout=60)


def load(url, to, size):
    """one file, going on where an earlier try stopped"""
    if os.path.exists(to) and os.path.getsize(to) == size:
        return
    part = to + '.part'
    at = os.path.getsize(part) if os.path.exists(part) else 0
    if at > size:
        at = 0
    if at < size:
        with ask(url, at) as a, open(part, 'ab' if a.status == 206 else 'wb') as f:
            while block := a.read(1 << 20):
                f.write(block)
    if os.path.getsize(part) != size:
        sys.exit(f'{os.path.basename(to)} is not complete. Run this again.')
    os.replace(part, to)


def name_of(row):
    slug = re.sub(r'[^a-z0-9]+', '-', row['map'].lower()).strip('-')
    return f"{row['day']}-{slug}-{row['game']}.ndjson"


def one(job):
    """one game: the piece of the pack, written in the game's own file format"""
    pack, at, size, to = job
    with open(pack, 'rb') as f:
        f.seek(at)
        game = unpack(f.read(size))
    head = game['head']
    lines = [[0, 'recorder-metadata', {**head['meta'], 'uuid': f"game-{head['game']}"}], [0, 'map', {**head['map'], 'splats': []}], *game['lines']]
    data = ''.join(json.dumps(line, separators=(',', ':'), ensure_ascii=False) + '\n' for line in lines).encode()
    with open(to + '.part', 'wb') as f:
        f.write(gzip.compress(data, 6, mtime=0) if to.endswith('.gz') else data)
    os.replace(to + '.part', to)


def main():
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument('folder', nargs='?', default='replays')
    a.add_argument('--player')
    a.add_argument('--month')
    a.add_argument('--packs-only', action='store_true')
    a.add_argument('--plain', action='store_true')
    a.add_argument('--site', default=SITE)
    o = a.parse_args()
    packs_dir, games_dir = os.path.join(o.folder, 'packs'), os.path.join(o.folder, 'games')
    os.makedirs(packs_dir, exist_ok=True)
    os.makedirs(games_dir, exist_ok=True)
    local = os.path.join(HERE, '..', 'docs') if os.path.exists(os.path.join(HERE, '..', 'docs', 'set.json')) else None
    if local:
        with open(os.path.join(local, 'set.json')) as f:
            have = json.load(f)
    else:
        with ask(o.site + 'set.json') as f:
            have = json.load(f)
    packs = [p for p in have['packs'] if not o.month or p['first'][:7] <= o.month <= p['last'][:7]]
    total = sum(p['bytes'] + p['list'] for p in packs)
    print(f"{have['games']:,} of {have['total']:,} replays are ready. {len(packs)} packs, {total / 1e6:,.1f} MB" + (' (in your clone).' if local else ' to have on disk.'))
    count = 0
    with multiprocessing.Pool() as pool:
        for i, p in enumerate(packs):
            paths = []
            for end, size in (('.rrp', p['bytes']), ('.rrp.json', p['list'])):
                if local:
                    paths.append(os.path.join(local, 'replays', p['name'] + end))
                else:
                    paths.append(os.path.join(packs_dir, p['name'] + end))
                    load(f"{o.site}replays/{p['name']}{end}", paths[-1], size)
            if o.packs_only:
                print(f"pack {i + 1} of {len(packs)}: {p['name']}", flush=True)
                continue
            with open(paths[1]) as f:
                rows = [dict(zip(COLUMNS, r)) for r in json.load(f)]
            rows = [r for r in rows if (not o.month or r['day'].startswith(o.month)) and (not o.player or any(x[0].lower() == o.player.lower() for x in r['players']))]
            jobs = [(paths[0], r['at'], r['size'], os.path.join(games_dir, name_of(r) + ('' if o.plain else '.gz'))) for r in rows]
            count += len(jobs)
            pool.map(one, [j for j in jobs if not os.path.exists(j[3])])
            print(f"pack {i + 1} of {len(packs)}: {p['name']}, {count:,} games unpacked so far", flush=True)
    print(f'Done: {count:,} games in {games_dir}' if not o.packs_only else f'Done: packs in {packs_dir if not local else os.path.join(local, "replays")}')


if __name__ == '__main__':
    main()
