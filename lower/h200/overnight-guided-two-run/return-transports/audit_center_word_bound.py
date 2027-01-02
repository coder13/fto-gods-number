"""Check canonical-word counts by short physical enumeration and automaton totals."""
from collections import Counter
from pathlib import Path
import json, os, sys, time

sys.dont_write_bytecode = True
root = Path(__file__).resolve().parent
project = Path(os.environ.get("FTO_PROJECT", root.parents[1]))
sys.path.insert(0, str(project))
from model import moves, frames, step
from global_checker_guard_slice_seeds import S

t = time.monotonic()
report = json.loads((root/"center-word-bound.json").read_text())
plan = json.loads((project/"results/global-checker-guard-selected-slices.json").read_text())
named = [bytes.fromhex(o["representative"]) for r in plan["rows"] for o in r["color_orbits"]]
colors = {39, 40, 42, 43}
colors1 = (39, 40, 42, 43)
codes = []
raw = (root/"center-codes.bin").read_bytes()
import struct
codes = struct.unpack("<369600I", raw)
def palette(rank):
    return bytes(colors1[(codes[rank] >> (2*i)) & 3] for i in range(12))
targets = named + [palette(2303), palette(29)]
allow = [[i%8 != j%8 and (i%8 < j%8 or step(moves[i], moves[j]) != step(moves[j], moves[i]))
          for j in range(16)] for i in range(16)]
goals = [f for f in frames if {f[j] for j in S[0]} == colors]
assert len(goals) == report["goal_frames"]
cumulative = Counter(bytes(f[j] for j in S[0]) for f in goals)
level = [(f, -1) for f in goals]
for d in range(5):
    stat = report["all_palettes"][d]
    assert sum(cumulative.values()) == int(stat["total_words"])
    assert max(cumulative.values()) == int(stat["max_words"])
    assert int(stat["min_words"]) == 0  # Far fewer words than palettes at these depths.
    assert all(cumulative[p] == int(row["cumulative_words"][d])
               for p, row in zip(targets, report["targets"]))
    if d == 4:
        break
    next_level = []
    for x, prev in level:
        for m in range(16):
            if prev >= 0 and not allow[prev][m]:
                continue
            y = step(x, moves[m])
            cumulative[bytes(y[j] for j in S[0])] += 1
            next_level.append((y, m))
    level = next_level

# Count the longer language independently of the center transition tables.
last = [len(goals)] * 16
total = len(goals)
for d in range(1, 23):
    if d == 1:
        last = [len(goals)] * 16
    else:
        last = [sum(last[i] for i in range(16) if allow[i][j]) for j in range(16)]
    total += sum(last)
    assert total == int(report["all_palettes"][d]["total_words"]), d
out = dict(short_physical_depth=4, automaton_depth=22, goal_frames=len(goals),
           checked_targets=len(targets), seconds=time.monotonic()-t)
(root/"center-word-audit.json").write_text(json.dumps(out, indent=2)+"\n")
print(json.dumps(out), flush=True)
