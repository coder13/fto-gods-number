"""Exact fixed-frame edge projection histogram, with full Bellman check."""
import argparse
import json
from pathlib import Path
import subprocess
import tempfile
import time
from model import moves,require,solved

HERE=Path(__file__).resolve().parent

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--output",type=Path,required=True)
    a=p.parse_args()
    require(not a.output.exists(),"fresh output")
    start=time.perf_counter()
    require(solved[24:36]==bytes(range(24,36)),"edge labels")
    tr=[]
    for m in moves:
        p=[x-24 for x in m[24:36]]
        require(sorted(p)==list(range(12)),"edge permutation")
        require(sum(p[i]>p[j] for i in range(12) for j in range(i+1,12))%2==0,
                "even edge permutation")
        tr.append([p.index(i) for i in range(12)])
    with tempfile.TemporaryDirectory(prefix="fto-fixed-edge-hist-") as tmp:
        exe=Path(tmp)/"bfs"
        subprocess.run(["c++","-O3","-std=c++17",str(HERE/"global_checker_fixed_edge_hist.cpp"),
                        "-o",str(exe)],check=True)
        r=json.loads(subprocess.check_output([exe],input="\n".join(" ".join(map(str,row)) for row in tr),
                                             text=True))
    require(sum(r["histogram"])==r["states"]==239500800,"histogram")
    r.update(seconds=round(time.perf_counter()-start,3),
             scope="Exact distance in the fixed-frame edge projection only; "
                   "native BFS and Bellman checks. No other pieces constrained.")
    a.output.write_text(json.dumps(r,indent=2)+"\n")
    print(json.dumps(r,indent=2))

if __name__=="__main__":main()
