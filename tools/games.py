#!/usr/bin/env python3
"""Takes one player's ranked games out of the monthly zips. Python 3, nothing to install.

    python3 games.py --player "some name"                    in an unpacked month, or in a folder with zips
    python3 games.py --player "some name" *.zip              from the zips as they were downloaded
    python3 games.py --player "some name" --to my-games      into another folder

It writes one .rrp file for each game and a games.csv that lists them. The replay viewer opens the .rrp files:
https://opentaggames.github.io/replay-viewer/"""
import argparse, csv, glob, io, os, re, sys, zipfile


class Month:
    """a zip, or the folder that comes out of it"""
    def __init__(self, path):
        self.path, self.zip = path, None
        if os.path.isfile(path):
            self.zip = zipfile.ZipFile(path)
            self.top = next(n for n in self.zip.namelist() if n.endswith('/games.csv'))[:-9]

    def read(self, name):
        if self.zip:
            return self.zip.read(self.top + name)
        with open(os.path.join(self.path, *name.split('/')), 'rb') as f:
            return f.read()


def places(given):
    """what was named; else the month this file lies in; else the zips or unpacked months here"""
    here = os.path.dirname(os.path.abspath(__file__))
    for d in given or [here, os.getcwd()]:
        if os.path.isfile(d) or os.path.isfile(os.path.join(d, 'games.csv')) and os.path.isdir(os.path.join(d, 'replays')):
            found = [d]
        else:
            at = os.path.join(glob.escape(d), 'ranked-replays-20*')
            found = sorted(glob.glob(at + '.zip')) or sorted(os.path.dirname(f) for f in glob.glob(os.path.join(at, 'games.csv')))
        yield from found
        if found and not given:
            return


def names(row):
    return [n.strip() for k in ('red_players', 'blue_players') for n in row[k].split('; ')]


def main():
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument('months', nargs='*', metavar='zip or folder')
    a.add_argument('--player', required=True)
    a.add_argument('--to', help='folder for the games')
    o = a.parse_args()
    who = o.player.strip().lower()
    to = o.to or (re.sub(r'[^\w-]+', '-', o.player).strip('-') or 'player') + '-games'
    months, mine, columns, near = list(dict.fromkeys(places(o.months))), [], None, set()
    if not months:
        sys.exit('No month was found here. Name a zip or an unpacked folder at the end of the line.')
    for path in months:
        try:
            m = Month(path)
            table = csv.DictReader(io.StringIO(m.read('games.csv').decode('utf-8-sig'), newline=''))
            for row in table:
                if any(n.lower() == who for n in names(row)):
                    data = m.read(row['file'])
                    os.makedirs(to, exist_ok=True)
                    with open(os.path.join(to, row['file'].split('/')[-1]), 'wb') as f:
                        f.write(data)
                    mine.append(row)
                else:
                    near.update(n for n in names(row) if who in n.lower())
            columns = table.fieldnames
        except (OSError, StopIteration, KeyError, zipfile.BadZipFile) as e:
            sys.exit(f'{path} could not be read ({e}). Please download it again.')
    if not mine:
        sys.exit(f'No game of "{o.player}" is in {len(months)} {"month" if len(months) == 1 else "months"}.' + (' Names like it: ' + ', '.join(sorted(near)[:20]) if near else ''))
    with open(os.path.join(to, 'games.csv'), 'w', encoding='utf-8-sig', newline='') as f:
        t = csv.DictWriter(f, columns)
        t.writeheader()
        t.writerows(mine)
    print(f'{len(mine):,} {"game" if len(mine) == 1 else "games"} of {o.player} in {os.path.abspath(to)}')


if __name__ == '__main__':
    main()
