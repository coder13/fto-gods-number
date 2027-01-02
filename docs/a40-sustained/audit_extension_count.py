"""A conservative two-turn extension using saved slice histograms.

Each affected block contributes one entrance of length at most 14.
Use a B ball of radius 9-d, then one fixed d-turn tail. For each
(lane, tail) the retained slices are disjoint, so the sum of the k
smallest slice sizes is safe even without knowing their ordering.
"""
from collections import Counter, defaultdict
from itertools import accumulate
from operator import itemgetter
from pathlib import Path
from hashlib import sha256
from time import perf_counter
import json, os

root = Path(os.environ["FTO_PANEL_ROOT"]).resolve()
data = root/'jan1-gpu/data'
model = json.loads((data/'model.json').read_text())
plan = json.loads((data/'plan.json').read_text())
panel = json.loads((data/'pipeline.json').read_text())['panels']['held_out']
inputs = root/'jan1-cover/input2.txt'
# prepare.py writes two groups of 81 nonempty-distance histograms
# at the end of input2.txt. The final group is checkerboard B.
bins = [list(map(int,r.split())) for r in inputs.read_text().splitlines()[-81:]]
def lower_sizes(radius):
    sizes = sorted(sum(row[:radius]) + (i==0) for i,row in enumerate(bins))
    return [0] + list(accumulate(sizes))

turn = [itemgetter(*(x-24 for x in r[24:36])) for r in model[1:]]
A = (0,1,2,5,8,9,10,13)
actions = defaultdict(dict)
for row in (data/'edge-actions.txt').read_text().splitlines():
    values = list(map(int,row.split()))
    actions[tuple(values[:12])][values[12:].index(0)] = bytes(values[12:])+bytes(244)
# The 12 colour permutations per site action move each label to zero
# exactly once. Only these first-label-zero images can be the minimum.
if len(actions)!=48 or any(len(v)!=12 for v in actions.values()):
    raise ValueError('Requires the 48 by 12 site and colour table')
maps = [(p[0],itemgetter(*p),col) for p,col in actions.items()]
def orbit(e):
    images = [bytes(f(e)).translate(col[e[pos]]) for pos,f,col in maps]
    key = min(images)
    return key,images.count(key)

def lane_slices():
    for i,p in enumerate(plan):
        e = tuple((p['edge']>>(4*j))&15 for j in range(12))
        for lane,line in enumerate(p['lanes']):
            n = int(line.split()[3])
            for t in range(81):
                out = turn[A[lane]](e)
                for j,b in enumerate((3,4,6,7)):
                    for _ in range((t//3**j)%3):
                        out = turn[b](out)
                yield n,i,lane,t,out

def count():
    start = perf_counter()
    sources = list(lane_slices())
    first = {orbit(e)[0] for *_,e in sources}
    held = sum(int(s.split()[3])*11520*f
               for row in plan[2:] for s,f in zip(row['lanes'],row['fresh']))
    base = max(0, held - panel['uncovered'])
    total = base
    # The original experimental ledger already reserved these edge classes.
    binary=(Path(__file__).resolve().parent/'model').read_bytes()
    offset=2*60+17*60+11520*24+576*120
    prior_ids=map(int,(Path(__file__).resolve().parent/'seen-edges.txt').read_text().split())
    prior={bytes(x-24 for x in binary[offset+13*i:offset+13*i+12]) for i in prior_ids}
    reserved = set(first) | prior
    paid = panel['fresh_slices']
    census = 654336112126691174304
    details = []
    for depth in (1,2):
        size = lower_sizes(9-depth)
        taken = Counter()
        owners = {}
        for n,i,lane,t,edge in sources:
            if i<2:
                continue
            for a in A:
                step = turn[a](edge)
                for b in ((-1,) if depth==1 else range(16)):
                    if b>=0 and a%8==b%8:
                        continue
                    key,st = orbit(step if b<0 else turn[b](step))
                    if key in reserved:
                        taken['previous'] += 1
                    elif st!=1:
                        taken['nonfree'] += 1
                    else:
                        if key in owners:
                            taken['contested_excess'] += 1
                        info = (n,i,lane,a,b,t)
                        if key not in owners or info>owners[key]:
                            owners[key] = info
        groups = Counter(v[:-1] for v in owners.values())
        added = sum(v[0]*size[k] for v,k in groups.items())
        reserved.update(owners)
        paid += len(owners)
        total += added
        max_time = 720*3600*total/census
        details.append(dict(depth=depth,ball_lowest_slice=size[1],ball_size=size[-1],
                         excluded=taken,additional_free_edge_classes=len(owners),
                         charged_free_edge_classes=paid,groups=len(groups),
                         additional_position_classes_bound=added,cumulative_bound=total,
                         volume_factor=total/base,max_total_seconds_at_720h_volume=max_time,
                         required_equivalents=(census+total-1)//total,
                         complete_repetitions_using_only_fresh_edges=414834//paid,
                         cumulative_local_seconds=perf_counter()-start))
    return dict(scope="Archived A40 panel, relative to the two original controls. Excludes previous edge orbits at every layer. Computational inputs assumed. This measures representable volume, with no global schedule or verified runtime.",
                sha256={p.name:sha256(p.read_bytes()).hexdigest() for p in
                        (data/'model.json',data/'edge-actions.txt',data/'plan.json',data/'pipeline.json',inputs)},
                original=base, original_edge_orbits_plus_controls=len(first),
                original_warm_seconds=panel['pipeline']['warm_s'],layers=details)

if __name__=='__main__':
    print(json.dumps(count(),indent=2))
