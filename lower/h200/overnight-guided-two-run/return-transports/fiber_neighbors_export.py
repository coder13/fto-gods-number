"""Export center-only symmetry actions and one-move target fibers."""
from pathlib import Path
import json, os, struct, sys

sys.dont_write_bytecode = True
root = Path(__file__).resolve().parent
project = Path(os.environ.get("FTO_PROJECT", root.parents[1]))
sys.path.insert(0, str(project))
from model import moves, identity, step, group_actions
from global_checker_guard_slice_seeds import S

colors = ((39, 40, 42, 43), (36, 37, 38, 41))
def action(p, c):
    out = bytearray()
    for side in range(2):
        src = 0 if p[S[side][0]] in S[0] else 1
        assert {p[j] for j in S[side]} == set(S[src])
        perm = bytes(S[src].index(p[j]) for j in S[side])
        col = bytes(colors[side].index(c[v]) for v in colors[src])
        if side == 0:
            out.append(src)
        out.extend(perm + col)
    assert len(out) == 33
    return out
with (root/"fiber-actions.bin").open("wb") as f:
    for p, c in group_actions():
        f.write(action(p, c))
words = {(identity[36:]): ((), identity)}
def add(w, p):
    words.setdefault(p[36:], (w, p))
for i, p in enumerate(moves):
    add((i,), p)
two = "--two" in sys.argv or "--three" in sys.argv
three = "--three" in sys.argv
if two:
    for i, a in enumerate(moves):
        for j, b in enumerate(moves):
            add((i, j), step(a, b))
    if three:
        for i, a in enumerate(moves):
            for j, b in enumerate(moves):
                ab = step(a, b)
                for k, c in enumerate(moves):
                    add((i, j, k), step(ab, c))
else:
    del words[identity[36:]]
suffix = "-three" if three else "-two" if two else ""
with (root/("fiber-moves"+suffix+".bin")).open("wb") as f:
    for _, p in words.values():
        # Moves preserve the two center alphabets.
        f.write(action(p, bytes(range(60))))
if two:
    (root/("fiber-words"+suffix+".json")).write_text(json.dumps([w for w, _ in words.values()])+"\n")

codes = struct.unpack("<369600I", (root/"center-codes.bin").read_bytes())
rank = {v: i for i, v in enumerate(codes)}
digits = {v: i for i, v in enumerate(colors[0])}
def pr(p):
    return rank[sum(digits[v] << (2*i) for i, v in enumerate(p))]
plan = json.loads((project/"results/global-checker-guard-selected-slices.json").read_text())
named = [pr(bytes.fromhex(o["representative"])) for r in plan["rows"] for o in r["color_orbits"]]
holes = json.loads((root/"center-source-cover.json").read_text())["targets"]
targets = [(named[r["slice"]], q) for r in holes for q in r["unowned_ranks"]]
assert len(targets) == len(set(targets)) == 864
with (root/"fiber-targets.bin").open("wb") as f:
    for a, b in targets:
        f.write(struct.pack("<2I", a, b))
print("exported", len(targets), "center-pair targets")
