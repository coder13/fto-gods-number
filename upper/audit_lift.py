"""Export native actions for audit_lift.rs. Run from upper/ after route_inputs.py."""
from hashlib import sha256
from route_inputs import AE, EDGE_ORDER, TRIPLES, GROUP, SITES, TIP, TR, steps
from convert import native, rows, faces, move, initial
from seed_graph import ROOT
from audit_headers import columns

DATA = ROOT/'data/upper'
A = [36+native[f] for f in (0,3,5,6)]
B = [36+native[f] for f in (1,2,4,7)]
sites = EDGE_ORDER + [36+3*(a-36)+j for a in A for j in range(3)]
tips = [[t[i] for i in TR] for t in [*TIP,SITES]]
identity = bytes(range(60))


def gather(p, t):
    return bytes(t.index(p[i]) for i in t)


def main():
    assert __debug__
    route = (DATA/'route-map.bin').read_bytes()
    print('route-map.bin',sha256(route).hexdigest())
    assert route[:28] == b'FTR1'+bytes(EDGE_ORDER)+bytes(sum(TRIPLES,()))
    pos = 28+1396*12
    assert route[pos:pos+16*48] == b''.join(steps())
    raw = bytearray()
    raw.extend(AE.index(i) for i in sites)
    raw.extend(EDGE_ORDER+A)
    for p in rows[16:]:
        raw += gather(p,sites)
        b = gather(p,tips[2])
        assert all(gather(p,t) == b for t in tips)
        raw += b
    for f in (0,3,5,6):
        p = rows[move(faces[f])]
        assert all(gather(p,t)==gather(p,tips[2]) for t in tips)
        raw += gather(p,sites)
    for (r,k),(perm,c) in sorted(GROUP.items()):
        if r:
            continue
        p = perm(identity)
        assert bytes(perm(initial)).translate(c)==initial
        assert gather(p,tips[0]) == gather(p,tips[2])
        raw += gather(p,sites)
        raw += bytes(EDGE_ORDER.index(c[i]) for i in EDGE_ORDER)
        raw += bytes(A.index(c[i]) for i in A)
        raw += gather(p,tips[2]) + bytes(B.index(c[i]) for i in B)
    # Precomposing by a free frame still gives exactly the full native
    # action set. Thus checking all 24 options after choosing the unique
    # representative frame loses no candidate whose image is a root shift.
    all_actions = {(bytes(p(identity)), c) for p,c in GROUP.values()}
    assert len(all_actions) == 288
    assert all_actions == {(bytes(p(frame)), c) for frame in rows[16:]
                           for (r,k),(p,c) in GROUP.items() if not r}
    raw += columns()
    print('lift-actions.bin',len(raw),sha256(raw).hexdigest())
    (DATA/'lift-actions.bin').write_bytes(raw)


if __name__ == '__main__':
    main()
