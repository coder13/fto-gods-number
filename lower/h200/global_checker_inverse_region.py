"""Invert explicit bank scrambles and compare the resulting physical fibres."""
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
from global_checker_outer_extension import rank10
from global_checker_center_kernel import word
from model import identity, moves, play, require, solved, undo
from extend23 import check

HERE = Path(__file__).resolve().parent


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    for name in ("centers","shards","codec","edge-cache","output"):
        ap.add_argument("--"+name,type=Path,required=True)
    a=ap.parse_args()
    require(not a.output.exists(),"fresh output")
    start=time.perf_counter()
    em=[tuple(m[i]-24 for i in range(24,36)) for m in moves]
    inv=[tuple(p.index(i) for i in range(12)) for p in em]
    rng=random.Random(20270101)
    candidates=set()
    for _ in range(4096):
        p=tuple(range(12))
        for _ in range(9):
            m=em[rng.randrange(16)]
            p=tuple(p[i] for i in m)
        candidates.add(p)
    groups=[]
    with a.edge_cache.open("rb") as f,mmap.mmap(f.fileno(),0,access=mmap.ACCESS_READ) as dist:
        require(len(dist)==239500800,"edge cache")
        def shortest(p):
            q=[p.index(i) for i in range(12)]
            d=[]
            while (n:=dist[rank10(q)])!=0:
                for m,tr in enumerate(inv):
                    nxt=[tr[x] for x in q]
                    if dist[rank10(nxt)]+1==n:
                        d.append(m);q=nxt;break
                else: raise ValueError("no descent")
            u=undo(d)
            require(tuple(x-24 for x in play(solved,u)[24:36])==p,"shortest")
            return u
        edges=sorted((p for p in candidates
                      if dist[rank10([p.index(i) for i in range(12)])]==9),
                     key=lambda p:sha256(bytes(p)).digest())[:8]
        require(len(edges)==8,"edge sample")
        for p in edges:
            u=shortest(p)
            prime=shortest(tuple(p.index(i) for i in range(12)))
            groups.append((u,prime))
    bank=json.loads(gzip.decompress(
        (HERE/"results/nested-factors-v1/banks-ab.json.gz").read_bytes()))["corner"]
    kw=[[int(c,16) for c in r["scramble"]] for r in bank]
    with tempfile.TemporaryDirectory(prefix="fto-inverse-region-") as tmp:
        d=Path(tmp); meta=d/"meta"; exe=d/"scan"; samples=d/"samples"
        with meta.open("wb") as f:
            for m in moves:f.write(m)
            f.write(solved)
            for sites in (AS,BS):f.write(bytes(sites))
            for w in kw:f.write(play(identity,undo(w)))
            f.write(struct.pack("<H",len(groups)))
            for u,prime in groups:
                f.write(play(identity,undo(u))+play(identity,undo(prime)))
                f.write(bytes([len(u),len(prime)]))
        subprocess.run(["c++","-O3","-std=c++17",str(HERE/"global_checker_inverse_region.cpp"),
                        "-o",str(exe)],check=True)
        result=json.loads(subprocess.check_output(
            [exe,a.codec,a.centers,a.shards,meta,samples],text=True))
        checked=0
        with samples.open("rb") as f:
            while row:=f.read(18):
                require(len(row)==18,"sample size")
                u,v,du,dv,k,h,gi,cost,old=struct.unpack("<IIBBHHHBB",row)
                original=kw[k]+word(u,du)+undo(word(v,dv))+groups[gi][0]
                inverse=undo(original)
                state=play(solved,inverse)
                inner=play(solved,inverse+undo(groups[gi][1]))
                require(inner[24:36]==solved[24:36] and len(inverse)==cost<old and cost<=23,
                        "sample cost and edge")
                check(state,original,len(original))
                checked+=1
        require(checked==result["samples"],"sample count")
    result.update(dual_replayed_examples=checked,
                  edge_selection="8 SHA256-ranked distance-9 edges from 4096 seeded walks",
                  source_selection="mix(center_key) mod 65536 = 0 in frozen B",
                  scope="Invert explicit K+W+u scrambles, not colored states. Compare full "
                        "physical inverse actions against frozen A+all B+K in canonical "
                        "target-edge fibres. Distinct inverse edges are disjoint. "
                        "Fixed frame only; no symmetry novelty claim.",
                  seconds=round(time.perf_counter()-start,3))
    a.output.write_text(json.dumps(result,indent=2)+"\n")
    print(json.dumps(result,indent=2))


if __name__=="__main__":
    main()
