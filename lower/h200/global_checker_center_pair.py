"""Exact joint distance projection on two unlabelled centre palettes."""
import argparse
from itertools import combinations
import json
from pathlib import Path
import subprocess
import tempfile
from time import perf_counter

from family_wave_mixed_incidence_verify import AS,BS
from model import frames,moves,play,solved,undo

HERE=Path(__file__).resolve().parent
FULL=(1<<12)-1


def partitions():
    """Partitions into four unordered triples, ordered by sorted masks."""
    def rec(left):
        if not left:
            yield ()
            return
        first=left&-left
        rest=[i for i in range(12) if left>>i&1 and (1<<i)!=first]
        for a,b in combinations(rest,2):
            mask=first|(1<<a)|(1<<b)
            for tail in rec(left^mask):
                yield tuple(sorted((mask,)+tail))
    rows=sorted(rec(FULL))
    if len(rows)!=15400 or len(set(rows))!=15400:
        raise AssertionError("partition count")
    return rows


def project(s,sites):
    by_color={}
    for i,site in enumerate(sites):
        by_color[s[site]]=by_color.get(s[site],0)|(1<<i)
    masks=tuple(sorted(by_color.values()))
    if len(masks)!=4 or any(m.bit_count()!=3 for m in masks):
        raise AssertionError("unbalanced palette")
    return masks


def graph(rows,sites):
    index={r:i for i,r in enumerate(rows)}
    if len(set(sites))!=12:raise AssertionError("sites")
    # A source mask is carried to the destination positions of its sites.
    table=[]
    for m in moves:
        pull=[sites.index(m[i]) for i in sites]
        if sorted(pull)!=list(range(12)):raise AssertionError("palette action")
        table.append([sum(((mask>>pull[j])&1)<<j for j in range(12))
                      for mask in range(1<<12)])
    return [[index[tuple(sorted(t[mask] for mask in row))] for t in table]
            for row in rows],index


def run():
    start=perf_counter()
    if set(AS)&set(BS) or set(AS)|set(BS)!=set(range(36,60)):
        raise AssertionError("palette partition")
    rows=partitions()
    a,ia=graph(rows,AS)
    b,ib=graph(rows,BS)
    goals=[(ia[project(f,AS)],ib[project(f,BS)]) for f in frames]
    # Independent direct transition checks on every projected frame.
    for f,(x,y) in zip(frames,goals):
        for m in range(16):
            t=play(f,[m])
            if (a[x][m],b[y][m])!=(ia[project(t,AS)],ib[project(t,BS)]):
                raise AssertionError("frame transition")
    with tempfile.TemporaryDirectory() as d:
        d=Path(d)
        subprocess.run(["c++","-O3","-std=c++17",str(HERE/"global_checker_center_pair.cpp"),
                        "-o",str(d/"bfs")],check=True)
        with (d/"input").open("w") as f:
            print(len(rows),len(goals),file=f)
            for table in (a,b):
                for row in table:print(*row,file=f)
            for x,y in goals:print(x,y,file=f)
        with (d/"input").open() as f:
            result=json.loads(subprocess.check_output([str(d/"bfs")],stdin=f))
    if sum(result["histogram"])!=15400**2:
        raise AssertionError("mass")
    x,y=result["farthest"]
    path=result["descent"]
    for m in path:x,y=a[x][m],b[y][m]
    if (x,y) not in goals or len(path)!=result["maximum"]:
        raise AssertionError("projected witness")
    frame=frames[goals.index((x,y))]
    physical=play(frame,undo(path))
    if (ia[project(physical,AS)],ib[project(physical,BS)])!=tuple(result["farthest"]):
        raise AssertionError("physical projection witness")
    if play(physical,path)!=frame:
        raise AssertionError("physical replay")
    result.update(goal_partitions=len(set(goals)),physical_farthest=physical.hex(),
                  scope="Both centre palettes modulo independent colour renaming; all 12 goal frames.")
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
