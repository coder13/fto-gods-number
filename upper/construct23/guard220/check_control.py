"""Check the single Lean control against the native selection files.

Usage: python3 check_control.py MODEL_JSON SELECTIVE_JSON
No solution search or full-state enumeration is performed.
"""
import itertools
import json
import sys
from pathlib import Path

model = json.loads(Path(sys.argv[1]).read_text())
selection = json.loads(Path(sys.argv[2]).read_text())
slots = sorted(i for f in (3, 4, 6, 7) for i in range(36 + 3*f, 39 + 3*f))

def partitions(s):
    if not s:
        yield ()
        return
    a = min(s)
    for b, c in itertools.combinations(sorted(s - {a}), 2):
        for rest in partitions(s - {a, b, c}):
            yield ((a, b, c),) + rest

def labels(part):
    return [next(j for j, triple in enumerate(part) if i in triple) for i in slots]

index = selection["selected_partition_indices"][0][0]
assert index == 472
target = next(p for i, p in enumerate(partitions(set(slots))) if i == index)
moves = [bytes.fromhex(x) for x in model["moves"]]
pull = lambda i: moves[0][moves[1][i]]
source = tuple(sorted(tuple(sorted(pull(i) for i in triple)) for triple in target))
seeds = {tuple(sorted(bytes.fromhex(p)[i] for i in (41, 43, 51)))
         for p, _ in model["group"]}
seeds = {t for t in seeds if set(t) <= set(slots)}
def guarded(part):
    return bool(set(part) & seeds)
def image(m, part):
    return tuple(sorted(tuple(sorted(m[i] for i in t)) for t in part))
assert labels(source) == [0,1,1,2,2,3,1,2,3,0,0,3]
assert labels(target) == [0,0,1,0,2,2,3,1,3,1,2,3]
assert [slots.index(pull(i)) for i in slots] == [1,6,4,2,9,10,5,3,8,7,0,11]
assert not guarded(source)
assert all(not guarded(image(m, source)) for m in moves)
print("side 0 selected index 472; word [0,1]; source outside one-step guard")
