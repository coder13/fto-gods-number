"""Export the one-side center graph for a word-count upper bound."""
from pathlib import Path
import json, os, struct, sys

sys.dont_write_bytecode = True
root = Path(__file__).resolve().parent
project = Path(os.environ.get("FTO_PROJECT", root.parents[1]))
sys.path.insert(0, str(project))
from model import moves, frames, step
from global_checker_guard_slice_seeds import S

colors = (39, 40, 42, 43)
digit = {c: i for i, c in enumerate(colors)}
codes = struct.unpack("<369600I", (root/"center-codes.bin").read_bytes())
rank = {v: i for i, v in enumerate(codes)}
def palette_rank(p):
    return rank[sum(digit[c] << (2*i) for i, c in enumerate(p))]
goals = [palette_rank(bytes(f[j] for j in S[0])) for f in frames
         if all(f[j] in digit for j in S[0])]
plan = json.loads((project/"results/global-checker-guard-selected-slices.json").read_text())
named = [palette_rank(bytes.fromhex(o["representative"]))
         for r in plan["rows"] for o in r["color_orbits"]]
allowed = []
for i in range(8):
    for j in range(8):
        vals = {a%8 != b%8 and (a%8 < b%8 or
                step(moves[a], moves[b]) != step(moves[b], moves[a]))
                for a in (i, i+8) for b in (j, j+8)}
        assert len(vals) == 1
        allowed.append(int(vals.pop()))
perms = [bytes(S[0].index(m[j]) for j in S[0]) for m in moves]
with (root/"center-word-input.bin").open("wb") as f:
    f.write(struct.pack("<I", len(goals)))
    f.write(struct.pack(f"<{len(goals)}I", *goals))
    f.write(struct.pack("<26I", *(named + [2303, 29])))
    f.write(bytes(allowed))
    f.write(b"".join(perms))
print("exported", len(goals), "compatible goal frames and", len(named)+2, "targets")
