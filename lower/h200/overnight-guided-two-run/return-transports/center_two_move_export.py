"""Export all <=2-move center actions for the full side-slice repair."""
from pathlib import Path
import json, os, struct, sys

sys.dont_write_bytecode = True
root = Path(__file__).resolve().parent
cap = 1 if "--one" in sys.argv else 2
prefix = "center-one-move" if cap == 1 else "center-two-move"
project = Path(os.environ.get("FTO_PROJECT", root.parents[1]))
sys.path.insert(0, str(project))
from model import moves, identity, step, group_actions
from global_checker_guard_slice_seeds import S, inv

colors0, colors1 = (39, 40, 42, 43), (36, 37, 38, 41)
digit = {c: i for i, c in enumerate(colors0)}
codes = struct.unpack("<369600I", (root/"center-codes.bin").read_bytes())
rank = {v: i for i, v in enumerate(codes)}
plan = json.loads((project/"results/global-checker-guard-selected-slices.json").read_text())
named = [bytes.fromhex(o["representative"]) for r in plan["rows"] for o in r["color_orbits"]]
holes = json.loads((root/"center-source-cover.json").read_text())["targets"]
targets = [r["slice"] for r in holes if r["unowned"]]
assert len(targets) == 18

# Identical center-site actions need only their shortest word.
words = {}
def add(w, p):
    words.setdefault(p[36:], (w, p))
add((), identity)
for i, a in enumerate(moves):
    add((i,), a)
if cap == 2:
    for i, a in enumerate(moves):
        for j, b in enumerate(moves):
            add((i, j), step(a, b))

swap, same = set(), set()
for p, c in group_actions():
    hp = inv(p)
    if p[S[0][0]] in S[1]:
        for _, w in words.values():
            pos = [w[hp[j]] for j in S[1]]
            assert set(pos) == set(S[0])
            perm = bytes(pos.index(j) for j in S[0])
            col = bytes(colors0.index(c[v]) for v in colors1)
            swap.add(perm+col)
    else:
        for _, w in words.values():
            pos = [w[hp[j]] for j in S[0]]
            assert set(pos) == set(S[0])
            shifts = [2*S[0].index(j) for j in pos]
            for s in targets:
                v = sum(digit[c[color]] << shift for color, shift in zip(named[s], shifts))
                same.add((rank[v], s))
with (root/(prefix+"-actions.bin")).open("wb") as f:
    for a in sorted(swap):
        f.write(a)
with (root/(prefix+"-same.bin")).open("wb") as f:
    for row in sorted(same):
        f.write(struct.pack("<II", *row))
print("center words", len(words), "swap actions", len(swap), "same-side pairs", len(same))
