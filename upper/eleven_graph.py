"""Read stdout of eleven_graph.rs on stdin. Identify the J11 witnesses."""
import re
import sys
from pathlib import Path
from convert import project
from sym import generators


def centres(s):
    return s[36:45]+s[51:54]


def frames():
    identity = bytes(range(60))
    queue = [(identity, identity, [])]
    seen = {(identity, identity)}
    for p, c, w in queue:
        yield p, c, w
        for k, (q, d, _, _) in enumerate(generators[:5]):
            y = bytes(p[i] for i in q), bytes(d[i] for i in c)
            if y not in seen:
                seen.add(y)
                queue.append((*y, [k]+w))


def witness(t):
    data = (Path(__file__).resolve().parents[1]/'lean/Fto/JoinData11.lean').read_text()
    reps = [(r, bytes.fromhex(x)[::-1]) for r, x in
            re.findall(r'def (row\d+) : Row := ⟨0x([a-f0-9]+),', data)]
    rings = bytes.fromhex('221e1d201a18211f1c231b19')[::-1]
    for p, c, w in frames():
        for r, x in reps:
            s = bytes(c[x[i]] for i in p)
            if centres(s) != centres(t):
                continue
            d = []
            for f in range(4):
                ring = rings[3*f:3*f+3]
                image = bytes(t[s.index(i)] for i in ring)
                if image not in ring+ring:
                    break
                d.append(ring.index(image[0]))
            if len(d) == 4:
                return r, w, d
    raise ValueError('no J11 witness')


for line in sys.stdin:
    slot, raw = line.split()
    s = project(list(map(int, raw)))
    print(slot, centres(s)[::-1].hex(), s[24:36][::-1].hex(), witness(s))
