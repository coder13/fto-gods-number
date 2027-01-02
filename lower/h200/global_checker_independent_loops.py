"""Measure short conjugates, allowing permutations of equal-color center sites."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import subprocess
import tempfile
import time

from family_wave_mixed_incidence_verify import AS,BS
from model import allow,identity,moves,play,require,solved

HERE=Path(__file__).resolve().parent

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--output",type=Path,required=True)
    a=p.parse_args()
    require(not a.output.exists(),"fresh output")
    start=time.perf_counter()
    raw=(HERE/"edge_kernel_short.json").read_bytes()
    rows=json.loads(raw)
    sites=tuple(AS)+tuple(BS)
    col=[]
    for part in (AS,BS):
        labels=sorted({solved[i] for i in part})
        col.extend(labels.index(solved[i]) for i in part)
    code=sum(v<<(2*i) for i,v in enumerate(col))
    lines=[]
    for m in moves:
        lines.append(" ".join(map(str,[*(m[i]-24 for i in range(24,36)),
                                       *(sites.index(m[i]) for i in sites)])))
    for row in rows:
        w=[int(c,16) for c in row["scramble"]];g=play(identity,w)
        require(g[:24]==identity[:24],"corner pointwise")
        e=[g[i]-24 for i in range(24,36)]
        c=[sites.index(g[i]) for i in sites]
        pointwise=int(g[36:]==identity[36:])
        require(all(col[c[i]]==col[i] for i in range(24)),"center colors")
        require(all(g[i]==row["edges"][i-24] for i in range(24,36)),"edge")
        lines.append(" ".join(map(str,[len(w),pointwise,*e,*c])))
    data=f"{len(rows)} {code}\n"+"\n".join(lines)+"\n"+" ".join(map(str,allow))+"\n"
    with tempfile.TemporaryDirectory(prefix="fto-visible-conjugates-") as tmp:
        exe=Path(tmp)/"scan"
        subprocess.run(["c++","-O3","-std=c++17",str(HERE/"global_checker_independent_loops.cpp"),
                        "-o",str(exe)],check=True)
        proc=subprocess.run([exe],input=data,text=True,capture_output=True,check=True)
    counts=json.loads(proc.stdout)
    histline=next(line for line in proc.stderr.splitlines() if line.startswith("hist "))
    hist=dict((int(k),int(v)) for k,v in (x.split(":") for x in histline.split()[1:]))
    result=dict(input_sha256=sha256(raw).hexdigest(),seeds=len(rows),
                projected_layers=counts,by_min_cost=hist,distinct=sum(hist.values()),
                ambient_even_edge_permutations=239500800,
                seconds=round(time.perf_counter()-start,3),
                scope="Conjugates of one or two short seed loops and products of independently conjugated loops, subject to the 23-turn budget. "
                      "All preserve solved corner and center colors. Pointwise seeds use "
                      "edge-only projection; other seeds also require color compatibility. "
                      "Costs are total seed length plus twice conjugator length. Edge-only "
                      "coverage, not arbitrary full states.")
    a.output.write_text(json.dumps(result,indent=2)+"\n")
    print(json.dumps(result,indent=2))

if __name__=="__main__":main()
