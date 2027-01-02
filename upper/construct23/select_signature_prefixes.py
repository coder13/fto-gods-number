"""Reproduce the untrusted selection, then compare to the checked Lean manifest."""
from itertools import product
from pathlib import Path
import sys

root = Path(sys.argv[1])
rows = [list(map(int, line.split(","))) for line in
        (root / "model.txt").read_text().splitlines()]
moves, tips, rings, solved = rows[:16], rows[16:19], rows[19], tuple(rows[20])
old = [tuple(map(int, line.split(","))) if line else () for line in
       (root / "prefixes.txt").read_text().splitlines()]

def run(word):
    state = solved
    for move in word:
        state = tuple(state[i] for i in moves[move])
    return state

def code(a, b, c):
    return min(65536*a + 256*b + c, 65536*b + 256*c + a,
               65536*c + 256*a + b)

def signature(state):
    ring = tuple(code(*(state[rings[3*f+i]] for i in range(3)))
                 for f in range(4))
    tip = tuple(sorted(65536*state[tips[0][i]] + 256*state[tips[1][i]] +
                       state[tips[2][i]] for i in range(12)))
    return ring + tip

def packed(sig):
    n = 0
    for x in sig:
        n = n * 16777216 + x
    return n

seen = {packed(signature(run(w))) for w in old}
assert len(seen) == len(old)
extra = []
for depth in range(4):
    for word in product(range(16), repeat=depth):
        k = packed(signature(run(word)))
        if k not in seen:
            seen.add(k)
            extra.append(word)
manifest = Path(__file__).with_name("MixedSignatureExamples.lean").read_text()
expected = "def extra : List (List Move) := :="
body = manifest.split("def extra : List (List Move) := [", 1)[1].split("\n\n", 1)[0]
import ast
stored = [tuple(x) for x in ast.literal_eval("[" + body)]
assert extra == stored, "selection differs from checked manifest"
print(f"{len(old)} baseline, {len(extra)} additional, {len(seen)} distinct")
