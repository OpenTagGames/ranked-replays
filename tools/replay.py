"""Reads the public replays. Standard library only.
from replay import games, unpack
for row in games('2026-11'): print(row['game'], row['map'])      # the index of a pack
game = unpack(row['bytes']())                                    # {'head': ..., 'lines': [[milliseconds, kind, data], ...]}"""
import copy, gzip, json, struct

HUNDREDTHS, KEYS = {'rx', 'ry', 'lx', 'ly', 'a', 'ra'}, {'up', 'down', 'left', 'right'}
ORDER = ['up', 'down', 'left', 'right', 'lx', 'ly', 'a', 'rx', 'ry', 'ra']
SPEED = {'rx': 'lx', 'ry': 'ly', 'ra': 'a'}


class Reader:
    def __init__(self, b, at):
        self.b, self.p, self.range, self.code, self.m = b + bytes(8), at + 5, 2 ** 32 - 1, int.from_bytes((b + bytes(8))[at + 1:at + 5], 'big'), {}

    def bit(self, p, i):
        bound = (self.range >> 11) * p[i]
        if self.code < bound:
            self.range = bound
            p[i] += (2048 - p[i]) >> 4
            r = 0
        else:
            self.code -= bound
            self.range -= bound
            p[i] -= p[i] >> 4
            r = 1
        while self.range < 1 << 24:
            self.range <<= 8
            self.code = self.code << 8 | self.b[self.p]
            self.p += 1
        return r

    def number(self, name, context=0):
        p = self.m.get((name, context)) or self.m.setdefault((name, context), [1024] * (64 + 41 * 8))
        n = 1
        for _ in range(6):
            n = n * 2 + self.bit(p, n)
        n -= 64
        if n < 2:
            return n
        r = node = 1
        for _ in range(n - 1):
            g = self.bit(p, 64 + n * 8 + node) if node < 8 else self.bit([1024], 0)
            r, node = r * 2 + g, node * 2 + g
        return r

    def symbol(self, name, context, bits):
        p = self.m.get((name, context)) or self.m.setdefault((name, context), [1024] * (1 << bits))
        n = 1
        for _ in range(bits):
            n = n * 2 + self.bit(p, n)
        return n - (1 << bits)


def cut(v, by):
    return v // by if v >= 0 else -(-v // by)


def push(last, key):
    on = lambda k: int(last.get(k, 0) > 0)
    return on('right') - on('left') if key == 'lx' else on('down') - on('up')


def guess(s, key, dt, now, t):
    old = s['last'].get(key, 0)
    if key in SPEED:
        k = SPEED[key]
        return old + cut((s['before'].get(k, 0) + now.get(k, s['last'].get(k, 0))) * dt, 2000)
    v = old - cut(old * dt, 2000) + cut(old * dt * dt, 8000000)
    if key != 'a':
        done = s['done'][key] + s['held'][key] * (t - s['since'][key])
        way = (done > 0) - (done < 0)
        if way and old * way < 250:
            v += cut(150 * done, 1000)
            v = 250 * way if v * way > 250 else v
    return v


def unpack(b):
    assert b[:4] == b'RRP1', 'not a packed replay'
    n = struct.unpack('<I', b[4:8])[0]
    head, c = json.loads(gzip.decompress(b[8:8 + n])), Reader(b, 8 + n)
    orders = [[k for k in s if k not in ORDER] + [k for k in ORDER if k in s] for s in head['sets']]
    states, odd, lines, t, last_kind, late = {}, iter(head['odd']), [], 0, 0, 0
    due = lambda i: int(t - (states[i]['seen'] if i in states else 0) > 235)
    for _ in range(head['lines']):
        step = c.number('time', last_kind * 8 + late)
        t += step
        late = late if step < 9 else 1 if step < 20 else 2 if step < 40 else 3
        last_kind = c.symbol('kind', last_kind, 5)
        kind = head['kinds'][last_kind]
        loose = kind == 'object'
        if kind != 'p' and not loose:
            lines.append([t, kind, copy.deepcopy(head['words'][kind][c.number('word ' + kind)])])
            continue
        many = 1 if loose else c.number('count', (step >= 9) + due(1) * 2 + due(5) * 4)
        data, who = [], 0
        for _ in range(many):
            i = c.number('loose') - 9 if loose else c.number('player', min(who, 31) * 4 + due(who + 1) * 2 + (step < 9))
            who = who if loose else i
            s = states.setdefault(('loose', i) if loose else i, {'last': {}, 'done': {'lx': 0, 'ly': 0}, 'since': {'lx': 0, 'ly': 0}, 'at': {}, 'was': {}, 'count': 0, 'seen': 0})
            n = c.number('loose set' if loose else 'set', min(17, (t - s['seen'] + 4) // 16) * 2 + (many > 3))
            last, count, now, r = s['last'], s['count'], {}, {'id': i, **dict.fromkeys(head['sets'][n])}
            s['held'] = {k: push(last, k) for k in ('lx', 'ly')}
            s['before'] = dict(last)
            for q in orders[n]:
                fine, old, dt = q in HUNDREDTHS, last.get(q, 0), min(t - s['at'].get(q, t), 1000)
                near = 0 if dt <= 20 else 1 if dt <= 60 else 2 if dt <= 150 else 3 if dt <= 260 else 4
                u = c.number(q, near * 5 + s['was'].get(q, 0) if fine else 0)
                if u < 4:
                    r[q] = [None, False, True][u] if u < 3 else next(odd)
                    if q in ORDER:
                        last[q], s['at'][q] = int((r[q] * 100 + .5) // 1) if type(r[q]) in (int, float) else 0, t
                    continue
                u -= 4
                expected = guess(s, q, dt, now, t) if fine else old
                if q in KEYS:
                    v = 0
                    if u:
                        same, z = (u - 1) % 2, (u - 1) // 2
                        size = (-(z + 1) // 2 if z % 2 else z // 2) + count + 1
                        v = size if (old > 0) == (same == 1) else -size
                    s['count'] = max(s['count'], abs(v))
                else:
                    v = (-(u + 1) // 2 if u % 2 else u // 2) + expected
                r[q] = v if not fine else v // 100 if v % 100 == 0 else v / 100
                if fine:
                    d = abs(v - expected)
                    s['was'][q] = 0 if d == 0 else 1 if d < 3 else 2 if d < 12 else 3 if d < 60 else 4
                last[q] = now[q] = v
                s['at'][q] = t
                if q in ('rx', 'ry'):
                    s['seen'] = t
            for k in ('lx', 'ly'):
                s['done'][k] = 0 if k in now else s['done'][k] + s['held'][k] * (t - s['since'][k])
                s['since'][k] = t
            data.append(r)
        lines.append([t, kind, data[0] if loose else data])
    return {'head': {k: v for k, v in head.items() if k not in ('kinds', 'sets', 'words', 'odd', 'lines')}, 'lines': lines}


COLUMNS = ['game', 'day', 'map', 'mode', 'seconds', 'red', 'blue', 'at', 'size', 'players', 'voided']


def games(pack):
    """the games of a pack, for example games('replays/2026-11-1'): reads <pack>.rrp.json; row['bytes']() reads the game itself"""
    for r in json.load(open(pack + '.rrp.json')):
        row = dict(zip(COLUMNS, r))

        def read(at=row['at'], size=row['size']):
            with open(pack + '.rrp', 'rb') as f:
                f.seek(at)
                return f.read(size)
        yield {**row, 'bytes': read}
