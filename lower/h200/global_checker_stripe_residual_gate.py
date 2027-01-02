"""Sparse, exact target-owned residual masks for pinned checkerboard stripes.

Coordinates are (opposite balanced palette rank, visible corner rank).
No full stripe is materialized. The supplied catalogues are closed under
the 576 checked paired symmetries before counting their union.
"""
from collections import Counter, defaultdict
from functools import lru_cache
from math import factorial
from hashlib import sha256
from pathlib import Path
from time import perf_counter
import gzip
import json
import sys

from global_checker_route import A, End
from global_checker_guard_slice_seeds import S
from model import group_actions, step
from inverse_six_test import conjugate
from extend23 import check

ROOT=Path(__file__).resolve().parent
CORNERS=11520
PALETTES=369600
ALL=(1<<CORNERS)-1
POP=PALETTES*CORNERS

@lru_cache(None)
def ways(counts):
    n=sum(counts)
    ans=factorial(n)
    for c in counts:ans//=factorial(c)
    return ans

def rank(palette,colors):
    counts=[3]*4
    r=0
    for value in palette:
        i=colors.index(value)
        for j in range(i):
            if counts[j]:
                counts[j]-=1
                r+=ways(tuple(counts))
                counts[j]+=1
        assert counts[i]>0
        counts[i]-=1
    assert not any(counts) and 0<=r<PALETTES
    return r

def unrank(r,colors):
    assert 0<=r<PALETTES
    counts=[3]*4; out=[]
    for _ in range(12):
        for i in range(4):
            if not counts[i]:continue
            counts[i]-=1
            n=ways(tuple(counts))
            if r<n:
                out.append(colors[i]);break
            r-=n;counts[i]+=1
        else:raise AssertionError('unrank')
    return bytes(out)

def add(mask,p,c):
    mask[p]=mask.get(p,0)|(1<<c)

def population(mask):
    return sum(m.bit_count() for m in mask.values())

def difference(a,b):
    return {p:m & ~b.get(p,0) for p,m in a.items() if m & ~b.get(p,0)}

def union(a,b):
    out=dict(a)
    for p,m in b.items():out[p]=out.get(p,0)|m
    return out

def read_masks(path):
    out=defaultdict(dict)
    with gzip.open(path,'rt') as f:
        for line in f:
            label,stage,r,bits=line.split()
            out[label,stage][int(r)]=int(bits,16)
    return out

def classify(state, side, colors, corner, stages):
    """Return the first matching stage, or 'missing', inside a stripe.

    The caller checks the stripe's edge and selected palette first.
    """
    r=rank(bytes(state[i] for i in S[1-side]),tuple(colors))
    c=corner[state[:24]]
    for stage in ('exception','base','two','three'):
        if stages.get(stage,{}).get(r,0) & (1<<c):return stage
    return 'missing'

def main():
    start=perf_counter()
    source=Path(sys.argv[1])
    assert sha256(source.read_bytes()).hexdigest()==(
        'bd3076e6534f9a76703e8beb442b7b3a19e3dd831e4dd4e9557f8afb6e0f229c')
    fixture=ROOT/'results/global-checker-two-run-tail-fixture.tsv'
    from global_checker_two_run_stripe import selected_lookup
    lookup=selected_lookup()
    stripes={}
    edge_index=defaultdict(list)
    for line in fixture.read_text().splitlines():
        label,_,raw,_=line.split()
        y=bytes.fromhex(raw)
        side,=[s for s in (0,1) if (s,bytes(y[i] for i in S[s])) in lookup]
        colors=tuple(sorted(set(y[i] for i in S[1-side])))
        assert len(colors)==4
        edge=y[24:36];palette=bytes(y[i] for i in S[side])
        stripes[label]=(side,edge,palette,colors)
        edge_index[edge].append(label)
    assert len(set((s,e,p) for s,e,p,_ in stripes.values()))==5
    corner=End(A).visible
    assert len(corner)==CORNERS
    masks={stage:{label:{} for label in stripes} for stage in ('exception','base','two','three')}
    base={bytes.fromhex(l.split()[2]) for l in source.read_text().splitlines()}
    exception={bytes.fromhex(source.with_name('B03.tsv').read_text().split()[1])}
    for suffix in ('','-capped','-triple','-edge-pair'):
        with gzip.open(ROOT/f'results/global-checker-fixed-schedule-supply{suffix}.tsv.gz','rt') as f:
            base.update(bytes.fromhex(l.split()[3]) for l in f)
    stages={'base':base,'exception':exception}
    words={}
    for stage in ('two','three'):
        with gzip.open(ROOT/f'results/global-checker-{stage}-run-stripe.tsv.gz','rt') as f:
            records=[l.split() for l in f]
        words[stage]={bytes.fromhex(x):w for _,x,w in records}
        stages[stage]=set(words[stage])
    group=group_actions()
    origins={}
    for stage,states in stages.items():
        for x in states:
            for gid,(p,c) in enumerate(group):
                edge=bytes(c[x[p[i]]] for i in range(24,36))
                if edge not in edge_index:continue
                for label in edge_index[edge]:
                    side,_,palette,colors=stripes[label]
                    if bytes(c[x[p[i]]] for i in S[side])!=palette:continue
                    y=step(c,step(x,p))
                    other=bytes(y[i] for i in S[1-side])
                    r=rank(other,colors)
                    assert unrank(r,colors)==other
                    ci=corner[y[:24]]
                    add(masks[stage][label],r,ci)
                    if stage in words:
                        origins.setdefault((stage,label,r,ci),(x,gid))
    outrows=[]
    additions=[]
    for label,(_,_,_,colors) in stripes.items():
        excluded=masks['exception'][label]
        base=difference(masks['base'][label],excluded)
        two=difference(masks['two'][label],base)
        previous=union(base,two)
        three=difference(masks['three'][label],union(previous,excluded))
        covered=union(previous,three)
        # Every coordinate not in a stored word is an exact complement.
        assert population(covered)==population(base)+population(two)+population(three)
        assert not difference(masks['two'][label],union(previous,excluded))
        assert population(covered)+population(excluded)<=POP
        for r in (0,1,12345,PALETTES-1):
            assert rank(unrank(r,colors),colors)==r
        side,edge,palette,_=stripes[label]
        outrows.append(dict(label=label,side=side,edge=edge.hex(),
                            selected_palette=palette.hex(),opposite_colors=colors,
                            excluded=population(excluded),base=population(base),
                            two_new=population(two),three_new=population(three),
                            covered=population(covered),missing=POP-population(excluded)-population(covered),
                            nonempty_palette_masks=len(covered)))
        masks['base'][label]=base
        masks['two'][label]=two
        masks['three'][label]=three
        for stage,mask in (('two',two),('three',three)):
            for r,bits in mask.items():
                while bits:
                    bit=bits & -bits
                    ci=bit.bit_length()-1
                    x,gid=origins[stage,label,r,ci]
                    p,c=group[gid]
                    y=step(c,step(x,p))
                    mapping=conjugate(p)
                    solution=[mapping[int(v,16)] for v in words[stage][x]]
                    check(y,solution,21)
                    additions.append(dict(label=label,stage=stage,palette_rank=r,
                        corner_rank=ci,state=y.hex(),
                        solution=''.join(format(m,'x') for m in solution),
                        symmetry=gid,source_state_sha256=sha256(x).hexdigest()))
                    bits ^= bit
    # Each row stores disjoint additions. Missing palettes have an all-zero
    # covered mask. For present palettes, missing corners are ALL xor mask.
    maskpath=ROOT/'results/global-checker-stripe-residual-masks.tsv.gz'
    with gzip.open(maskpath,'wt') as f:
        for label in stripes:
            for stage in ('exception','base','two','three'):
                for r,bits in sorted(masks[stage][label].items()):
                    f.write(f'{label}\t{stage}\t{r}\t{bits:x}\n')
    loaded=read_masks(maskpath)
    for row in outrows:
        label=row['label']
        for stage,expected in (('exception',row['excluded']),('base',row['base']),
                               ('two',row['two_new']),('three',row['three_new'])):
            assert population(loaded[label,stage])==expected
    for receipt in additions:
        label=receipt['label']
        side,edge,palette,colors=stripes[label]
        state=bytes.fromhex(receipt['state'])
        assert state[24:36]==edge and bytes(state[i] for i in S[side])==palette
        stages={s:loaded[label,s] for s in ('exception','base','two','three')}
        assert classify(state,side,colors,corner,stages)==receipt['stage']
    inputs=[source,source.with_name('B03.tsv'),fixture]
    inputs += [ROOT/f'results/global-checker-fixed-schedule-supply{s}.tsv.gz'
               for s in ('','-capped','-triple','-edge-pair')]
    inputs += [ROOT/f'results/global-checker-{s}-run-stripe.tsv.gz'
               for s in ('two','three')]
    out=dict(input_sha256={str(p.name):sha256(p.read_bytes()).hexdigest() for p in inputs},
             source_sha256=sha256(source.read_bytes()).hexdigest(),
             fixture_sha256=sha256(fixture.read_bytes()).hexdigest(),
             corner_index='End(A).visible in global_checker_route.py',
             mask_sha256=sha256(maskpath.read_bytes()).hexdigest(),
             stripe_population=POP,rows=outrows,additions=additions,
             seconds=perf_counter()-start,
             scope='Exact union of pinned positives, four fixed schedules, '
                   'two- and three-run stripe receipts and their paired images. '
                   'B03 is tracked separately as excluded from the target. '
                   'Other historical inventories are excluded. The native '
                   'legal-product and symmetry models are premises.')
    (ROOT/'results/global-checker-stripe-residual-gate.json').write_text(
        json.dumps(out,indent=2)+'\n')
    print(outrows,'seconds',round(out['seconds'],3))

if __name__=='__main__':main()
