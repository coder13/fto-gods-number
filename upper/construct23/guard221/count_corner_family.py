"""Count paired images of the two kernel-checked selected-corner families.

Usage: python3 count_corner_family.py MODEL_JSON GUARD_SELECTED_LEAN
The digest is over sorted distinct 60-byte states. Counts are native
computations, conditional on the native model matching the Lean export.
"""
import ast
import hashlib
import json
import sys
from collections import Counter
from pathlib import Path

model = json.loads(Path(sys.argv[1]).read_text())
source = Path(sys.argv[2]).read_text()
start = source.index("[", source.index("def words :"))
end = source.index("\n]", start) + 2
words = ast.literal_eval(source[start:end])
solved = bytes.fromhex(model["solved"])
moves = [bytes.fromhex(x) for x in model["moves"]]
group = [tuple(bytes.fromhex(y) for y in x) for x in model["group"]]


def play(word):
    s = solved
    for m in word:
        s = bytes(s[i] for i in moves[m])
    return s


def act(g, s):
    p, c = g
    return bytes(c[s[p[i]]] for i in range(60))


families = [{play(prefix + w) for w in words}
            for prefix in ([8, 9, 8, 1], [9, 0, 1, 0])]
assert words and all(len(f) == len(words) for f in families)
assert families[0].isdisjoint(families[1])
images = [{act(g, s) for s in f for g in group} for f in families]
stabilizers = Counter(sum(act(g, s) == s for g in group)
                      for f in families for s in f)
union = images[0] | images[1]
print(json.dumps({
    "literal_states": sum(map(len, families)),
    "image_counts": list(map(len, images)),
    "image_overlap": len(images[0] & images[1]),
    "distinct_full_states": len(union),
    "stabilizer_histogram": dict(stabilizers),
    "sha256_sorted_states": hashlib.sha256(b"".join(sorted(union))).hexdigest(),
}, indent=2))
