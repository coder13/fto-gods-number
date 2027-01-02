"""Exact named-centre-pair distance using palette-preserving symmetries."""
import argparse
import json
from pathlib import Path
import subprocess
import tempfile
from time import perf_counter

from family_wave_mixed_incidence_verify import AS,BS
from model import frames,group_actions,moves,play,solved,step,undo

HERE=Path(__file__).resolve().parent
AC=sorted({solved[i] for i in AS})
BC=sorted({solved[i] for i in BS})


def code(s,sites,colors):
    return sum(colors.index(s[i])<<(2*j) for j,i in enumerate(sites))


def run():
    group=[(p,c) for p,c in group_actions()
           if {p[i] for i in AS}==set(AS) and {p[i] for i in BS}==set(BS)
           and {c[i] for i in AC}==set(AC) and {c[i] for i in BC}==set(BC)]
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
        subprocess.run(["c++","-O3","-std=c++17",str(HERE/"global_checker_center_labelled.cpp"),
                        "-o",str(d/"bfs")],check=True)
        with (d/"input").open("w") as f:
            for m in moves:print(*sites(m,AS),*sites(m,BS),file=f)
            for p,c in group:
                print(*sites(p,AS),*sites(p,BS),*(AC.index(c[x]) for x in AC),
                      *(BC.index(c[x]) for x in BC),file=f)
            print(len(frames),file=f)
            for frame in frames:print(code(frame,AS,AC),code(frame,BS,BC),file=f)
        with (d/"input").open() as f:
            result=json.loads(subprocess.check_output([str(d/"bfs")],stdin=f))
    a,b=result["farthest_a_code"],result["farthest_b_code"]
    path=result["descent"]
    def advance(v,m,sites):
        return sum(((v>>(2*sites.index(moves[m][i])))&3)<<(2*j)
                   for j,i in enumerate(sites))
    for m in path:a,b=advance(a,m,AS),advance(b,m,BS)
    goal=next((f for f in frames if (code(f,AS,AC),code(f,BS,BC))==(a,b)),None)
    if goal is None or len(path)!=result["maximum"]:raise AssertionError("descent")
    state=play(goal,undo(path))
    if (code(state,AS,AC),code(state,BS,BC)) != (
            result["farthest_a_code"],result["farthest_b_code"]):
        raise AssertionError("physical projection")
    if play(state,path)!=goal:raise AssertionError("physical replay")
    result.update(symmetries=len(group),raw_states=369600**2,
                  physical_farthest=state.hex(),
                  scope="Both named centre palettes; all solved frames; corners and edges ignored.")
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
