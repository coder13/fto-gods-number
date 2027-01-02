"""Lift five-run prefixes to disjoint opposite-palette orbit rectangles.

The sixth B core fixes edges and the A palette. Its action on the B
palette is the faithful 11520-element core group. Its corner action is
in the same group as A's corner action. Charge the entire final B run.
"""
import argparse,gzip,hashlib,json
from collections import Counter
from pathlib import Path
from random import Random
from time import monotonic
from global_checker_route import A,B,End
from global_checker_guard_slice_seeds import S
from global_checker_five_run_join import Transport
from global_checker_interleaved_fiber import inv,mul
from model import solved,step,play,undo
from extend23 import check

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('--stem',default='global-checker-shared-six-8x32')
    ap.add_argument('--out',type=Path,default=Path('results/global-checker-six-orbit-lift.json'))
    args=ap.parse_args()
    start=monotonic()
    a,b=End(A),End(B)
    tb=Transport(b,S[1])
    colors=[sorted({solved[h] for h in sites}) for sites in S]
    enc=lambda x,s:bytes(colors[s].index(x[h]) for h in S[s])
    bc=[p[:24] for p in b.core]
    ac=[p[:24] for p in a.core]
    aid={p:i for i,p in enumerate(ac)}
    assert set(ac)==set(bc) and len(aid)==11520
    bc_index=lambda p:tb.index[p]
    meta=json.loads((Path('results')/(args.stem+'.json')).read_text())
    tuples=meta['tuples']
    # A prefix key excludes the last B core. The final B trit can be
    # commuted ahead of that core, but is charged with it.
    prefixes=set()
    digest=hashlib.sha256()
    with gzip.open(Path('results')/(args.stem+'.tsv.gz'),'rb') as f:
        for line in f:
            digest.update(line)
            qi,ci,d,ti,*c=map(int,line.split())
            prefixes.add((ti,*c[:5]))
    assert digest.hexdigest()==meta['ledger_sha256']
    setup=monotonic()-start
    # For each budget and (orbit, normalized corner permutation), retain
    # a single prefix proving the rectangle. Ties do not affect the union.
    rect={D:{} for D in (21,23)}
    maxima=[max(b.depth[81*c+n] for c in range(11520)) for n in range(81)]
    prefix_hist=Counter()
    for key in sorted(prefixes):
        ti,*cs=key
        ts=tuples[ti]
        perm=bytes(range(60));price=0
        for j,(c,t) in enumerate(zip(cs,ts)):
            end=(a,b)[j%2]
            perm=mul(mul(perm,end.core[c]),end.trit[t])
            price+=end.depth[81*c+t]
        # The last trit is priced together with the unknown last core.
        perm=mul(perm,b.trit[ts[5]])
        state=step(solved,perm)
        assert state[24:36].hex()==meta['edge']
        assert enc(state,0).hex()==meta['fixed_palette']
        z=enc(state,1)
        oid,tz=tb.which[z]
        prefix_hist[price+maxima[ts[5]]]+=1
        k=mul(perm[:24],bc[bc_index(inv(tz))])
        for h in tb.stab[oid]:
            kh=mul(k,bc[bc_index(h)])
            assert kh in aid
            for D in rect:
                if price+maxima[ts[5]]<=D:
                    v=(price+maxima[ts[5]],key,tz,h)
                    index=(oid,aid[kh])
                    if index not in rect[D] or v[0]<rect[D][index][0]:
                        rect[D][index]=v
    # The orbit is a disjoint set of palettes. For a fixed palette y,
    # k -> k * t_y is a bijection on the corner group. This is a
    # count of distinct states, not a count of prefix witnesses.
    orbit_sizes=Counter(o for o,t in tb.which.values())
    assert sum(orbit_sizes.values())==369600
    totals={}
    for D,rs in rect.items():
        per=Counter(o for o,k in rs)
        totals[str(D)]=dict(rectangles=len(rs),palette_orbits=len(per),
            states=sum(orbit_sizes[o]*n for o,n in per.items()),
            palettes=sum(orbit_sizes[o] for o in per),
            complete_palettes=sum(orbit_sizes[o] for o,n in per.items() if n==11520),
            max_corners_per_palette=max(per.values(),default=0))
    # Check arbitrary destinations by reconstructing the actual final core,
    # not by replaying the source's sixth run.
    byorbit={}
    for pal,(oid,t) in tb.which.items():byorbit.setdefault(oid,[]).append(pal)
    checks=0
    rng=Random(230106)
    items=list(rect[23].items());rng.shuffle(items)
    for (oid,ki),(bound,key,tz,h) in items[:32]:
        y=rng.choice(byorbit[oid]);oy,ty=tb.which[y];assert oy==oid
        last=tb.index[mul(mul(inv(tz),h),ty)]
        ti,*cs=key;ts=tuples[ti]
        word=[]
        for j,(c,t) in enumerate(zip(cs,ts)):
            word+=(a,b)[j%2].path(81*c+t)
        word+=b.path(81*last+ts[5])
        state=play(solved,word)
        assert len(word)<=bound<=23
        assert state[24:36].hex()==meta['edge']
        assert enc(state,0).hex()==meta['fixed_palette'] and enc(state,1)==y
        expected=step(solved[:24],mul(ac[ki],bc[bc_index(ty)]))
        assert state[:24]==expected
        check(state,undo(word),23);checks+=1
    # Check all sampled ledger states predicted by the rule are in the
    # original six-run ledger at an equal or lower budget.
    queries=[bytes.fromhex(p) for p in meta['queries']]
    predicted={D:0 for D in rect}
    actual={D:set() for D in rect}
    for D,rs in rect.items():
        for qi,y in enumerate(queries):
            oid,ty=tb.which[y]
            for (o,ki) in rs:
                if o==oid:
                    corner=step(solved[:24],mul(ac[ki],bc[bc_index(ty)]))
                    actual[D].add((qi,corner))
        predicted[D]=len(actual[D])
    found={D:set() for D in rect}
    with gzip.open(Path('results')/(args.stem+'.tsv.gz'),'rt') as f:
        for line in f:
            qi,ci,d,*_=map(int,line.split())
            for D in found:
                if d<=D:found[D].add((qi,step(solved[:24],ac[ci])))
    for D in rect:assert actual[D]<=found[D]
    result=dict(source=args.stem,source_sha256=digest.hexdigest(),
        prefixes=len(prefixes),prefix_worst_price_histogram=dict(sorted(prefix_hist.items())),
        budgets=totals,sample_predicted={str(d):n for d,n in predicted.items()},
        sample_source={str(d):len(v) for d,v in found.items()},dual_replays=checks,
        setup_seconds=round(setup,3),total_seconds=round(monotonic()-start,3),
        scope='Exact disjoint rectangle union for this conservative prefix rule; '
              'native group and factor premises. No global novelty or unrestricted coverage.')
    args.out.write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(result,indent=2))
if __name__=='__main__':main()
