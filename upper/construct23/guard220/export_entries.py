"""Export side-partition access witnesses from the frozen guard220 selection.

Usage: python3 export_entries.py MODEL_JSON SELECTIVE_JSON OUTPUT_TSV
This checks only partitions of twelve center sites. It does not search
full states or establish any 21/22/23-turn solution.
"""
import itertools
import json
import sys
from pathlib import Path

model = json.loads(Path(sys.argv[1]).read_text())
selection = json.loads(Path(sys.argv[2]).read_text())
moves = [bytes.fromhex(x) for x in model["moves"]]
words = [()] + [(i,) for i in range(16)] + list(itertools.product(range(16), repeat=2))

def partitions(s):
    if not s:
        yield ()
        return
    a = min(s)
    for b, c in itertools.combinations(sorted(s - {a}), 2):
        for rest in partitions(s - {a, b, c}):
            yield ((a, b, c),) + rest

def image(word, part):
    def pull(i):
        for m in reversed(word):
            i = moves[m][i]
        return i
    return tuple(sorted(tuple(sorted(pull(i) for i in t)) for t in part))

def labels(slots, part):
    return ",".join(str(next(j for j,t in enumerate(part) if i in t)) for i in slots)

all_seeds = {tuple(sorted(bytes.fromhex(p)[i] for i in (41,43,51)))
             for p, _ in model["group"]}
lines = ["side\tsource_index\tselected_index\tword\tsource_labels\ttarget_labels"]
for side, faces in enumerate(((3,4,6,7), (0,1,2,5))):
    slots = sorted(i for f in faces for i in range(36+3*f,39+3*f))
    domain = set(slots)
    parts = list(partitions(domain))
    assert len(parts) == 15400 and len(set(parts)) == 15400
    seeds = {t for t in all_seeds if set(t) <= domain}
    near_seeds = seeds | {tuple(sorted(m[i] for i in t)) for m in moves for t in seeds}
    far = [i for i,p in enumerate(parts) if not any(t in near_seeds for t in p)]
    assert len(far) == 1193
    # Pull target partitions backwards through actual words. First witness
    # has minimum length, with deterministic word and selection tie breaks.
    chosen = selection["selected_partition_indices"][side]
    witnesses = {}
    for word in words:
        for j in chosen:
            p = image(word, parts[j])
            witnesses.setdefault(p, (j, word))
    missing = [i for i in far if parts[i] not in witnesses]
    assert len(missing) == 1
    expected = tuple(tuple(t) for t in selection["uncovered_side_partitions"][side][0])
    assert parts[missing[0]] == expected
    for i in far:
        if i in missing:
            continue
        j, word = witnesses[parts[i]]
        assert image(word, parts[j]) == parts[i]
        lines.append("\t".join((str(side),str(i),str(j),
            ",".join(map(str,word)), labels(slots,parts[i]), labels(slots,parts[j]))))
    print(f"side {side}: {len(far)-len(missing)} witnessed far partitions; missing {missing[0]}")
Path(sys.argv[3]).write_text("\n".join(lines)+"\n")
