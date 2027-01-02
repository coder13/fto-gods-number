"""Independently replay the exported side words on color labels.

Usage: python3 audit_entries.py MODEL_JSON SELECTIVE_JSON ENTRIES_TSV
Checks the source and target indices, all words, and the exact far-side
complement. No full-state solver is invoked.
"""
import csv
import itertools
import json
import sys
from pathlib import Path

model = json.loads(Path(sys.argv[1]).read_text())
sel = json.loads(Path(sys.argv[2]).read_text())
moves = [bytes.fromhex(m) for m in model["moves"]]

def enumerate_partitions(s):
    if not s:
        yield ()
        return
    x, *rest = s
    for y, z in itertools.combinations(rest, 2):
        for p in enumerate_partitions([v for v in rest if v != y and v != z]):
            yield ((x,y,z),) + p

def canonical(values):
    names = {}
    return tuple(names.setdefault(v, len(names)) for v in values)

def pattern(slots, partition):
    return tuple(next(j for j,t in enumerate(partition) if i in t) for i in slots)

def apply(slots, colors, word):
    state = dict(zip(slots, colors))
    for m in word:
        state = {i: state[moves[m][i]] for i in slots}
    return canonical(state[i] for i in slots)

rows = list(csv.DictReader(Path(sys.argv[3]).open(), delimiter="\t"))
seeds = {tuple(sorted(bytes.fromhex(p)[i] for i in (41,43,51)))
         for p, _ in model["group"]}
for side, faces in enumerate(((3,4,6,7),(0,1,2,5))):
    slots = sorted(i for f in faces for i in range(36+3*f,39+3*f))
    partitions = list(enumerate_partitions(slots))
    patterns = [pattern(slots,p) for p in partitions]
    triples = {t for t in seeds if set(t) <= set(slots)}
    def guard(colors):
        d = dict(zip(slots, colors))
        return any(d[a] == d[b] == d[c] for a,b,c in triples)
    far = {i for i,p in enumerate(patterns)
           if not guard(p) and all(not guard(apply(slots,p,[m])) for m in range(16))}
    seen = set()
    selected = set(sel["selected_partition_indices"][side])
    for r in (r for r in rows if int(r["side"]) == side):
        i,j = int(r["source_index"]),int(r["selected_index"])
        word = [int(x) for x in r["word"].split(",") if x]
        assert i not in seen and i in far and j in selected and len(word) <= 2
        seen.add(i)
        a = tuple(map(int,r["source_labels"].split(",")))
        b = tuple(map(int,r["target_labels"].split(",")))
        assert a == patterns[i] and b == patterns[j]
        assert apply(slots,a,word) == canonical(b)
    missing = {i for i in far if i not in seen}
    assert len(missing) == 1
    assert partitions[next(iter(missing))] == tuple(
        tuple(t) for t in sel["uncovered_side_partitions"][side][0])
    print(f"side {side}: {len(seen)} replayed, {len(missing)} exceptional")
assert len(rows) == 2384
