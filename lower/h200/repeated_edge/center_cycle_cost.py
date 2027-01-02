"""Measure constructive center-only costs using verified pure three-cycles."""
import argparse
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import time

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from model import identity, play, require, solved, undo
from extend23 import check
from family_wave_mixed_incidence_verify import AS, BS


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("output", type=Path)
    a = p.parse_args()
    require(not a.output.exists(), "fresh output")
    start = time.perf_counter()
    source = HERE / "center-three-cycles-v1.json"
    raw = source.read_bytes()
    require(sha256(raw).hexdigest() ==
            "b9e73988f7c1ca2f3794d0b40673b61a49c8856f2126cccd04dd59b037c05ead", "source hash")
    rows = json.loads(raw)
    require(len(rows) == 880, "cycle count")
    cycles = {}
    seen = set()
    for a0,b0,c0,w in rows:
        word = [int(x,16) for x in w]
        p0 = play(identity, word)
        expected = bytearray(identity)
        expected[a0], expected[b0], expected[c0] = b0,c0,a0
        require(p0 == bytes(expected), "pure physical-site cycle")
        check(play(solved, word), undo(word), limit=23)
        key = (a0,b0,c0)
        require(key not in seen, "duplicate cycle")
        seen.add(key)
        cycles[key] = min(cycles.get(key, 1000), len(word))
        rev = (a0,c0,b0)
        cycles[rev] = min(cycles.get(rev, 1000), len(word))
    # Normalize inverse costs to the best available verified witness.
    sides = []
    for sites in (AS, BS):
        index = {s:i for i,s in enumerate(sites)}
        goal_values = sorted({solved[s] for s in sites})
        require(len(goal_values) == 4, "palette")
        goal = sum(goal_values.index(solved[s]) << (2*i) for i,s in enumerate(sites))
        moves = []
        for (x,y,z),w in cycles.items():
            if x in index and y in index and z in index:
                moves.append((index[x],index[y],index[z],w))
        require(len(moves) == 440, "complete side")
        sides.append((goal, sorted(moves)))
    prepared = time.perf_counter()
    with tempfile.TemporaryDirectory(prefix="fto-center-cycle-cost-") as tmp:
        d = Path(tmp)
        inp = d/"cycles"
        inp.write_text("".join(f"{goal} {len(ms)}\n" +
            "".join(f"{x} {y} {z} {w}\n" for x,y,z,w in ms) for goal,ms in sides))
        exe = d/"cost"
        subprocess.run(["c++","-O3","-std=c++17",str(HERE/"center_cycle_cost.cpp"),
                        "-o",str(exe)],check=True)
        result = json.loads(subprocess.check_output([str(exe),str(inp)],text=True))
    hist = [Counter({int(k):v for k,v in s["histogram"].items()}) for s in result["sides"]]
    joint = Counter()
    for x,n in hist[0].items():
        for y,m in hist[1].items(): joint[x+y] += n*m
    require(sum(joint.values()) == 369600**2, "joint mass")
    report = dict(source_sha256=sha256(raw).hexdigest(), verified_cycles=len(rows),
        witness_lengths=dict(sorted(Counter(len(r[3]) for r in rows).items())),
        side_histograms=[dict(sorted(h.items())) for h in hist],
        joint_histogram=dict(sorted(joint.items())),
        joint_within={str(k):sum(n for d,n in joint.items() if d<=k)
                      for k in (10,12,14,16,18,20,22,23,24,30,40,60)},
        prepare_seconds=prepared-start, native_seconds=result["seconds"],
        total_seconds=time.perf_counter()-start,
        scope="Constructive upper costs using only the supplied pure center cycles; "
              "corners and edges fixed. Costs add across disjoint palettes. "
              "Not full-state distances or global coverage.")
    a.output.write_text(json.dumps(report,indent=2)+"\n")
    print(json.dumps({k:v for k,v in report.items() if k not in
                      ("side_histograms","joint_histogram")},indent=2))


if __name__ == "__main__":
    main()
