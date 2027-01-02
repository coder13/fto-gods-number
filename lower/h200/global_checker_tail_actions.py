"""Count labelled actions of short tails and tighten the equivariant bound."""
import argparse
import json
from pathlib import Path
import subprocess
import tempfile
import time

from model import allow, identity, moves, play, require

HERE=Path(__file__).resolve().parent


def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--output",type=Path,required=True)
    a=ap.parse_args()
    require(not a.output.exists(),"fresh output")
    start=time.perf_counter()
    # Each forbidden adjacent pair has a shorter or lexicographically
    # smaller equal-action replacement, so trace enumeration is complete.
    def order(w):return len(w),tuple((m%8,m//8) for m in w)
    for x in range(16):
        for y in range(16):
            if allow[16*x+y]:continue
            options=[()] + [(z,) for z in range(16)] if x%8==y%8 else [(y,x)]
            require(any(order(w)<order((x,y)) and play(identity,w)==play(identity,(x,y))
                        for w in options),"local rewrite")
    data=" ".join(str(v) for m in moves for v in m)+" "+" ".join(map(str,allow))
    with tempfile.TemporaryDirectory(prefix="fto-tail-actions-") as t:
        exe=Path(t)/"count"
        subprocess.run(["c++","-O3","-std=c++17",str(HERE/"global_checker_tail_actions.cpp"),
                        "-o",str(exe)],check=True)
        result=json.loads(subprocess.check_output([exe],input=data,text=True))
    # Independent unpruned control through radius three.
    dist={identity:0}
    for d in range(1,4):
        for p in [p for p,n in dist.items() if n==d-1]:
            for m in moves:
                q=bytes(p[m[i]] for i in range(60))
                dist.setdefault(q,d)
    require(result["distinct_actions_by_distance"][:4]==
            [sum(v==d for v in dist.values()) for d in range(4)],"unpruned control")
    equiv=json.loads((HERE/"results/outer-move-v1/equivariant-cap.json").read_text())
    W=equiv["source_weight_by_distance"]
    E=json.loads((HERE/"results/nested-factors-v1/edge-hist.json").read_text())["histogram"]
    P=json.loads((HERE/"results/edge-capacity-v1/depth16.json").read_text())["pair_cost_hist"]
    C=json.loads((HERE/"results/nested-factors-v1/center-conjugates.json").read_text())["hist"]
    K=[(0,1),(9,16),(18,208)]
    def cap(b,e,p):
        return sum(n*v*k for i,n in enumerate(e) for j,v in enumerate(p)
                   for d,k in K if i+j+d<=b)
    tails=result["distinct_actions_by_distance"]
    rows=[]
    for s in range(7):
        n=sum(tails[j]*(cap(23-j,W,P)+48*cap(23-j,E,C)) for j in range(s+1))
        rows.append(dict(max_trailing_moves=s,orbit_upper=n,
                         fraction_upper=min(1,n/equiv["full_symmetry_classes"])))
    result.update(rows=rows,seconds=round(time.perf_counter()-start,3),
                  scope="Labelled tail actions, used with the equivariant outer-path "
                        "architecture. Each tail can be replaced by a shortest labelled "
                        "action representative. Frozen census and group checks remain native.")
    a.output.write_text(json.dumps(result,indent=2)+"\n")
    print(json.dumps(result,indent=2))


if __name__=="__main__":
    main()
