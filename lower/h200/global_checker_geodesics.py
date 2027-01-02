"""Union alternate shortest edge paths before exact comparison."""
import argparse
import gzip
from hashlib import sha256
import json
import mmap
from pathlib import Path
import random
import struct
import subprocess
import tempfile
import time

from family_wave_mixed_incidence_verify import AS, BS
from global_checker_center_kernel import word
from global_checker_outer_extension import rank10
from model import identity, moves, play, require, solved, undo
from extend23 import check

HERE = Path(__file__).resolve().parent
DEPTH = 9


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    for name in ("centers","shards","codec","edge-cache","output"):
        ap.add_argument("--"+name, type=Path, required=True)
    a = ap.parse_args()
    require(not a.output.exists(), "fresh output")
    start = time.perf_counter()
    em = [tuple(m[i]-24 for i in range(24,36)) for m in moves]
    inv = [tuple(p.index(i) for i in range(12)) for p in em]
    rng = random.Random(20270101)
    candidates = set()
    for _ in range(4096):
        p = tuple(range(12))
        for _ in range(DEPTH):
            m = em[rng.randrange(16)]
            p = tuple(p[i] for i in m)
        candidates.add(p)
    groups = []
    with a.edge_cache.open("rb") as f, mmap.mmap(f.fileno(), 0, access=mmap.ACCESS_READ) as dist:
        require(len(dist) == 239500800, "edge cache")
        def shortest(p):
            q = [p.index(i) for i in range(12)]
            descent = []
            while (d := dist[rank10(q)]) != 0:
                for m, tr in enumerate(inv):
                    nxt = [tr[x] for x in q]
                    if dist[rank10(nxt)] + 1 == d:
                        descent.append(m); q = nxt; break
                else:
                    raise ValueError("no descent")
            u = undo(descent)
            require(tuple(x-24 for x in play(solved,u)[24:36]) == p, "shortest")
            return u
        targets = sorted((p for p in candidates
                          if dist[rank10([p.index(i) for i in range(12)])] == DEPTH),
                         key=lambda p: sha256(bytes(p)).digest())[:8]
        require(len(targets) == 8, "target sample")
        def paths(p,limit=32):
            q=tuple(p.index(i) for i in range(12))
            out=[]
            def visit(q,d):
                if len(out)>=limit:return
                n=dist[rank10(q)]
                if n==0:
                    u=undo(d)
                    require(tuple(x-24 for x in play(solved,u)[24:36])==p,"path")
                    out.append(u);return
                for m,tr in enumerate(inv):
                    nxt=tuple(tr[x] for x in q)
                    if dist[rank10(nxt)]+1==n:visit(nxt,d+[m])
                    if len(out)>=limit:break
            visit(q,[])
            return out
        for target in targets:
            prime = shortest(target)
            routes = []
            for u in paths(target):
                delta = u + undo(prime)
                perm = play(identity,delta)
                require(perm[24:36] == identity[24:36], "edge fixer")
                sites = tuple(AS)+tuple(BS)
                rs = bytes(sites.index(perm[i]) for i in sites)
                routes.append((u,delta,rs))
            groups.append((prime,routes))
    with tempfile.TemporaryDirectory(prefix="fto-outer-fan-") as tmp:
        d=Path(tmp); meta=d/"meta"; exe=d/"scan"; samples=d/"samples"
        with meta.open("wb") as f:
            f.write(struct.pack("<H",len(groups)))
            for prime,routes in groups:
                f.write(bytes([len(prime)])+bytes(prime))
                f.write(struct.pack("<H",len(routes)))
                for u,delta,rs in routes:
                    f.write(bytes([len(u)])+bytes(u)+bytes([len(delta)])+bytes(delta)+rs)
        subprocess.run(["c++","-O3","-std=c++17",str(HERE/"global_checker_geodesics.cpp"),
                        "-o",str(exe)],check=True)
        result=json.loads(subprocess.check_output(
            [exe,a.codec,a.centers,a.shards,meta,samples],text=True))
        bank=json.loads(gzip.decompress(
            (HERE/"results/nested-factors-v1/banks-ab.json.gz").read_bytes()))["corner"]
        labels=[sorted({solved[i] for i in p}) for p in (AS,BS)]
        def center(s):
            return sum(labels[j].index(s[i]) << (2*(12*j+k))
                       for j,p in enumerate((AS,BS)) for k,i in enumerate(p))
        checked=0
        with samples.open("rb") as f:
            while row:=f.read(35):
                require(len(row)==35,"sample size")
                z,zz,u,v,du,dv,k,h,gi,m,cost,old=struct.unpack("<QQIIBBHHHBBB",row)
                kw=[int(c,16) for c in bank[k]["scramble"]]
                vw=word(u,du)+undo(word(v,dv))
                prime,routes=groups[gi]; outer,delta,_=routes[m]
                w=kw+vw+outer
                mid=play(solved,kw+vw+delta)
                final=play(solved,w)
                require(center(mid)==zz and center(play(solved,kw+vw))==z and
                        final==play(mid,prime) and len(w)==cost<old and cost<=23,
                        "physical sample")
                check(final,undo(w),len(w))
                checked+=1
        require(checked==result["samples"],"sample count")
    result.update(dual_replayed_examples=checked,
                  target_selection="8 SHA256-ranked exact-distance-9 edges from 4096 seeded walks",
                  routes_per_edge=[len(routes) for _,routes in groups],
                  source_selection="mix(center_key) mod 65536 = 0 in frozen B",
                  scope="Union over up to 32 shortest edge paths per target edge and selected B centres; "
                        "exact marginal vs frozen A+all B+K using canonical shortest edge paths. "
                        "Distinct target edges are disjoint. No symmetry novelty claim.",
                  seconds=round(time.perf_counter()-start,3))
    a.output.write_text(json.dumps(result,indent=2)+"\n")
    print(json.dumps(result,indent=2))


if __name__=="__main__":
    main()
