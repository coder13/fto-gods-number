"""Build an exact joint corner / k named-edge projection distance census."""
import argparse
import json
from pathlib import Path
import subprocess
import tempfile
from time import perf_counter

from global_checker_cost_pdb import corner_graph, edge_graph
from model import frames

HERE=Path(__file__).resolve().parent


def run(k):
    if k not in (1,2,3,4):
        raise ValueError("supported k: 1..4")
    ci,ca,cg=corner_graph()
    ei,ea,eg,_=edge_graph(k)
    with tempfile.TemporaryDirectory() as tmp:
        tmp=Path(tmp)
        subprocess.run(["c++","-O3","-std=c++17",
                        str(HERE/"global_checker_joint_distance.cpp"),
                        "-o",str(tmp/"joint")],check=True)
        # Frame pairing matters: independent goal sets would weaken the bound.
        with (tmp/"input").open("w") as f:
            print(len(ci),len(ei),len(frames),file=f)
            print(*ca,file=f)
            print(*ea,file=f)
            for a,b in zip(cg,eg):
                print(a,b,file=f)
        with (tmp/"input").open() as f:
            data=json.loads(subprocess.check_output([str(tmp/"joint")],stdin=f))
    if sum(data["histogram"]) != len(ci)*len(ei):
        raise AssertionError("mass")
    data.update(named_edges=k, corner_states=len(ci),edge_states=len(ei),
                scope="Joint corners and named edges; centres ignored; 12 aligned solved frames.")
    return data


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--edges",type=int,default=3)
    p.add_argument("--output",type=Path)
    a=p.parse_args()
    start=perf_counter()
    data=run(a.edges)
    out=json.dumps(data,indent=2)+"\n"
    if a.output:a.output.write_text(out)
    print(out,end="")
    print(f"Elapsed {perf_counter()-start:.2f}s")
