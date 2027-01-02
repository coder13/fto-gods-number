"""Test a complementary region with a fixer after the outer edge scramble."""
import argparse
import gzip
from hashlib import sha256
import json
import mmap
from pathlib import Path
import struct
import subprocess
import tempfile
import time

from family_wave_mixed_incidence_verify import AS, BS
from global_checker_center_kernel import word
from model import identity, moves, play, require, solved, undo
from extend23 import check

HERE = Path(__file__).resolve().parent
R = [0, 1, 8, 9]


def rank10(p):
    used = r = 0
    for i, x in enumerate(p[:10]):
        r = r*(12-i) + x - (used & ((1 << x)-1)).bit_count()
        used |= 1 << x
    return r


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--centers", type=Path, required=True)
    ap.add_argument("--shards", type=Path, required=True)
    ap.add_argument("--codec", type=Path, required=True)
    ap.add_argument("--edge-cache", type=Path, required=True)
    ap.add_argument("--output", type=Path, required=True)
    a = ap.parse_args()
    require(not a.output.exists(), "fresh output")
    start = time.perf_counter()
    require(play(identity,R)[24:36] == identity[24:36], "edge fixer")
    edge_moves = [tuple(m[i]-24 for i in range(24,36)) for m in moves]
    inv_moves = [tuple(p.index(i) for i in range(12)) for p in edge_moves]
    # Select distinct outer edges at exact projected distance 3.
    layer = {bytes(range(12))}
    seen = set(layer)
    for _ in range(3):
        layer = {bytes(p[i] for i in m) for p in layer for m in edge_moves} - seen
        seen.update(layer)
    edges = sorted(layer, key=lambda p: sha256(p).digest())[:64]
    require(len(edges) == 64, "outer sample")
    outers = []
    with a.edge_cache.open("rb") as f, mmap.mmap(f.fileno(), 0, access=mmap.ACCESS_READ) as dist:
        require(len(dist) == 239500800, "edge cache size")
        for p in edges:
            inv = [p.index(i) for i in range(12)]
            descent = []
            while (d := dist[rank10(inv)]) != 0:
                for m, tr in enumerate(inv_moves):
                    nxt = [tr[x] for x in inv]
                    if dist[rank10(nxt)] + 1 == d:
                        descent.append(m); inv = nxt; break
                else:
                    raise ValueError("no descent")
            u = undo(descent)
            require(len(u) == 3 and bytes(x-24 for x in play(solved,u)[24:36]) == p,
                    "outer path")
            delta = u + R + undo(u)
            perm = play(identity, delta)
            sites = tuple(AS) + tuple(BS)
            rs = bytes(sites.index(perm[i]) for i in sites)
            outers.append((u,delta,rs))
    with tempfile.TemporaryDirectory(prefix="fto-outer-extension-") as tmp:
        d=Path(tmp); meta=d/"meta"; exe=d/"scan"; samples=d/"samples"
        with meta.open("wb") as f:
            f.write(struct.pack("<H",len(outers)))
            for u,delta,rs in outers:
                f.write(bytes([len(u)])+bytes(u)+bytes([len(delta)])+bytes(delta)+rs)
        subprocess.run(["c++","-O3","-std=c++17",str(HERE/"global_checker_outer_extension.cpp"),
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
            while row:=f.read(34):
                require(len(row)==34,"sample size")
                z,zz,u,v,du,dv,k,h,oi,cost,old=struct.unpack("<QQIIBBHHHBB",row)
                kw=[int(c,16) for c in bank[k]["scramble"]]
                vw=word(u,du)+undo(word(v,dv))
                outer,delta,_=outers[oi]
                w=kw+vw+outer+R
                mid=play(solved,kw+vw+delta)
                final=play(solved,w)
                require(center(mid)==zz and center(play(solved,kw+vw))==z and
                        final==play(mid,outer) and len(w)==cost<old and cost<=23,
                        "physical sample")
                check(final,undo(w),len(w))
                checked+=1
        require(checked==result["samples"],"sample count")
    result.update(dual_replayed_examples=checked, appended_scramble="0189",
                  outer_selection="64 SHA256-ranked distance-3 edge arrangements; "
                                  "least-index descending paths",
                  source_selection="mix(center_key) mod 65536 = 0 in frozen B",
                  scope="Exact marginal for selected outer edges and source centers versus "
                        "frozen A+all B and K, with canonical outer paths. "
                        "New paths end with r, outside the outer edge witness; "
                        "no symmetry quotient or global novelty claim.",
                  seconds=round(time.perf_counter()-start,3))
    a.output.write_text(json.dumps(result,indent=2)+"\n")
    print(json.dumps(result,indent=2))


if __name__=="__main__":
    main()
