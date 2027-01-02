"""Exact joint centre projection with A named and B colours unlabelled."""
import argparse
import json
from pathlib import Path
import subprocess
import tempfile
from time import perf_counter

from family_wave_mixed_incidence_verify import AS,BS
from global_checker_center_pair import partitions,project
from model import frames,group_actions,moves,play,solved,step,undo

HERE=Path(__file__).resolve().parent
AC=sorted({solved[i] for i in AS})
BC={solved[i] for i in BS}


def acode(s):
    return sum(AC.index(s[i])<<(2*j) for j,i in enumerate(AS))


def run():
    rows=partitions()
    bi={r:i for i,r in enumerate(rows)}
    group=[(p,c) for p,c in group_actions()
           if {p[i] for i in AS}==set(AS) and {p[i] for i in BS}==set(BS)
           and {c[i] for i in AC}==set(AC) and {c[i] for i in BC}==BC]
    if len(group)!=288:raise AssertionError("palette stabilizer")
    for p,c in group:
        inv=bytes(p.index(i) for i in range(60))
        if any(step(inv,step(m,p)) not in moves for m in moves):
            raise AssertionError("move conjugation")
        if any(step(c,step(f,p)) not in frames for f in frames):
            raise AssertionError("goal preservation")
    def sites(p,which):return [which.index(p[i]) for i in which]
    with tempfile.TemporaryDirectory() as d:
        d=Path(d)
        subprocess.run(["c++","-O3","-std=c++17",str(HERE/"global_checker_center_named.cpp"),
                        "-o",str(d/"bfs")],check=True)
        with (d/"input").open("w") as f:
            for m in moves:
                print(*sites(m,AS),*sites(m,BS),file=f)
            for p,c in group:
                print(*sites(p,AS),*sites(p,BS),*(AC.index(c[x]) for x in AC),file=f)
            for row in rows:print(*row,file=f)
            print(len(frames),file=f)
            for frame in frames:print(acode(frame),bi[project(frame,BS)],file=f)
        with (d/"input").open() as f:
            result=json.loads(subprocess.check_output([str(d/"bfs")],stdin=f))
    # The quotient path must descend in the original, fixed coordinates.
    a,b=result["farthest_a_code"],result["farthest_b"]
    path=result["descent"]
    for m in path:
        aa=sum(((a>>(2*AS.index(moves[m][i])))&3)<<(2*j) for j,i in enumerate(AS))
        maskmap=lambda mask:sum(((mask>>BS.index(moves[m][i]))&1)<<j
                                for j,i in enumerate(BS))
        bb=bi[tuple(sorted(maskmap(v) for v in rows[b]))]
        a,b=aa,bb
    goal=next((f for f in frames if acode(f)==a and bi[project(f,BS)]==b),None)
    if goal is None or len(path)!=result["maximum"]:raise AssertionError("descent")
    state=play(goal,undo(path))
    if (acode(state),bi[project(state,BS)])!=(result["farthest_a_code"],result["farthest_b"]):
        raise AssertionError("physical projection")
    if play(state,path)!=goal:raise AssertionError("physical replay")
    result.update(symmetries=len(group),raw_states=369600*15400,
                  physical_farthest=state.hex(),
                  scope="Named A palette and independently unlabelled B palette; all solved frames.")
    return result


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--output",type=Path)
    a=p.parse_args()
    start=perf_counter()
    out=json.dumps(run(),indent=2)+"\n"
    if a.output:a.output.write_text(out)
    print(out,end="")
    print(f"Elapsed {perf_counter()-start:.2f}s")
