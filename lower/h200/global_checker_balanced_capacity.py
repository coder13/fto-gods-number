"""Cost-aware bound from balanced middle splits and commuting seams."""
import argparse
import json
import subprocess
import tempfile
from pathlib import Path

from model import allow, moves, require, step

HERE=Path(__file__).resolve().parent
DATA=HERE/"results/outer-move-v1"


def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--output",type=Path,required=True)
    ap.add_argument("--recompute",action="store_true",help="rebuild the native balanced-pair census")
    a=ap.parse_args()
    require(not a.output.exists(),"fresh output")
    opposites=[(i,j) for i in range(8) for j in range(i+1,8)
               if all(step(moves[i+x],moves[j+y])==step(moves[j+y],moves[i+x])
                      for x in (0,8) for y in (0,8))]
    require(opposites==[(0,7),(1,6),(2,3),(4,5)],"opposite faces")
    read=lambda p:json.loads(p.read_text())
    frozen=read(DATA/"balanced-pairs.json")
    if a.recompute:
        maps=[sum((m[i]-24)<<(4*j) for j,i in enumerate(range(24,36))) for m in moves]
        data=" ".join(map(str,maps+list(allow)))
        with tempfile.TemporaryDirectory(prefix="fto-balanced-") as tmp:
            exe=Path(tmp)/"count"
            subprocess.run(["c++","-O3","-std=c++17",str(HERE/"global_checker_balanced_pairs.cpp"),
                            "-o",str(exe)],check=True)
            actual=json.loads(subprocess.check_output([exe],input=data,text=True))
        require(actual==frozen,"native balanced-pair census")
    H=frozen["balanced_pair_hist"]
    P=[v*13//16 if i>0 and i%2==0 else v for i,v in enumerate(H)]
    W=read(DATA/"equivariant-cap.json")["source_weight_by_distance"]
    E=read(HERE/"results/nested-factors-v1/edge-hist.json")["histogram"]
    C=read(HERE/"results/nested-factors-v1/center-conjugates.json")["hist"]
    T=read(DATA/"tail-actions.json")["distinct_actions_by_distance"]
    K=[(0,1),(9,16),(18,208)]
    def cap(b,e,p):
        return sum(n*v*k for i,n in enumerate(e) for j,v in enumerate(p)
                   for d,k in K if i+j+d<=b)
    rows=[]
    for s in range(7):
        n=sum(T[j]*(cap(23-j,W,P)+48*cap(23-j,E,C)) for j in range(s+1))
        rows.append(dict(max_trailing_moves=s,orbit_upper=n,
                         fraction_upper=min(1,n/654336112126691174304)))
    out=dict(balanced_seam_upper=P,rows=rows,scope=
        "Equivariant outer paths, shortest labelled middle action <=16, "
        "225 corner paths, and arbitrary labelled tails <=s. The separate "
        "center bank is bounded by 48 raw transports. Native census inputs.")
    a.output.write_text(json.dumps(out,indent=2)+"\n")
    print(json.dumps(out,indent=2))


if __name__=="__main__":
    main()
