"""Transport several named, corner-specific solutions for each projected key.

No hit is credited for a blank colour assignment or an unchecked corner.
"""
from collections import Counter
from hashlib import sha256
from pathlib import Path
import argparse
import gzip
import json
from extend23 import check, rename
from global_return_seam import reduce_at
from model import group_actions, moves, require, solved, step
from run import fmt, parse

R = Path(__file__).resolve().parent/'results'
WIDTH = 576*11520


def offer(bank, x, w):
    if x not in bank or (len(w), w) < (len(bank[x]), bank[x]):
        bank[x] = w


def anchor(data):
    sym = [(p,c) for p,c in group_actions() if step(c,step(solved,p)) == solved]
    require(len(sym)==48 and {rename(p,[0])[0] for p,c in sym}==set(range(16)),
            'turn orbit')
    home, next_row = {}, {}
    for x,w in [(solved,[])] + [(bytes.fromhex(s),parse(v))
            for s,v in map(str.split,data.decode().splitlines())]:
        require(x[24:36]==solved[24:36] and all(x[i]==x[i+1]==x[i+2]
                for i in range(36,60,3)), 'unnamed template')
        check(x,w,20)
        for p,c in sym:
            y = step(c,step(x,p))
            v = rename(p,w)
            offer(home,y,v)
            offer(next_row,step(y,moves[0]),reduce_at(0,v))
    for bank in [home,next_row]:
        for x,w in bank.items():
            check(x,w,21)
    require(len(home)==len(next_row) and all(step(x,moves[0]) in next_row for x in home),
            'one-turn bijection')
    return home,next_row


def payload(folder):
    return b''.join((folder/f'returns{n}.tsv').read_bytes() for n in [6,7])


def summary(data):
    home, adj = anchor(data + (R/'global-return-seeds.tsv').read_bytes())
    require(sum(len(w)<=12 and x[24:]==solved[24:] for x,w in home.items())>=461,
            'lost previous returns')
    rows = []
    for d in range(12):
        source = adj if d else home
        named = Counter(x[24:] for x,w in source.items() if len(w)<=23-max(0,d-1))
        simple = sum(len(w)<=23-d for w in home.values())
        require(0<len(named)<=576 and max(named.values())<=11520 and
                sum(named.values())>=simple, 'row accounting')
        rows.append(dict(depth=d, plain=simple, completions=sum(named.values()),
                         named=len(named), full=sum(n==11520 for n in named.values())))
    # Capacity of one arbitrary supplied route with a specified cost.
    # This table is a necessary condition for *this* bank only. Longer
    # setups can never increase the number of available completions.
    budget = []
    for d in range(11,24):
        names = Counter(x[24:] for x,w in adj.items() if len(w)<=24-d)
        n = sum(names.values())
        require(0<n<=rows[11]['completions'],'setup capacity')
        budget.append(dict(setup=d, completions=n, named=len(names),
                           largest_single_family=max(names.values()),
                           routes_for_all=(WIDTH+n-1)//n))
    return dict(seed_digest=sha256(data).hexdigest(), home_rows=len(home), rows=rows,
                route_capacity=budget)


def census(info, front):
    levels = json.loads((R/'global-template.json').read_text())['layers']
    layers = levels + [front['radius11']]
    total = named = complete = prior = 0
    for d,(layer,row) in enumerate(zip(layers,info['rows'],strict=True)):
        weight, rem = divmod(layer['positions']-prior,WIDTH)
        require(rem==0 and weight>0 and d==row['depth'] and
                5045<=row['completions']<=WIDTH,'unnamed projection weight')
        prior = layer['positions']
        row.update(projections=weight, positions=weight*row['completions'])
        total += row['positions']
        named += row['named']*weight
        complete += row['full']*weight
    projections = prior // WIDTH
    uniform = 5045*projections
    require(uniform<=total<=prior and complete*11520<=total<=named*11520,
            'constructive census')
    info.update(constructed_positions=total, named_bodies_mod_rotations=named,
                full_bodies_mod_rotations=complete, projections_mod_rotations=projections,
                uniform_floor=uniform, remaining_outside_construction=31408133379194880000000-total)
    return info


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--build', type=Path, help='folder with returns6.tsv and returns7.tsv')
    parser.add_argument('--frontier', type=Path)
    opt = parser.parse_args()
    if opt.build:
        data = payload(opt.build)
    else:
        data = gzip.decompress((R/'global-frontier-returns.tsv.gz').read_bytes())
    doc = summary(data)
    if opt.frontier:
        census(doc,json.loads(opt.frontier.read_text()))
    if opt.build:
        (opt.build/'returns.tsv.gz').write_bytes(gzip.compress(data,mtime=0))
    print(json.dumps(doc,indent=2))
