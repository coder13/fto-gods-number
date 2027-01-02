"""Bounded exact corner+edge projected BFS, with orbit-mass controls."""
import argparse
from array import array
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
from random import Random
import subprocess
import sys
import tempfile
import time

from model import corner_tree, frames, group_actions, identity, moves, play, require, step

HERE = Path(__file__).resolve().parent


def edge_key(s):
    return sum((s[24+i]-24) << (4*i) for i in range(12))


def make_queries():
    raw = bytes.fromhex("".join((HERE/"repeated_edge/joint-palette-ratio-holdout.hex")
                                .read_text().split()))
    require(len(raw) == 128*61, "frozen holdout")
    roots = [raw[i:i+60] for i in range(0,len(raw),61)]
    rng = Random(231708)
    continuations = [play(s,[rng.randrange(16) for _ in range(4)])
                     for s in roots for _ in range(8)]
    planted = [play(frames[i%12],[rng.randrange(16) for _ in range(i%9)])
               for i in range(72)]
    images = [step(q,step(s,p)) for s,(p,q) in zip(planted,group_actions())]
    return roots + continuations + planted + images


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--depth", type=int, default=5)
    p.add_argument("--output", type=Path, required=True)
    a = p.parse_args()
    require(0 <= a.depth <= 8 and not a.output.exists(), "bounded depth and fresh output")
    require(sys.byteorder == "little", "little endian")
    started = time.perf_counter()
    corners = sorted(corner_tree())
    ci = {v:i for i,v in enumerate(corners)}
    group = group_actions()
    cm = array("H", (ci[bytes(c[m[i]] for i in range(24))] for c in corners for m in moves))
    cs = array("H", (ci[bytes(q[c[p[i]]] for i in range(24))]
                     for c in corners for p,q in group))
    for p,q in group:
        inv = bytes(p.index(i) for i in identity)
        require(all(step(inv, step(m,p)) in moves for m in moves), "conjugation")
        require(all(step(q,step(f,p)) in frames for f in frames), "goals")
    ep = bytes(i-24 for p,q in group for i in p[24:36]) + bytes(
        i-24 for m in moves for i in m[24:36])
    ec = bytes(i-24 for p,q in group for i in q[24:36]) + bytes(range(12))*16
    require(all(sorted(ep[i:i+12]) == list(range(12)) for i in range(0,len(ep),12))
            and all(sorted(ec[i:i+12]) == list(range(12)) for i in range(0,len(ec),12)),
            "edge permutations")
    gc = array("H", (ci[f[:24]] for f in frames))
    ge = array("Q", (edge_key(f) for f in frames))
    queries = make_queries()
    qc = array("H", (ci[s[:24]] for s in queries))
    qe = array("Q", (edge_key(s) for s in queries))
    with tempfile.TemporaryDirectory(prefix="fto-corner-edge-") as tmp:
        d = Path(tmp)
        exe, data = d/"build", d/"input"
        subprocess.run(["c++","-O3","-std=c++17",str(HERE/"global_checker_corner_edge_quotient.cpp"),
                        "-o",str(exe)],check=True)
        with data.open("wb") as f:
            for v in (cm, cs): v.tofile(f)
            f.write(ep);f.write(ec);gc.tofile(f);ge.tofile(f)
            array("I", [len(queries)]).tofile(f);qc.tofile(f);qe.tofile(f)
        with data.open("rb") as f:
            out = subprocess.check_output([str(exe),str(a.depth)],stdin=f,text=True)
    rows = [json.loads(l) for l in out.splitlines()]
    query_result = rows.pop()
    distances = query_result["query_distances"]
    if a.depth == 8:
        require(len(query_result["within12"]) == 272 and all(query_result["within12"][128:]),
                "extended planted controls")
    require(len(distances)==len(queries), "query count")
    n = 128+1024
    for i in range(72):
        require((0 <= distances[n+i] <= i%9 or (i%9 > a.depth and distances[n+i] == -1))
                and distances[n+72+i] == distances[n+i],
                "planted and symmetry controls")
    # Independent unquotiented projected BFS through depth three.
    frontier = {(f[:24],f[24:36]) for f in frames}
    seen = set(frontier)
    require(rows[0]["mass"] == len(seen), "goal mass")
    for depth in range(1,min(3,a.depth)+1):
        frontier = {(bytes(c[m[i]] for i in range(24)),
                     bytes(e[m[i]-24] for i in range(24,36)))
                    for c,e in frontier for m in moves} - seen
        seen.update(frontier)
        require(rows[depth]["mass"] == len(frontier), "explicit layer mass")
    result = dict(rows=rows, query_distances=distances, within12=query_result["within12"],
                  query_layout=[128,1024,72,72],
                  query_distance_histograms=[dict(Counter(x)) for x in
                    (distances[:128],distances[128:1152],distances[1152:1224],distances[1224:])],
                  seconds=round(time.perf_counter()-started,3),
                  scope="Exact corner+edge projected layers through the last complete depth. "
                        "Centers forgotten; quotient by 576 checked goal-preserving actions. "
                        "No full-state coverage or unrestricted distance claim.",
                  input_sha256=sha256(cm.tobytes()+cs.tobytes()+ep+ec+gc.tobytes()+ge.tobytes()).hexdigest())
    a.output.write_text(json.dumps(result,indent=2)+"\n")
    print(json.dumps(result,indent=2))


if __name__=="__main__":
    main()
