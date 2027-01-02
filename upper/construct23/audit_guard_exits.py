"""Light literal-frame screen of the existing 322-state guard family.

Pass the directory produced by ExportSignatureModel. No search results
are trusted by the Lean theorems.
"""
import ast
from pathlib import Path
import sys

root = Path(sys.argv[1])
repo = Path(__file__).parent
words_text = (repo / "GuardExpandedCornerFamily.lean").read_text()
words = ast.literal_eval(words_text.split("def words : List (List Move) := ", 1)[1]
                         .split("\n\ntheorem words_ok", 1)[0].strip())
rows = [list(map(int, x.split(","))) for x in (root / "model.txt").read_text().splitlines()]
moves, solved = rows[:16], tuple(rows[20])

def run(s, word):
    for m in word:
        s = tuple(s[i] for i in moves[m])
    return s

heads = [[9, 0, 1, 0], [8, 9, 8, 1]]
states = {run(solved, h+w): (b, j, len(h)+len(w))
          for b, h in enumerate(heads) for j, w in enumerate(words)}
assert len(states) == 322
one = two_same = two_other = 0
for s, (b, j, _) in states.items():
    for m in range(16):
        t = run(s, [m])
        if t in states and 1 + states[t][2] <= 23:
            one += 1
        for n in range(16):
            u = run(t, [n])
            if u in states and 2 + states[u][2] <= 23:
                if states[u][:2] == (b, j):
                    two_same += 1
                else:
                    two_other += 1
print(f"{len(states)} literal states; one-turn hits {one}; "
      f"two-turn self {two_same}, other {two_other}")
