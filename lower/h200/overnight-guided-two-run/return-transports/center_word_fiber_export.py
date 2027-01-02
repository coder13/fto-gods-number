"""Export the graph-product normal-form counting problem.

The four opposite-face axes each generate C3 x C3. Their single turns
have cost one and their nontrivial double turns cost two.
"""
from pathlib import Path
import json, os, struct, sys

sys.dont_write_bytecode = True
root = Path(__file__).resolve().parent
project = Path(os.environ.get("FTO_PROJECT", root.parents[1]))
sys.path.insert(0, str(project))
from model import identity, moves, frames, step, group_actions
from global_checker_guard_slice_seeds import S, transform

colors = ((39, 40, 42, 43), (36, 37, 38, 41))
codes = struct.unpack("<369600I", (root/"center-codes.bin").read_bytes())
rank = {v: i for i, v in enumerate(codes)}
digits = [{v: i for i, v in enumerate(cs)} for cs in colors]
def pair(x):
    return tuple(rank[sum(digits[s][x[j]] << (2*i) for i, j in enumerate(S[s]))]
                 for s in range(2))
def action(p):
    out = bytearray([0])
    for s in range(2):
        assert {p[j] for j in S[s]} == set(S[s])
        out.extend(S[s].index(p[j]) for j in S[s])
        out.extend(range(4))
    return out

opp = [(i, j) for i in range(8) for j in range(i+1, 8)
       if step(moves[i], moves[j]) == step(moves[j], moves[i])]
assert len(opp) == 4 and sorted(i for p in opp for i in p) == list(range(8))
assert all(step(moves[i], moves[i]) == moves[i+8] for i in range(8))
doubles = [step(moves[a], moves[b]) for i, j in opp
           for a in (i, i+8) for b in (j, j+8)]
normal_moves = list(moves) + doubles
assert len(set(normal_moves)) == 32
for p, c in group_actions():
    hp = bytes(p.index(i) for i in range(60))
    assert {step(hp, step(m, p)) for m in moves} == set(moves)
    assert {step(hp, step(m, p)) for m in doubles} == set(doubles)
    assert {transform(f, p, c) for f in frames} == set(frames)
with (root/"center-word-fiber-moves.bin").open("wb") as f:
    for p in normal_moves:
        f.write(action(p))
with (root/"center-word-fiber-goals.bin").open("wb") as f:
    for f0 in frames:
        f.write(struct.pack("<II", *pair(f0)))
queries = set()
for name in ("two", "three"):
    for line in (root/("fiber-"+name+"-move-cover.tsv")).read_text().splitlines():
        queries.add(int(line.split()[1]))
with (root/"center-word-fiber-queries.bin").open("wb") as f:
    for k in sorted(queries):
        f.write(struct.pack("<Q", k))
print("opposite axes", opp, "queries", len(queries))
