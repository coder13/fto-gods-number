"""Test a projected 6+6 join followed by a short pure-center correction."""
import argparse
from array import array
from collections import deque
from hashlib import sha256
import json
from pathlib import Path
from random import Random
import struct
import subprocess
import sys
import tempfile
import time

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from model import allow, corner_tree, identity, moves, play, require, solved, undo
from family_wave_mixed_incidence_verify import AS, BS
from extend23 import check


def corner_actions(corners, ci):
    """Recover and check the faithful site permutation of every corner action."""
    start = solved[:24]
    perms = {start: bytes(range(24))}
    queue = deque([start])
    while queue:
        c = queue.popleft()
        p = perms[c]
        for m in moves:
            nc = bytes(c[m[j]] for j in range(24))
            np = bytes(p[m[j]] for j in range(24))
            if nc in perms:
                require(perms[nc] == np, "corner action not faithful")
            else:
                perms[nc] = np
                queue.append(nc)
    require(len(perms) == len(corners), "corner group")
    return [perms[c] for c in corners]


def code_edge(p):
    e = [x-24 for x in p[24:36]]
    require(sorted(e) == list(range(12)), "edge action")
    return sum(x << (4*j) for j,x in enumerate(e))


def code_colors(s, sites):
    vals = sorted({solved[i] for i in sites})
    return sum(vals.index(s[i]) << (4*j) for j,i in enumerate(sites))


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("output", type=Path)
    p.add_argument("--real-targets", type=Path, help="frozen targets.tsv and manifest directory")
    a = p.parse_args()
    require(not a.output.exists() and sys.byteorder == "little", "fresh little-endian output")
    start = time.perf_counter()
    corners = sorted(corner_tree())
    ci = {c:i for i,c in enumerate(corners)}
    perms = corner_actions(corners, ci)
    cm = array("H", (ci[bytes(c[m[j]] for j in range(24))] for c in corners for m in moves))
    parts = (tuple(range(24,36)), tuple(AS), tuple(BS))
    maps = [bytes(part.index(m[i]) for m in moves for i in part) for part in parts]
    kernel_input = bytearray(cm.tobytes())
    for b in maps: kernel_input.extend(b)
    kernel_input.extend(allow)
    kernel_input.extend(struct.pack("<I", ci[solved[:24]]))
    for sites in (AS,BS): kernel_input.extend(struct.pack("<Q", code_colors(solved,sites)))
    rng = Random(231701)
    def scramble(n):
        w = []
        for _ in range(n):
            w.append(rng.choice([m for m in range(16) if not w or allow[16*w[-1]+m]]))
        return w
    cycles = json.loads((HERE/"center-three-cycles-v1.json").read_text())
    if a.real_targets:
        manifest = json.loads((a.real_targets/"manifest.json").read_text())
        raw = (a.real_targets/"targets.tsv").read_bytes()
        require(sha256(raw).hexdigest() == manifest["sha256"]["targets.tsv"], "target manifest")
        rows = [line.split() for line in raw.decode().splitlines()]
        require(0 < len(rows) <= 120, "target count")
        targets = [bytes.fromhex(h) for _,h in rows]
        require(all(len(s)==60 and sha256(s).hexdigest()==k for (k,_),s in zip(rows,targets)),
                "target identity")
        kinds = ["frozen-target"]*len(targets)
    else:
        paths = [scramble(23) for _ in range(32)]
        targets = [play(solved,w) for w in paths]
        kinds = ["random-23"]*len(targets)
        for s,w in zip(targets,paths): check(s,undo(w),limit=23)
    for i,row in enumerate(cycles[:12]):
        u,v = scramble(6),scramble(5)
        k = [int(x,16) for x in row[3]]
        slot = i%3
        w = (k+u+undo(v) if slot==0 else u+k+undo(v) if slot==1 else u+undo(v)+k)
        state = play(solved,w)
        check(state,undo(w),limit=23)
        targets.append(state)
        kinds.append("planted")
    target_data = bytearray(struct.pack("<I",len(targets)))
    for s in targets:
        left = array("H", (ci[bytes(s[j] for j in q)] for q in perms))
        target_data.extend(struct.pack("<QQQ",code_edge(s),code_colors(s,AS),code_colors(s,BS)))
        target_data.extend(left.tobytes())
    prepared = time.perf_counter()
    with tempfile.TemporaryDirectory(prefix="fto-center-join-") as tmp:
        d = Path(tmp)
        inp,tf,kf = d/"kernel-input",d/"targets",d/"kernel"
        inp.write_bytes(kernel_input);tf.write_bytes(target_data)
        for src,exe in ((HERE.parent/"global_checker_center_kernel.cpp",d/"kernel-gen"),
                        (HERE/"center_join_interleaved.cpp",d/"join")):
            subprocess.run(["c++","-O3","-std=c++17",str(src),"-o",str(exe)],check=True)
        with inp.open("rb") as f:
            kernel_report = json.loads(subprocess.check_output([d/"kernel-gen",kf],stdin=f))
        with inp.open("rb") as f:
            result = json.loads(subprocess.check_output([d/"join",kf,tf],stdin=f))
    solved_rows = []
    for i,(s,row,kind) in enumerate(zip(targets,result["cases"],kinds)):
        if row["length"]<0: continue
        u,v,ku,kv = ([int(c,16) for c in p] for p in row["parts"])
        k = ku+undo(kv)
        slot = row["slot"]
        forward = k+u+undo(v) if slot==0 else u+k+undo(v) if slot==1 else u+undo(v)+k
        require(len(forward)==row["length"]<=23 and play(solved,forward)==s,"join witness")
        check(s,undo(forward),limit=23)
        solved_rows.append(dict(index=i,kind=kind,length=len(forward),
                                scramble="".join(format(m,"x") for m in forward)))
    require(sum(r["kind"]=="planted" for r in solved_rows)==12,"planted recovery")
    report = dict(seed=231701, random_targets=kinds.count("random-23"),
        frozen_targets=kinds.count("frozen-target"), planted_targets=12,
        input_sha256=sha256(target_data).hexdigest(),
        kernel_actions=kernel_report["nonidentity_actions"],
        halves=result["halves"], matches=[r["matches"] for r in result["cases"]],
        kernel_checks=sum(r["kernel_checks"] for r in result["cases"]),
        random_solved=sum(r["kind"]=="random-23" for r in solved_rows),
        frozen_solved=sum(r["kind"]=="frozen-target" for r in solved_rows),
        planted_solved=sum(r["kind"]=="planted" for r in solved_rows), witnesses=solved_rows,
        setup_seconds=prepared-start, join_seconds=result["seconds"],
        total_seconds=time.perf_counter()-start,
        scope="Frozen targets or random legal 23-turn scrambles, plus planted controls. Only corner/edge "
               "6+6 joins with one <=12 center kernel action in any of three slots. "
              "All hits dual-replayed. No global coverage credit.")
    a.output.write_text(json.dumps(report,indent=2)+"\n")
    print(json.dumps({k:v for k,v in report.items() if k not in ("witnesses","matches")},indent=2))


if __name__=="__main__":
    main()
