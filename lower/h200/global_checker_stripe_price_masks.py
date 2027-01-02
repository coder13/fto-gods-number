"""Minimum witnessed price masks over pinned stripe catalogues.

This is a sparse min-plus union of receipts, not a shortest-distance
computation. Each retained bit has a source word and a paired symmetry.
"""
from collections import Counter, defaultdict
from hashlib import sha256
from pathlib import Path
from time import perf_counter
import gzip
import json
import argparse

from global_checker_route import A, End
from global_checker_guard_slice_seeds import S
from global_checker_stripe_residual_gate import rank, read_masks, POP
from inverse_six_test import conjugate
from model import group_actions, moves, frames, step, play
from extend23 import check

ROOT=Path(__file__).resolve().parent

def records(source, extra):
    # Return path, line number, state and solution word for each receipt.
    for i,line in enumerate(source.read_text().splitlines()):
        fields=line.split()
        yield source,i,bytes.fromhex(fields[2]),fields[3]
    for suffix in ('','-capped','-triple','-edge-pair'):
        path=ROOT/f'results/global-checker-fixed-schedule-supply{suffix}.tsv.gz'
        with gzip.open(path,'rt') as f:
            for i,line in enumerate(f):
                fields=line.split()
                yield path,i,bytes.fromhex(fields[3]),fields[4]
    for stage in ('two','three'):
        path=ROOT/f'results/global-checker-{stage}-run-stripe.tsv.gz'
        with gzip.open(path,'rt') as f:
            for i,line in enumerate(f):
                fields=line.split()
                yield path,i,bytes.fromhex(fields[1]),fields[2]
    for path in extra:
        with path.open() as f:
            for i,line in enumerate(f):
                state,word=line.split()
                x=bytes.fromhex(state)
                check(x,[int(v,16) for v in word],23)
                yield path,i,x,word

def read_shells(path):
    """Return disjoint price masks indexed by stripe and palette."""
    out=defaultdict(lambda:defaultdict(dict))
    with gzip.open(path,'rt') as f:
        for line in f:
            label,cost,r,bits=line.split()
            cost,r,bits=int(cost),int(r),int(bits,16)
            row=out[label][r]
            assert all(not (bits & b) for b in row.values())
            assert cost not in row
            row[cost]=bits
    return out

def minimum_price(label,state,side,colors,corner,shells):
    """Cheapest witnessed price, or None, for a state in this stripe."""
    r=rank(bytes(state[i] for i in S[1-side]),tuple(colors))
    bit=1<<corner[state[:24]]
    return min((d for d,m in shells.get(label,{}).get(r,{}).items()
                if m & bit),default=None)

def main():
    start=perf_counter()
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source',type=Path)
    parser.add_argument('--extra',type=Path,action='append',default=[],
                        help='Validated state_hex solution_hex receipts')
    parser.add_argument('--output-dir',type=Path,
                        help='Required for extra inputs, to preserve the pinned result')
    args=parser.parse_args()
    if args.extra and args.output_dir is None:
        parser.error('--extra requires --output-dir')
    outdir=args.output_dir or ROOT/'results'
    outdir.mkdir(parents=True,exist_ok=True)
    source=args.source
    assert sha256(source.read_bytes()).hexdigest()==(
        'bd3076e6534f9a76703e8beb442b7b3a19e3dd831e4dd4e9557f8afb6e0f229c')
    gate=json.loads((ROOT/'results/global-checker-stripe-residual-gate.json').read_text())
    stripes={r['label']:(r['side'],bytes.fromhex(r['edge']),
                        bytes.fromhex(r['selected_palette']),tuple(r['opposite_colors']))
             for r in gate['rows']}
    edge_index=defaultdict(list)
    for label,(_,edge,_,_) in stripes.items():edge_index[edge].append(label)
    corner=End(A).visible
    group=group_actions()
    # Check the action on generators and goal frames before transporting words.
    maps=[]
    for p,c in group:
        m=conjugate(p)
        assert all(step(moves[i],p)==step(p,moves[m[i]]) for i in range(16))
        assert all(step(c,step(f,p)) in frames for f in frames)
        maps.append(m)
    old=read_masks(ROOT/'results/global-checker-stripe-residual-masks.tsv.gz')
    best={}
    source_rows=[]
    input_paths={source,source.with_name('B03.tsv')}
    for path,line,x,word in records(source,args.extra):
        input_paths.add(path)
        assert len(word)<=23
        rid=len(source_rows)
        source_rows.append((path.name,line,x,word))
        for gid,(p,c) in enumerate(group):
            edge=bytes(c[x[p[i]]] for i in range(24,36))
            if edge not in edge_index:continue
            for label in edge_index[edge]:
                side,_,palette,colors=stripes[label]
                if bytes(c[x[p[i]]] for i in S[side])!=palette:continue
                y=step(c,step(x,p))
                r=rank(bytes(y[i] for i in S[1-side]),colors)
                ci=corner[y[:24]]
                if old[label,'exception'].get(r,0) & (1<<ci):continue
                key=label,r,ci
                candidate=len(word),rid,gid
                if key not in best or candidate<best[key]:best[key]=candidate
    # Replay every winning word in the native model. The independent
    # geometric checker also samples each price shell and all recent additions.
    hist={label:Counter() for label in stripes}
    rows=[]
    for (label,r,ci),(cost,rid,gid) in sorted(best.items()):
        name,line,x,word=source_rows[rid]
        p,c=group[gid]
        y=step(c,step(x,p))
        sol=[maps[gid][int(v,16)] for v in word]
        assert play(y,sol) in frames
        side,edge,palette,colors=stripes[label]
        assert y[24:36]==edge and bytes(y[i] for i in S[side])==palette
        assert rank(bytes(y[i] for i in S[1-side]),colors)==r and corner[y[:24]]==ci
        hist[label][cost]+=1
        rows.append((label,r,ci,cost,rid,gid,y,sol))
    sample={}
    for row in rows:
        sample.setdefault((row[0],row[3]),row)
    for row in sample.values():check(row[6],row[7],23)
    # Cross-check the union against the previous disjoint residual masks.
    for label in stripes:
        new={}
        for lab,r,c,cost,*_ in rows:
            if lab==label and cost<=21:new[r]=new.get(r,0)|(1<<c)
        expected={}
        for stage in ('base','two','three'):
            for r,bits in old[label,stage].items():expected[r]=expected.get(r,0)|bits
        if args.extra:
            assert all(bits & ~new.get(r,0)==0 for r,bits in expected.items())
        else:assert new==expected
    maskpath=outdir/'global-checker-stripe-price-shells.tsv.gz'
    shell=defaultdict(dict)
    for label,r,c,cost,*_ in rows:
        key=label,cost
        shell[key][r]=shell[key].get(r,0)|(1<<c)
    with gzip.open(maskpath,'wt') as f:
        for (label,cost),masks in sorted(shell.items()):
            for r,bits in sorted(masks.items()):
                f.write(f'{label}\t{cost}\t{r}\t{bits:x}\n')
    provenance=outdir/'global-checker-stripe-price-provenance.tsv.gz'
    with gzip.open(provenance,'wt') as f:
        for label,r,c,cost,rid,gid,*_ in rows:
            name,line,_,_=source_rows[rid]
            f.write(f'{label}\t{r}\t{c}\t{cost}\t{name}\t{line}\t{gid}\n')
    assert len({p.name for p in input_paths})==len(input_paths)
    input_paths.add(ROOT/'results/global-checker-stripe-residual-gate.json')
    loaded=read_shells(maskpath)
    for label,r,c,cost,*_ in rows:
        assert min(d for d,bits in loaded[label][r].items() if bits & (1<<c))==cost
    out=dict(input_sha256={p.name:sha256(p.read_bytes()).hexdigest()
                           for p in sorted(input_paths)},
             mask_sha256=sha256(maskpath.read_bytes()).hexdigest(),
             provenance_sha256=sha256(provenance.read_bytes()).hexdigest(),
             stripe_population=POP,seconds=perf_counter()-start,
             native_replays=len(rows),geometric_replays=len(sample),
             rows=[dict(label=label,minimum_witness_price_histogram=dict(sorted(h.items())),
                        covered=sum(h.values()),
                        missing_by_budget={budget:POP-next(r['excluded'] for r in gate['rows']
                            if r['label']==label)-sum(n for d,n in h.items() if d<=budget)
                            for budget in (21,22,23)})
                   for label,h in hist.items()],
             scope='Minimum among pinned witness words and their paired images, '
                   'not true distance. B03 is excluded separately in the residual '
                   'gate and receives no 21-turn credit.')
    (outdir/'global-checker-stripe-price-masks.json').write_text(
        json.dumps(out,indent=2)+'\n')
    print([(r['label'],r['covered'],r['minimum_witness_price_histogram'])
           for r in out['rows']], 'seconds',round(out['seconds'],3))

if __name__=='__main__':main()
