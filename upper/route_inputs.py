"""Export native moves, target rings and centre representatives for route_audit.rs.

Run from the repository root. Every move is a face turn followed by a
free frame change fixing the chosen reference corner. A target includes
all 81 cyclic relabellings, with its family checked in both directions.
"""
import re
from hashlib import sha256

from route_page import TIP, IDENTITY, SITES, GROUP, SRC, bases, tip_image
from convert import initial, apply, faces, native, rows, move, project
from join_data import A, moved
from stabilize import DATA, transform
from ring_targets import RINGS
from seed_graph import ROOT, TRIPLES, SITES as EDGE_ORDER

EDGE = list(range(24,36))
AE = EDGE + A
TR = bytes(SITES.index(36+3*native[f]+j) for f in (1,2,4,7) for j in range(3))


def steps():
    for m in range(16):
        f = 4+m//2 if m < 8 else 7-m//2
        j = move(faces[f]+("'" if m%2 else ""))
        p, = [apply(rows[j],r) for r in rows[16:] if all(rows[j][r[i]] == i for i in range(4))]
        assert sorted(p) == list(IDENTITY)
        pc = tip_image(p,TIP[0])
        assert pc == tip_image(p,TIP[1])
        # Work on solver-ordered tips, while all values on the 24 fixed
        # sites use their native labels.
        def convert(x):
            return bytes(TR.index(x[i]) for i in TR)
        yield tip_image(p,AE) + convert(pc) + convert(tip_image(p,SITES))


def targets():
    exact = {}
    for word in (DATA/'destinations.log').read_text().splitlines():
        label, _, digits, *turns = word.split()
        u = initial
        for m in turns:
            u = apply(u,rows[move(m)])
        assert u == project(list(map(int,digits)))
        short = (526334 >> int(label)) & 1
        for g in GROUP:
            t = transform(g,u)
            for e in range(81):
                t1 = apply(moved(t,e),AE)
                assert exact.setdefault(t1,short) == short
    assert len(exact) == 5520*81
    # Invert the symmetry action on all 27 normalized ring families.
    # The two catalogues must agree exactly, including the short flag.
    reverse = {}
    for g,(p,c) in GROUP.items():
        src = p(IDENTITY)
        ren = bytes(c.index(i) for i in range(60)) + bytes(196)
        reverse[g] = bytes(RINGS.index(src.index(i)) for i in AE),ren
    reached = set()
    for values,(shape,_) in bases().items():
        b = bytes(values)
        for p,c in reverse.values():
            t = apply(b,p).translate(c)
            assert exact[t] == int(1 <= shape <= 11)
            reached.add(t)
    assert reached == exact.keys()
    return exact


def main():
    text = (SRC/'CentreData.lean').read_text()
    reps = int(re.search('def reps : Nat := (0x[0-9a-f]+)',text)[1],16).to_bytes(1396*12,'little')
    table = targets()
    raw = bytearray(b'FTR1'+bytes(EDGE_ORDER)+bytes(sum((list(t) for t in TRIPLES),[]))+reps)
    raw += b''.join(steps())
    for t,f in sorted(table.items()):
        raw += t + bytes([f])
    print('patterns',len(table),'short',sum(table.values()),'steps',16,
          'sha256',sha256(raw).hexdigest())
    (ROOT/'data/upper/route-map.bin').write_bytes(raw)


if __name__ == '__main__':
    main()
