"""Check exact cuts against actual frozen packed slices on the 48 edges.

Input packed records are (side byte, 36-byte normalized body), emitted by
global_checker_stripe_baseline.cpp. The archive supplies native core actions.
"""
import argparse
from collections import Counter, defaultdict
import hashlib
import json
from pathlib import Path
from random import Random
import tarfile

from global_checker_exact_cut import exact_cut, self_test
from global_checker_frozen_stripe import orbit_index, row
from global_checker_stripe_capacity import spectral_cut
from model import solved

G = 11520
FACES = ((0,1,2,5),(3,4,6,7))
SITES = [tuple(36+3*f+j for f in fs for j in range(3)) for fs in FACES]


def mul(a,b):
    return bytes(a[i] for i in b)


def inv(p):
    out = bytearray(60)
    for i,j in enumerate(p):
        out[j] = i
    return bytes(out)


def records(data, width):
    if len(data) % width:
        raise ValueError("record width")
    return [data[i:i+width] for i in range(0,len(data),width)]


def run(archive, packed):
    with tarfile.open(archive, "r:gz") as t:
        core = [records(t.extractfile(f"core{i}").read(),60) for i in range(2)]
    if any(len(c) != G for c in core):
        raise ValueError("core size")
    indexes = [orbit_index(i) for i in range(2)]
    # Normalize a side-0 owner to side-1 coordinates by each distinct
    # corner action followed by the unique side-1 corner restoration.
    back = {mul(solved,p)[:24]:inv(p) for p in core[1]}
    ai,bi = ({v:i for i,v in enumerate(s)} for s in SITES)
    transforms = []
    for p in core[0]:
        q = mul(p,back[mul(solved,p)[:24]])
        if q[:36] != bytes(range(36)) or any(q[i] not in ai for i in SITES[0]) or any(q[i] not in bi for i in SITES[1]):
            raise ValueError("invalid paired action")
        transforms.append((tuple(ai[q[i]] for i in SITES[0]),
                           tuple(bi[q[i]] for i in SITES[1])))
    sectors = defaultdict(lambda: [set(),set()])
    data = records(packed.read_bytes(),37)
    for r in data:
        side,body = r[0],r[1:]
        if side not in (0,1):
            raise ValueError("side")
        a,b = row(body,0),row(body,1)
        key = (body[:12],indexes[0][0][a],indexes[1][0][b])
        sectors[key][side].add((a,b))
    results = []
    partial_controls = 0
    rng = Random(230034)
    for (edge,ak,bk),(left,right) in sorted(sectors.items()):
        if not left or not right:
            continue
        u,w = indexes[0][1][ak],indexes[1][1][bk]
        d = Counter()
        for a,b in left:
            for pa,pb in transforms:
                target = (bytes(a[i] for i in pa),bytes(b[i] for i in pb))
                if target in right:
                    d[(a,b),target] += 1
        # All listed slices are complete. Every corner action is a
        # distinct position; independently compare inclusion-exclusion.
        aa = {x:G for x in left}
        bb = {x:G for x in right}
        cut = exact_cut(G,u*w,aa,bb,d)
        overlap = sum(d.values())
        union = G*(len(left)+len(right))-overlap
        holes = G*u*w-union
        if cut["holes_lower"] != holes or cut["gain"] != overlap:
            raise AssertionError("full slice inclusion-exclusion")
        # Perturb capacities on this physical incidence table. These are
        # synthetic partial-capacity controls, not newly witnessed targets.
        if len(left)+len(right) <= 12:
            for _ in range(8):
                av = {x:rng.randrange(1,G+1) for x in left}
                bv = {x:rng.randrange(1,G+1) for x in right}
                got = exact_cut(G,u*w,av,bv,d)
                la,lb = sorted(left),sorted(right)
                brute = 0
                for sa in range(1 << len(la)):
                    xa = {x for i,x in enumerate(la) if sa >> i & 1}
                    for sb in range(1 << len(lb)):
                        yb = {x for i,x in enumerate(lb) if sb >> i & 1}
                        value = sum(n for (x,y),n in d.items() if x in xa and y in yb)
                        value -= sum(G-av[x] for x in xa)+sum(G-bv[y] for y in yb)
                        brute = max(brute,value)
                if got["gain"] != brute:
                    raise AssertionError("partial physical cut")
                partial_controls += 1
        spectral = spectral_cut(G,u*w,left,{},right,{})[0]
        if spectral > holes:
            raise AssertionError("spectral bound exceeds exact holes")
        results.append(dict(edge=edge.hex(),u=u,w=w,side_slices=[len(left),len(right)],
                            overlap=overlap,union=union,holes=holes,
                            baseline=cut["baseline"],exact_gain=cut["gain"],
                            spectral_holes=spectral))
    if not results:
        raise ValueError("no mixed sectors")
    best=max(results,key=lambda r:(r["holes"]-r["spectral_holes"],r["edge"]))
    return dict(records=len(data),mixed_sectors=len(results),
                synthetic_partial_physical_controls=partial_controls,
                sectors_with_overlap=sum(r["overlap"]>0 for r in results),
                total_overlap=sum(r["overlap"] for r in results),
                largest_improvement_over_spectral=best,
                scope="Frozen packed slices on supplied edges only; other catalogues excluded.")


if __name__ == "__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("archive",type=Path)
    p.add_argument("packed",type=Path)
    p.add_argument("--output",type=Path)
    args=p.parse_args()
    report=run(args.archive,args.packed)
    report["exhaustive_toy_controls"]=self_test()
    text=json.dumps(report,indent=2)+"\n"
    if args.output:
        args.output.write_text(text)
    print(text,end="")
