"""Export the radius-five test and measure reuse without crediting partial hits."""
import argparse
from pathlib import Path
from global_gaps import selected,answers
from global_return_seam import reduce_at
from model import moves,solved,step,corner_tree,require,group_actions
from neighbor_seeds import canonical,transform_body
from run import parse,fmt
from extend23 import check

def build(d):
    header,*rows = (d/'neighbor.txt').read_text().splitlines()
    b = bytes.fromhex(header.split()[1])
    one, = {canonical(step(solved,m)[24:])[0] for m in moves}
    require(b==one,'neighbor')
    cs = sorted(corner_tree())
    actions = group_actions()
    children = {}
    with (d/'neighbor.tsv').open('w') as f:
        for row,line in zip(cs,rows,strict=True):
            w = parse(line)
            check(row+b,w,20)
            print((row+b).hex(),fmt(w),sep='\t',file=f)
            if len(w)==20:
                for m in range(16):
                    key,g = canonical(step(solved[:24]+b,moves[m])[24:])
                    if key in (one,solved[24:]):
                        continue
                    p,c = actions[g]
                    y = step(c,step(step(row+b,moves[m]),p))
                    missing = children.setdefault(key,{}).setdefault(m,set())
                    if len(reduce_at(m,w))>20:
                        missing.add(y)
    with (d/'next.tsv').open('w') as f:
        for k,by_move in sorted(children.items()):
            missing = set.intersection(*by_move.values())
            group = [(p,c) for g,(p,c) in enumerate(actions) if transform_body(k,g)==k]
            def orbit(y):
                return {step(c,step(y,p)) for p,c in group}
            reps = sorted({min(orbit(y)) for y in missing if orbit(y)<=missing})
            n = sum(len(orbit(y)) for y in reps)
            print(k.hex(),len(group),n,*(cs.index(y[:24]) for y in reps),sep='\t',file=f)
    groups = selected(d/'next.tsv',200)
    require(len(groups)==6 and sum(map(len,groups.values()))==815,'wrong next targets')

def test(d,attempts):
    groups = selected(d/'next.tsv',200)
    hits = answers([attempts])
    require(hits.keys()<={x for xs in groups.values() for x in xs},'foreign answer')
    for b,rows in groups.items():
        got = [x for x in rows if x in hits and len(hits[x])<=20]
        print(b.hex(),len(rows),len(got),len(rows)-len(got),sep='\t')

if __name__=='__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('folder',type=Path)
    p.add_argument('--attempts',type=Path)
    a = p.parse_args()
    if a.attempts:
        test(a.folder,a.attempts)
    else:
        build(a.folder)
