"""Count a one-turn expansion of the frozen selected A40 panel.

Uses paths of cost <=14, <=8 B turns, then one A turn. The frozen
block counts, action tables, pre-folding entry bound and subgroup
histogram are computational inputs. No worker solver or GPU required.
Run with python3 -B jan1-final-turn.py from the containing directory.
"""
from pathlib import Path
from collections import Counter
from operator import itemgetter
from hashlib import sha256
from time import perf_counter
import json

start = perf_counter()
root = Path(__file__).resolve().parent / "jan1-gpu"
data = root / "data"
plan = json.loads((data/'plan.json').read_text())
old = json.loads((root/'results.json').read_text())
base = old["panel"]["partial_credit"]
hist = old["checkerboard_layers"]
ball8 = sum(hist[:9])
side = (0,1,2,5,8,9,10,13)
turns = [itemgetter(*(i-24 for i in row[24:36])) for row in
         json.loads((data/'model.json').read_text())[1:]]
actions = []
for line in (data/'edge-actions.txt').read_text().splitlines():
    p = list(map(int,line.split()))
    actions.append((itemgetter(*p[:12]),bytes(p[12:])+bytes(244)))

def orbit(e):
    images = [bytes(g(e)).translate(c) for g,c in actions]
    key = min(images)
    return key,images.count(key)

def slices():
    for i,p in enumerate(plan):
        initial = bytes((p["edge"] >> (4*j)) & 15 for j in range(12))
        for lane,txt in enumerate(p['lanes']):
            tokens = txt.split()
            row = dict(zip(tokens[::2],map(int,tokens[1::2])))
            for trit in range(81):
                edge = turns[side[lane]](initial)
                for j,f in enumerate((3,4,6,7)):
                    for _ in range(trit//(3**j)%3):
                        edge = turns[f](edge)
                yield i,lane,row['blocks'],trit,edge

# Exclude all original edges, even discarded ones and both control lists.
sources = list(slices())
original = {orbit(e)[0] for *_,e in sources}
owners = {}
excluded = Counter()
for i,lane,n,t,edge in sources:
    if i < 2:
        continue
    for a in side:
        k,st = orbit(turns[a](edge))
        if k in original:
            excluded['original'] += 1
        elif st != 1:
            excluded['nonfree'] += 1
        else:
            if k in owners:
                excluded['contested_excess'] += 1
            # Use only one source slice per destination orbit.
            candidate = (n,i,lane,a,t)
            if k not in owners or candidate > owners[k]:
                owners[k] = candidate

# For each source lane and final turn, retain only the winning trit slices.
# Each discarded slice can cost no more than 11,520 positions per block.
# The bound does not depend on which trit corresponds to the entry.
counts = Counter(v[:4] for v in owners.values())
increment = 0
for (n,i,lane,a),k in counts.items():
    increment += n * max(0,ball8 - (81-k)*11520)
total = base+increment
orbits = 654336112126691174304
seconds = json.loads((data/'pipeline.json').read_text())['panels']['held_out']['pipeline']['warm_s']
max_seconds = total*720*3600/orbits
out = dict(scope="Lower bound within the historical twelve selected lists, relative to the original panel plus two control lists. No global novelty or full schedule inferred.",
           input_sha256={p.name:sha256(p.read_bytes()).hexdigest() for p in
                         [data/'plan.json', data/'pipeline.json', data/'model.json', data/'edge-actions.txt',root/'results.json']},
           original_classes=base, radius8=ball8, original_edge_orbits_with_controls=len(original),
           new_raw_slices=len(owners)+sum(excluded.values()), discarded_slices=excluded,
           retained_new_edge_orbits=len(owners), groups_retained=len(counts),
           groups_positive=sum(ball8>(81-k)*11520 for k in counts.values()),
           new_classes_at_least=increment, combined_classes_at_least=total,
           multiplier=total/base, original_panel_seconds=seconds,
           total_seconds_allowed_per_panel_if_repeatable=max_seconds,
           extra_seconds_allowed_if_repeatable=max_seconds-seconds,
           days_if_no_extra_cost_and_perfect_repetition=seconds*orbits/total/86400,
           max_panels_with_this_many_unused_free_edge_orbits=414834//(len(owners)+7683),
           panel_equivalents_at_this_lower_bound=(orbits+total-1)//total,
           local_count_seconds=perf_counter()-start)
print(json.dumps(out,indent=2))
