"""Export one side of the frozen universal guard routes for physical checking.

Usage: python3 export_universal.py MODEL_JSON UNIVERSAL_JSON ROUTES_JSON SIDE OUTPUT_TSV
The output uses the same format as entries.tsv. All routes are replayed
on center labels, and target membership is checked against the selection.
"""
import json
import itertools
import sys
from pathlib import Path

model = json.loads(Path(sys.argv[1]).read_text())
plan = json.loads(Path(sys.argv[2]).read_text())
routes = json.loads(Path(sys.argv[3]).read_text())
side = int(sys.argv[4])
assert side in (0,1)
moves = [bytes.fromhex(m) for m in model["moves"]]
slots = sorted(i for f in ((3,4,6,7),(0,1,2,5))[side] for i in range(36+3*f,39+3*f))
def partitions(s):
    if not s:
        yield ()
        return
    a, *rest = s
    for b,c in itertools.combinations(rest,2):
        for p in partitions([v for v in rest if v != b and v != c]):
            yield ((a,b,c),) + p
parts = list(partitions(slots))
assert len(parts) == len(routes[side]) == 15400
labels = [tuple(next(j for j,t in enumerate(p) if i in t) for i in slots) for p in parts]
selected = set(plan["selected_indices"][side])
lines = ["side\tsource_index\tselected_index\tword\tsource_labels\ttarget_labels"]
for i,route in enumerate(routes[side]):
    assert route is not None
    word,j = route
    assert len(word) <= 2 and j in selected
    state = dict(zip(slots,labels[i]))
    for m in word:
        state = {k:state[moves[m][k]] for k in slots}
    actual = [state[k] for k in slots]
    target = labels[j]
    assert all((actual[a] == actual[b]) == (target[a] == target[b])
               for a in range(12) for b in range(12))
    lines.append("\t".join((str(side),str(i),str(j),",".join(map(str,word)),
        ",".join(map(str,labels[i])),",".join(map(str,target)))))
Path(sys.argv[5]).write_text("\n".join(lines)+"\n")
print(f"side {side}: {len(parts)} routes replayed, {len(selected)} selected partitions")
