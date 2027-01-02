"""Cheap tests of candidate phase boundaries for regular FTO.

The TNoodle count uses its fixed orientation. It only rules out a bound
valid for *every* phase-one endpoint, never an adaptive choice of endpoint.
The anchor pilot is a different solver and uses both checkerboards.
"""
from collections import Counter, deque
from hashlib import sha256
from math import comb, factorial
from operator import itemgetter
from pathlib import Path
import ast
import re
import sys

from stickers32 import FACES, SOLVED, frames, moves

ROOT = Path(__file__).resolve().parent
POSITIONS = 31_408_133_379_194_880_000_000


def bfs(start, successors):
    dist = {start: 0}
    queue = deque([start])
    while queue:
        x = queue.popleft()
        for y in successors(x):
            if y not in dist:
                dist[y] = dist[x]+1
                queue.append(y)
    return sorted(Counter(dist.values()).items())


def checkpoint(turns):
    # Follow individual D edge stickers up to cyclic order, and the unordered
    # set of D centre stickers. The opposite colours of the edges are implicit.
    def cyclic(triple):
        j = triple.index(min(triple))
        return triple[j:] + triple[:j]

    def transition(state, dest):
        e, c = state
        return cyclic(tuple(dest[i] for i in e)), tuple(sorted(dest[i] for i in c))

    start = (tuple(range(66, 69)), tuple(range(69, 72)))
    dests = {m: [p.index(i) for i in range(72)] for m,p in turns.items()}
    for m, perm in dests.items():
        assert (transition(start, perm) == start) == (m.rstrip("'") in ("R","L","B","D","U"))
    hist = bfs(start, lambda x: (transition(x,p) for p in dests.values()))
    assert sum(v for _,v in hist) == comb(12,3)**2 * 2 == 96800
    print("D checkpoint distances", hist)
    return hist[-1][0]


def four_faces(turns):
    # Count actual 72-sticker states in the fixed spatial frame.
    actions = [itemgetter(*p) for m,p in turns.items() if m.rstrip("'") in ("R","L","B","D")]
    assert len(actions) == 8
    hist = bfs(SOLVED, lambda x: (bytes(act(x)) for act in actions))
    assert sum(v for _,v in hist) == 933120 and hist[-1] == (11,32)
    print("R,L,B,D only distances", hist)
    return hist[-1][0]


def caps():
    turns = moves()
    first = checkpoint(turns)
    last = four_faces(turns)
    fixed = POSITIONS * 12
    # Three permitted cyclic orders of the D edges, even parity of the other
    # nine. The remaining nine B centres are three groups of three.
    entries = (3*factorial(9)//2) * (factorial(9)//6**3) * 369600 * 11520
    assert entries * 96800 == fixed
    # A shortest transfer to H=<R,L,B,D> must end in U or U'. U and D
    # commute, so a final 2-letter U,D block can lose its D. Preceding
    # blocks are R,L,B singles or U,D blocks (4 choices each at cost 1 or 2).
    for a, b in zip(FACES[:4], reversed(FACES[4:])):
        assert all(turns[a][turns[b][i]] == turns[b][turns[a][i]] for i in range(72))
    x, y = [1], [0]  # x[0] counts the empty prefix
    count = 1
    print("Fixed D checkpoint states", entries, "required middle words", entries//933120)
    for n in range(1, 17):
        count += 2*x[-1]
        x.append(6 if n == 1 else 4*x[-1] + 6*y[-1])
        y.append(4*x[-2] + (4*x[-3] if n >= 2 else 0))
        if n in (9,10,11,14,15,16):
            print("middle cap", n, "words at most", count,
                  "entry coverage at most %.6f%%" % min(100, 100*count*933120/entries))
        if n == 15:
            assert count*933120 < entries
        if n == 9:
            # Phase one may use any moves. Its first opposite-axis block
            # has 4*4 choices at either cost. Subsequent blocks have 3*4.
            ways = [1,16,16*12+16]
            while len(ways) <= 9:
                ways.append(12*(ways[-1]+ways[-2]))
            maximum = sum(ways)*count*933120
            assert maximum < fixed
            print("fixed-frame adaptive 9+9+11 at most", sum(ways), "*", count,
                  "* 933120 =", maximum, "of", fixed, "%.6f%%" % (100*maximum/fixed))
    print("Sum of independent fixed-frame maxima at least", first, "+ 16 +", last,
          "=", first+16+last)
    # All four opposite pairs commute. To enter one checkerboard group the
    # final block has only the other face, in one of two directions. Each
    # previous block has three axis choices and four choices at cost 1 or 2.
    prev, step, words = 0, 8, 1
    for n in range(1,17):
        words += step
        prev, step = step, 12*(prev+step)
        if n in (14,15,16):
            print("direct four-face entrance", n, "words per side at most", words,
                  "one side %.4f%% both sides %.4f%% upper limits" %
                  (min(100, 100*words*933120/POSITIONS), min(100, 200*words*933120/POSITIONS)))


def shortcuts():
    matrix = [ast.literal_eval(s[s.index('['):]) for s in
              (ROOT/'results/matrix.log').read_text().splitlines() if s.startswith('rank ')]
    assert len(matrix) == 12 and matrix == [list(row) for row in zip(*matrix)]
    assert sum(map(sum,matrix)) == POSITIONS
    for bound in (32,31,30,29):
        k = bound-22
        remaining = sum(sum(row[k:]) for row in matrix[k:])
        print("bound", bound, "outside the 23-turn shortcut", remaining,
              "%.6f%%" % (100*remaining/POSITIONS))


def pilot(root):
    actions = {name:itemgetter(*p) for name,p in moves().items()}
    goals = {tuple(SOLVED[i] for i in r) for r in frames()}
    solved = {}
    for tag in ('flex','14+15','15+14','9+9+11','10+9+10','11+11+11',
                'flex30','15+15','10+10+10','flex31','15+16','16+15','10+10+11'):
        caps = [] if tag.startswith('flex') else list(map(int,tag.split('+')))
        budget = {'flex':29, '11+11+11':29, 'flex30':30, 'flex31':31}.get(tag, sum(caps))
        depth = min(11, caps[0]) if caps else 11
        fmt = {0: "Flexible", 2: "Two", 3: "Three"}[len(caps)]
        label = fmt + (str(tuple(caps)) if caps else "")
        log = (root/(tag+'.log')).read_text()
        assert log.splitlines()[0] == f'bound {budget} depth {depth} cap 32 policy {label}'
        assert ('draws 4096 seed 290101 outside 4037 ' in log or
                'draws 4037 all-file outside 4037 ' in log)
        visits, hits, total = map(int,re.search(r'tested (\d+) endpoints, solved (\d+)/(\d+)',log).groups())
        raw = (root/(tag+'.tsv')).read_bytes()
        seen = set()
        for line in raw.decode().splitlines():
            digits, *word = line.split()
            assert len(digits) == 72 and digits not in seen and 0 < len(word) <= budget
            seen.add(digits)
            x = tuple(map(int,digits))
            for m in word:
                x = actions[m](x)
            assert x in goals
        solved[tag] = seen
        misses = {line.split()[3] for line in log.splitlines() if line.startswith('uncovered ')}
        assert len(seen) == hits and len(seen)+len(misses) == total == 4037
        assert seen.isdisjoint(misses) and seen | misses == solved['flex']
        print(tag, "budget", budget, "visits", visits, "replayed", hits, "open", len(misses),
              "sha256", sha256(raw).hexdigest())
    for other in ('14+15','11+11+11'):
        print("common misses 15+14 and", other, len(solved['flex']-solved['15+14']-solved[other]))


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Run with assertions enabled')
    shortcuts()
    caps()
    if len(sys.argv) == 2:
        pilot(Path(sys.argv[1]))
