"""Audit inputs, physical repairs, symmetry closure and matched probe results."""
from collections import Counter, defaultdict
from hashlib import sha256
from operator import itemgetter
from pathlib import Path
import gzip
import struct
import sys

from lifts import (FRAME, INITIAL, TURN, convert, geo, lift, lift_tables,
                   moves, play, templates)
from prepare import model

HERE = Path(__file__).resolve().parent
GOAL = {bytes(geo.SOLVED[i] for i in r) for r in FRAME}
CORNERS = [i for i in range(72) if i % 9 < 3]
CENTRES = [9*f+j for f in [1, 2, 4, 7] for j in [6, 7, 8]]
NAMES = {convert.move(n): n for n in geo.moves()}
OPP = {m: convert.native[7 - convert.native.index(m%8)] for m in range(16)}
ALL = {p: k for k, p in enumerate(model.moves)}


def fmt(w):
    return ''.join('%x' % m for m in w)


def read_frontier():
    data = gzip.decompress((HERE.parent/'results/long31/long31-cell.end.gz').read_bytes())
    assert sha256(data).hexdigest() == '36bfc58006d3fd73f8127572283793a099cc88fcf1ba47dbeadb1d2d91ced886'
    assert struct.unpack_from('<6I', data) == (0x31465242, 14, 0, 369600, 22, 73203)
    it = iter(struct.iter_unpack('<II', data[24:]))
    slots = set()
    for _ in range(81):
        q, n = next(it)
        for _ in range(n):
            b, c = next(it)
            slots.add((q, c, b))
    assert next(it, None) is None and len(slots) == 73203
    return slots


def corner_tables():
    # Number corners by an all-face BFS. Separately undo each corner
    # arrangement by A turns to recover the relative B key on the stickers.
    def key(s):
        return bytes(s[i] for i in CORNERS)
    pos = {key(geo.SOLVED): 0}
    todo = [geo.SOLVED]
    for s in todo:
        for name in NAMES.values():
            dest = TURN[convert.move(name)](s)
            c = key(dest)
            if c not in pos:
                pos[c] = len(pos)
                todo.append(dest)
    restore = {}
    todo = [INITIAL]
    for p in todo:
        c = key(bytes(geo.SOLVED[i] for i in p))
        if c in restore:
            continue
        restore[c] = itemgetter(*(p.index(i) for i in CENTRES))
        for m in NAMES:
            if convert.native.index(m%8) in geo.A:
                todo.append(bytes(TURN[m](p)))
    assert pos.keys() == restore.keys() and len(pos) == 11520
    return pos, restore


def ordinary(w):
    # Collapse repeated faces, including across a single opposite face.
    stack = []
    for m in w:
        opposite = stack and stack[-1]%8 == OPP[m]
        j = len(stack) - (2 if opposite else 1)
        if j >= 0 and stack[j]%8 == m%8:
            if m == stack[j]:
                stack[j] ^= 8
            else:
                del stack[j]
        else:
            stack.append(m)
    return stack


def check_windows(directory):
    wins = {}
    for line in (directory/'search5.wins').read_text().splitlines():
        *meta, word = line.split()
        i, b, a, d, k, r, t, seam, universal = map(int, meta)
        assert i not in wins and d in (7, 8) and 0 <= k <= 6
        wins[i] = (b, a, d, k, r, t, seam, universal, moves(word))
    return wins


def test_window(state, raw, words, win):
    b, a, width, length, r, t, seam, universal, new = win
    d, h, w = words[b]
    assert 0 <= a <= len(w)-width and new[:a] == w[:a]
    assert bool(seam) == any(a < j < a+width for j in [d, d+h])
    u, v = w[a:a+width], new[a:a+length]
    assert len(new) == len(w)-width+length <= 22
    old = model.step(model.play(model.identity, u), model.rotations[r])
    alt = model.step(model.play(model.identity, v), model.rotations[t])
    assert (old == alt) == bool(universal)
    x = model.play(state, w[:a])
    assert model.step(x, old) == model.step(x, alt)
    # On the recorded frontier the two alignments agree for every hit.
    assert r == t and w[a+width:] == new[a+length:]
    assert play(raw, new) in GOAL and model.play(state, new) in model.frames
    assert play(play(raw, w[:a]), u) == play(play(raw, w[:a]), v)
    assert (play(INITIAL, u) == play(INITIAL, v)) == bool(universal)
    return fmt(u), fmt(v)


def read_rows(directory, prefixes, wins):
    slots = read_frontier()
    pos, restore = corner_tables()
    views, sources, by_state = {}, {}, {}
    groups = defaultdict(list)
    info = []
    direct = {}
    hist, depths, new_hits, simple = Counter(), Counter(), Counter(), set()
    with (directory/'search5.tsv').open() as entries:
        for i, line in enumerate(entries):
            q, c, b, raw, *hits = line.split()
            q, c, b = int(q), int(c), int(b)
            slots.remove((q, c, b))
            raw = bytes(map(int, raw))
            corner = bytes(raw[j] for j in CORNERS)
            assert pos[corner] == c
            cols = restore[corner](raw)
            assert sum((1,2,4,7).index(x) << (2*j) for j,x in enumerate(cols)) == b
            view = bytes(geo.READ(raw))
            assert views.setdefault(q, view) == view
            state = convert.project(raw)
            assert state not in by_state
            by_state[state] = i
            groups[state[24:]].append(i)
            words = {}
            for hit in hits:
                m, d, h, first, w = hit.split(':')
                m, d, h, w = int(m), int(d), int(h), moves(w)
                assert m in prefixes[q] and m not in words
                assert 1 <= d <= 5 and 0 <= h <= 11 and 0 <= len(w)-d-h <= 16
                assert w[0] in (m, m^8) and len(w) in (23,24)
                back = w[0] == (m^8)
                reduced = ([] if back else [m^8]) + w[1:]
                assert len(reduced) <= 23 and play(raw, w) in GOAL
                assert play(play(raw, [m^8]), reduced) in GOAL
                hist[len(w)+9, 8+len(reduced)] += 1
                depths[d-int(back), int(first)] += 1
                short = ordinary(w)
                if len(short) <= 22:
                    assert play(raw, short) in GOAL
                    simple.add(i)
                words[m] = (d, h, w)
            if i in wins:
                win = wins[i]
                u, v = test_window(state, raw, words, win)
                m, a, width, length, r, t, seam, universal, new = win
                d, h, orig = words[m]
                direct[i] = new
                new_hits[len(orig)+9,len(new)+9,seam,universal] += 1
                sources[i] = (m, d, h, fmt(orig), a, u, v, seam, universal)
            info.append((q, c, b, raw, state, set(words)))
    assert not slots and len(set(views.values())) == 4
    assert len(groups) == 68584 and wins.keys() == direct.keys()
    print('bases by number of misses', sorted(Counter(map(len, groups.values())).items()))
    print('seam  (raw, final)', sorted(hist.items()))
    print('entry (cost after eight, first return)', sorted(depths.items()))
    print('simple internal hits',len(simple))
    print('window (raw, final, crossing, universal)',sorted(new_hits.items()))
    print('windows beyond simple',len(direct.keys()-simple))
    return info, groups, by_state, sources, direct, simple


def transport(info, groups, by_state, sources, direct, prefixes, directory):
    # Filter the 576 actions by the actual edge strings of the four q's.
    # Include actions swapping face classes. We only keep a transformed
    # incoming turn if it is an admissible final turn for its new q.
    edges = {row[4][24:36] for row in info}
    applicable = defaultdict(list)
    for k, (p, c) in enumerate(model.group_actions()):
        inv = bytes(p.index(j) for j in model.identity)
        rename = [ALL[model.step(inv, model.step(mv, p))] for mv in model.moves]
        for edge in edges:
            new = bytes(c[edge[j-24]] for j in p[24:36])
            if new in edges:
                applicable[edge].append((k, itemgetter(*p), c+bytes(196), rename))
    closed = [set(row[-1]) for row in info]
    extended = {}
    orbits = set()
    for i, (_, _, _, _, state, mask) in enumerate(info):
        reps = []
        for k, apply, colors, rename in applicable[state[24:36]]:
            x = bytes(apply(state)).translate(colors)
            if x not in by_state:
                continue
            j = by_state[x]
            reps.append(j)
            q = info[j][0]
            closed[j].update(rename[b] for b in mask if rename[b] in prefixes[q])
            if i in direct:
                w = [rename[m] for m in direct[i]]
                assert model.play(x, w) in model.frames and play(info[j][3], w) in GOAL
                # Keep a local source whenever available.
                if j not in extended or (i == j and k == 0) or (
                        j not in direct and (len(w),i,k) < (len(extended[j][2]),*extended[j][:2])):
                    extended[j] = (i, k, w)
        orbits.add(min(reps))
    print('distinct frontier orbits',len(orbits))
    print('conditional last-turn count', sorted(Counter(len(row[-1]) for row in info).items()))
    print('after symmetry',sorted(Counter(map(len,closed)).items()))
    print('contexts covered on raw / symmetry / combined',
          sum(len(v[-1]) for v in info), sum(map(len,closed)),
          sum(8 if i in extended else len(m) for i,m in enumerate(closed)))
    print('unconditional raw / symmetry', len(direct),len(extended))
    def canonical(x):
        return min(model.step(c, model.step(x, p)) for p,c in model.group_actions())
    print('unconditional orbits',len({canonical(info[i][4]) for i in extended}))
    print('unconditional lengths',sorted(Counter(len(w) for _,_,w in extended.values()).items()))
    peak = []
    for label, hits in [('none', set()), ('windows',set(extended)),
                        ('entrance', {i for i,s in enumerate(closed) if len(s)==8}),
                        ('both', {i for i,s in enumerate(closed) if len(s)==8}|set(extended))]:
        counts = Counter(sum(i not in hits for i in block) for block in groups.values())
        print('missing corners',label,sorted(counts.items()))
        peak.append(max(counts))
    print('direct beyond all eight last-turn repairs', sum(len(closed[i])<8 for i in extended))
    with (directory/'repairs.tsv').open('w') as f:
        print('row\tq\tpc\tpackedB\tstickers\tsolution\tsource\tsym\tbeta\td\th\toriginal\toffset\tbefore\tafter\tcrosses\tuniversal',file=f)
        for i,(z,k,w) in sorted(extended.items()):
            q, c, b, raw, state, _ = info[i]
            print(i,q,c,b,''.join(map(str, raw)),fmt(w),z,k,*sources[z],sep='\t',file=f)
    return closed, extended


def check_probe(file, expected_bound=31):
    answers = set()
    lengths = Counter()
    with file.open() as f:
        for line in f:
            digits, text = line.rstrip('\n').split('\t')
            raw = bytes(map(int,digits))
            w = list(map(convert.move,text.split()))
            assert len(w) <= expected_bound and play(raw,w) in GOAL
            assert digits.encode() not in answers
            answers.add(digits.encode())
            lengths[len(w)] += 1
    return answers, lengths


def comparison(directory, t, info, closed, extended):
    ctrl, lengths = check_probe(HERE.parent/'results/mixed31/mixed31-late.tsv')
    assert len(ctrl) == 475 and lengths[31] == 233
    print('previously solved control',len(ctrl),'additional',0)
    nine, _ = check_probe(directory/'probe9.tsv')
    ten, _ = check_probe(directory/'probe10.tsv')
    missing = {}
    for s in (directory/'probe9.log').read_text().splitlines():
        if s.startswith('uncovered '):
            _, a, b, raw = s.split()
            missing[raw.encode()] = a+b
    assert missing.keys() == ten and nine.isdisjoint(ten)
    views = lift_tables(t)
    stats = Counter()
    starts = set()
    with (directory/'comparison.tsv').open('w') as outfile:
        print('row\tbeta\tstart\tranks\tseam\tsymmetric\twindow', file=outfile)
        for i, (q, c, b, raw, state, mask) in enumerate(info):
            digits = bytes(x+48 for x in raw)
            for m in t[q]:
                x = lift(digits, views[q,m])
                assert x not in starts
                starts.add(x)
                label = '9' if x in nine else missing.get(x, 'shortcut')
                stats[label, 'total'] += 1
                flags = [m in mask, m in closed[i], i in extended]
                for v, ok in zip(['seam', 'symmetric', 'window', 'both'], flags + [any(flags)]):
                    stats[label, v] += ok
                if x in missing:
                    print(i,m,x.decode(),label,*map(int,flags),sep='\t',file=outfile)
    assert nine | ten <= starts and len(starts)==8*len(info)
    assert starts == set((directory/'starts.tsv').read_bytes().splitlines())
    print('comparison (total, seam, symmetric, windows, union)')
    for key in ['shortcut','9','99','910']:
        print(key,*(stats[key,j] for j in ['total','seam','symmetric','window','both']))
    print('unique after ten', len(missing.keys()-ten))


def run(directory):
    t = templates(directory/'templates.tsv')
    info, groups, by_state, sources, direct, simple = read_rows(directory, t, check_windows(directory))
    closed, extended = transport(info, groups, by_state, sources, direct, t, directory)
    comparison(directory, t, info, closed, extended)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('run without -O')
    run(Path(sys.argv[1]))
