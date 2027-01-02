"""Replay the selected source transports on the physical 60-site model."""
from collections import Counter
from pathlib import Path
import json, os, struct, sys, time

sys.dont_write_bytecode = True
root = Path(__file__).resolve().parent
project = Path(os.environ.get("FTO_PROJECT", root.parents[1]))
three = "--three" in sys.argv
name = "three" if three else "two"
sys.path.insert(0, str(project))
from model import solved, moves, frames, group_actions, step, play, undo
from global_checker_guard_slice_seeds import S, inv, transform

started = time.monotonic()
codes = struct.unpack("<369600I", (root/"center-codes.bin").read_bytes())
colors = ((39, 40, 42, 43), (36, 37, 38, 41))
def palette(rank, side):
    return bytes(colors[side][(codes[rank] >> (2*i)) & 3] for i in range(12))
targets = list(struct.iter_unpack("<II", (root/"fiber-targets.bin").read_bytes()))
words = json.loads((root/("fiber-words-"+name+".json")).read_text())
group = group_actions()
assert len(targets) == 864 and len(words) == (2913 if three else 225) and len(group) == 576
for p, c in group:
    hp = inv(p)
    assert all(step(hp, step(m, p)) in moves for m in moves)
    assert all(transform(f, p, c) in frames for f in frames)
weighted = "--weighted" in sys.argv
remaining = "--remaining" in sys.argv
assert sum((weighted, remaining, three)) <= 1
route_file = ("uniform-fiber-remaining-routes.tsv" if remaining else
              "uniform-fiber-weighted-routes.tsv" if weighted else "fiber-"+name+"-move-cover.tsv")
rows = [tuple(map(int, line.split())) for line in (root/route_file).read_text().splitlines()]
if weighted or remaining:
    assert all(budget == 23-len(words[wi]) for _, _, wi, _, budget in rows)
    rows = [r[:4] for r in rows]
assert len(rows) == 864 and [r[0] for r in rows] == list(range(864))
for t, key, wi, gi in rows:
    x = bytearray(solved)
    for side, rank in enumerate(targets[t]):
        for site, color in zip(S[side], palette(rank, side)):
            x[site] = color
    p, c = group[gi]
    moved = transform(play(bytes(x), words[wi]), p, c)
    a, b = key >> 19, key & ((1 << 19)-1)
    assert bytes(moved[j] for j in S[0]) == palette(a, 0)
    assert bytes(moved[j] for j in S[1]) == palette(b, 1)
    restored = play(transform(moved, inv(p), inv(c)), undo(words[wi]))
    assert restored == bytes(x)
costs = {}
for _, key, wi, _ in rows:
    costs[key] = max(costs.get(key, 0), len(words[wi]))
out = dict(scope="Physical transport and inverse replay of selected center-fiber "
                 "routes, with unrestricted edges and corners. No full source "
                 "fiber has been solved.",
           targets_replayed=len(rows), symmetries_checked=len(group),
           source_fibers=len({r[1] for r in rows}),
           source_required_budget_histogram=dict(Counter(23-c for c in costs.values())),
           tail_cost_histogram=dict(Counter(len(words[r[2]]) for r in rows)),
           seconds=time.monotonic()-started)
report_file = ("uniform-fiber-remaining-replay.json" if remaining else
               "uniform-fiber-weighted-replay.json" if weighted else "fiber-"+name+"-move-replay.json")
(root/report_file).write_text(json.dumps(out, indent=2)+"\n")
print(json.dumps(out), flush=True)
