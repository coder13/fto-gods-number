"""Compute the complete edge-only distance projection on symmetry orbits."""
import argparse
import io
import json
from pathlib import Path
import subprocess
import tempfile
from time import perf_counter

from model import frames, group_actions, moves, solved, step
from pair_minimum import write_actions

HERE = Path(__file__).resolve().parent


def run():
    start = perf_counter()
    # Check that the symmetry action conjugates all turns and preserves
    # all solved frames, including the edge projection.
    images = {step(c,step(solved,p))[24:36] for p,c in group_actions()}
    if images != {f[24:36] for f in frames}:
        raise AssertionError("goal edge orbit")
    for p,c in group_actions():
        inv = bytes(p.index(i) for i in range(60))
        for m in moves:
            if step(inv,step(m,p)) not in moves:
                raise AssertionError("turn conjugation")
        if any(step(c,step(f,p)) not in frames for f in frames):
            raise AssertionError("frame preservation")
    actions = io.StringIO()
    write_actions(actions)
    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        for src, exe in (("pair_minimum.cpp","census"),
                         ("global_checker_edge_distance.cpp","distance")):
            subprocess.run(["c++","-O3","-std=c++17",str(HERE/src),"-o",str(tmp/exe)],check=True)
        census = subprocess.check_output([str(tmp/"census"),"--edge-census"],
                                         input=actions.getvalue().encode())
        header = actions.getvalue()
        for m in moves:
            header += " ".join(str(v-24) for v in m[24:36])+"\n"
        header += "".join(format(v-24,"x") for v in solved[24:36])+"\n"
        data = subprocess.check_output([str(tmp/"distance")],input=header.encode()+census)
        result = json.loads(data)
        edge = bytes(24+int(c,16) for c in result["farthest_edge"])
        for m in result["edge_solution"]:
            edge = bytes(edge[i-24] for i in moves[m][24:36])
        if edge not in images or len(result["edge_solution"]) != result["diameter_to_goal"]:
            raise AssertionError("farthest edge replay")
        # Independent unquotiented shallow BFS checks weighted orbit mass.
        seen = set(images)
        frontier = set(images)
        for depth in range(1,5):
            nxt = {bytes(x[i-24] for i in m[24:36]) for x in frontier for m in moves} - seen
            if len(nxt) != result["weighted_histogram"].get(str(depth),0):
                raise AssertionError("raw shallow layer")
            seen.update(nxt)
            frontier = nxt
        result["raw_bfs_verified_through"] = 4
        result["seconds"] = round(perf_counter()-start,3)
        result["scope"] = "Full edge projection only; all solved frames, 576 move symmetries."
        return result


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--output",type=Path)
    a=p.parse_args()
    out=json.dumps(run(),indent=2)+"\n"
    if a.output:a.output.write_text(out)
    print(out,end="")
