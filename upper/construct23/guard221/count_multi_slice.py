"""Count literal states in GuardMultiSliceCorners, without symmetry expansion.

Usage: python3 count_multi_slice.py MODEL_JSON MULTI_LEAN EXPANDED_LEAN
"""
import ast
from collections import Counter
import hashlib
import json
import re
import sys
from pathlib import Path

m = json.loads(Path(sys.argv[1]).read_text())
src = Path(sys.argv[2]).read_text()
bank = Path(sys.argv[3]).read_text()
a = bank.index("[", bank.index("def words :"))
b = bank.index("\n]", a) + 2
words = ast.literal_eval(bank[a:b])
entrances = [ast.literal_eval("[" + v + "]")
             for v in re.findall(r"^  \(\[([0-9,]+)\], ⟨false,", src, re.M)]
moves = [bytes.fromhex(x) for x in m["moves"]]
solved = bytes.fromhex(m["solved"])


def play(word):
    s = solved
    for move in word:
        s = bytes(s[i] for i in moves[move])
    return s


bases = [play(e) for e in entrances]
assert all(len(e) <= 5 for e in entrances)
assert all(len(w) <= 16 for w in words)
assert len({s[24:] for s in bases}) == len(bases)
states = {play(e + w) for e in entrances for w in words}
assert len(states) == len(entrances) * len(words)
group = [tuple(bytes.fromhex(y) for y in g) for g in m["group"]]
assert len(group) == 576
assert all(set(p[24:]) == set(range(24, 60)) and set(p) == set(c) == set(range(60))
           for p, c in group)
body_images = {bytes(c[s[p[i]]] for i in range(24, 60)) for s in bases for p, c in group}
# Every body image identifies the entrance and action. Each action is
# bijective, so the distinct corner states for that body stay distinct.
assert len(body_images) == len(bases) * len(group)
assert all(play(e + w)[24:] == play(e)[24:] for e in entrances for w in words)
print(json.dumps({
    "charged_word_lengths": dict(sorted(Counter(len(e) + len(w) for e in entrances for w in words).items())),
    "distinct_images_with_certificate_at_most_20": sum(len(e) + len(w) <= 20 for e in entrances for w in words) * len(group),
    "entrances": len(entrances),
    "corner_words": len(words),
    "distinct_literal_states": len(states),
    "distinct_bodies": len({s[24:] for s in states}),
    "distinct_body_images": len(body_images),
    "paired_actions": len(group),
    "distinct_full_state_images": len(body_images) * len(words),
    "sha256_sorted_literal_states": hashlib.sha256(b"".join(sorted(states))).hexdigest(),
}, indent=2))
