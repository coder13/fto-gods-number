"""Exact price-mask lift of recorded five-run prefixes on one free orbit.

This reuses the six-run atlas's positive prefixes. It searches no new
prefixes. The selected orbit is determined by the largest number of distinct
normalized corner actions, breaking ties by orbit ID. No paid compute.
"""
import argparse,gzip,hashlib,json
from collections import defaultdict,Counter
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
    ap.add_argument('--execute',action='store_true')
    ap.add_argument('--out',type=Path,default=Path('results/global-checker-six-orbit-exact.json'))
    args=ap.parse_args();start=monotonic()
    stem='global-checker-shared-six-8x32'
    meta=json.loads((Path('results')/(stem+'.json')).read_text())
    a,b=End(A),End(B);tb=Transport(b,S[1])
    ac=[p[:24] for p in a.core];bc=[p[:24] for p in b.core]
    aid={p:i for i,p in enumerate(ac)}
    assert len(aid)==11520 and set(ac)==set(bc)
    colors=[sorted({solved[h] for h in sites}) for sites in S]
    enc=lambda x,s:bytes(colors[s].index(x[h]) for h in S[s])
    sizes=Counter(o for o,t in tb.which.values())
    prefixes=set();digest=hashlib.sha256()
    with gzip.open(Path('results')/(stem+'.tsv.gz'),'rb') as f:
        for line in f:
            digest.update(line)
            qi,ci,d,ti,*cs=map(int,line.split())
            prefixes.add((ti,*cs[:5]))
    assert digest.hexdigest()==meta['ledger_sha256']
    # Free orbit: z = r*t_z and y = r*t_y. The unique last core is
    # t_z^-1*t_y. The normalized corner k=P*t_z^-1 is independent of y.
    # Retain the cheapest prefix for each (orbit,k,t_z,last trit).
    by=defaultdict(dict);excluded=0
    for key in sorted(prefixes):
        ti,*cs=key;ts=meta['tuples'][ti]
        p=bytes(range(60));cost=0
        for j,(c,t) in enumerate(zip(cs,ts)):
            end=(a,b)[j%2]
            p=mul(mul(p,end.core[c]),end.trit[t])
            cost+=end.depth[81*c+t]
        p=mul(p,b.trit[ts[5]])
        x=step(solved,p)
        assert x[24:36].hex()==meta['edge'] and enc(x,0).hex()==meta['fixed_palette']
        oid,tz=tb.which[enc(x,1)]
        if sizes[oid]!=11520:excluded+=1;continue
        zi=tb.index[tz]
        k=aid[mul(p[:24],bc[tb.index[inv(tz)]])]
        n=ts[5]
        k2=(k,zi,n)
        if k2 not in by[oid] or cost<by[oid][k2][0]:
            by[oid][k2]=(cost,key)
    oid=max(by,key=lambda o:(len({k for k,z,n in by[o]}),-o))
    rows=by[oid]
    mincost=[min(b.depth[81*c+n] for c in range(11520)) for n in range(81)]
    possible={D:sum(cost+mincost[n]<=D
                    for (k,z,n),(cost,key) in rows.items()) for D in (21,23)}
    requests=set()
    for (k,z,n),(cost,key) in rows.items():
        for D in (21,23):
            if D>=cost:requests.add((z,n,D-cost))
    requests={(z,n,d) for z,n,d in requests if d>=mincost[n]}
    affordable={n:[[c for c in range(11520) if b.depth[81*c+n]<=d]
                  for d in range(12)] for n in {n for z,n,d in requests}}
    work=sum(len(affordable[n][min(d,11)]) for z,n,d in requests)
    result=dict(source=stem,source_sha256=digest.hexdigest(),prefixes=len(prefixes),
        nonfree_prefixes_excluded=excluded,free_orbits=len(by),orbit=oid,
        orbit_prefixes=len(rows),normalized_corners=len({k for k,z,n in rows}),
        distinct_shift_masks=len(requests),group_translations=work,
        possible_prefixes=possible,setup_seconds=round(monotonic()-start,3))
    if not args.execute or work>20_000_000:
        result['executed']=False
        result['reason']='Preflight only' if not args.execute else 'Translation cap exceeded'
    else:
        assert all(d>=0 for z,n,d in requests)
        masks={}
        for z,n,d in requests:
            mask=0
            for c in affordable[n][min(d,11)]:
                ty=mul(tb.core[z],tb.core[c])
                mask |= 1<<tb.index[ty]
            masks[z,n,d]=mask
        rect={D:defaultdict(int) for D in (21,23)}
        for (k,z,n),(cost,key) in rows.items():
            for D in rect:
                d=D-cost
                if (z,n,d) in masks:rect[D][k] |= masks[z,n,d]
        summaries={}
        for D,ks in rect.items():
            ks={k:m for k,m in ks.items() if m}
            anymask=0;allmask=(1<<11520)-1 if len(ks)==11520 else 0
            for m in ks.values():anymask|=m;allmask&=m
            # Bit-sliced addition counts certified corners for every palette
            # without expanding the 11520 by 11520 rectangle.
            planes=[0]*14
            for mask in ks.values():
                carry=mask
                for bit in range(14):
                    planes[bit],carry=planes[bit]^carry,planes[bit]&carry
                    if not carry:break
                assert not carry
            hist=Counter(sum(((plane>>t)&1)<<bit for bit,plane in enumerate(planes))
                         for t in range(11520))
            assert sum(k*v for k,v in hist.items())==sum(m.bit_count() for m in ks.values())
            summaries[D]=dict(states=sum(m.bit_count() for m in ks.values()),
                palettes=anymask.bit_count(),complete_palettes=allmask.bit_count(),
                normalized_corners=len(ks),denominator=11520**2,
                holes=11520**2-sum(m.bit_count() for m in ks.values()),
                min_corners=min(hist),max_corners=max(hist),
                min_missing_normalized=11520-len(ks),
                corner_count_histogram=dict(sorted(hist.items())))
        # Verify the exact rule against actual stored endpoints on the
        # sampled palettes belonging to this orbit.
        queries=[bytes.fromhex(p) for p in meta['queries']]
        predicted={D:set() for D in rect}
        for qi,y in enumerate(queries):
            oy,ty=tb.which[y]
            if oy!=oid:continue
            t=tb.index[ty]
            for D,ks in rect.items():
                for k,m in ks.items():
                    if (m>>t)&1:
                        corner=mul(ac[k],bc[t])
                        predicted[D].add((qi,corner))
        found={D:set() for D in rect}
        with gzip.open(Path('results')/(stem+'.tsv.gz'),'rt') as f:
            for line in f:
                qi,ci,d,*_=map(int,line.split())
                if tb.which[queries[qi]][0]!=oid:continue
                for D in found:
                    if d<=D:found[D].add((qi,ac[ci]))
        for D in rect:assert predicted[D]==found[D]
        # Recover words for arbitrary (including unobserved) target palettes.
        tyids={tb.index[t]:p for p,(o,t) in tb.which.items() if o==oid}
        assert len(tyids)==11520
        rng=Random(231231);checks=0
        candidates=defaultdict(list)
        for (k,z,n),(cost,key) in rows.items():
            candidates[k].append((z,n,cost,key))
        nonzero=[(k,m) for k,m in rect[23].items() if m]
        for k,m in rng.sample(nonzero,min(32,len(nonzero))):
            t=rng.choice([i for i in range(11520) if (m>>i)&1])
            for z,n,cost,key in candidates[k]:
                last=tb.index[mul(inv(tb.core[z]),tb.core[t])]
                if cost+b.depth[81*last+n]>23:continue
                ti,*cs=key;ts=meta['tuples'][ti];word=[]
                for j,(c,trit) in enumerate(zip(cs,ts)):
                    word+=(a,b)[j%2].path(81*c+trit)
                word+=b.path(81*last+n)
                x=play(solved,word)
                assert enc(x,1)==tyids[t] and enc(x,0).hex()==meta['fixed_palette']
                assert x[24:36].hex()==meta['edge']
                assert x[:24]==step(solved[:24],mul(ac[k],bc[t]))
                check(x,undo(word),23);checks+=1;break
            else:raise AssertionError('missing witness')
        # Masks are fixed-width little-endian bits over B core indices t_y.
        # Each recipe identifies a real five-run prefix and its final trit.
        # To recover a word for a set bit, find a recipe with the given k
        # and price b=t_z^-1*t_y (the selected orbit is free).
        stemout=args.out.with_suffix('')
        maskpath=Path(str(stemout)+'-masks.tsv.gz')
        recipe=Path(str(stemout)+'-recipes.jsonl.gz')
        raw=''.join(f'{k}\t{rect[21].get(k,0):02880x}\t{rect[23].get(k,0):02880x}\n'
                    for k in sorted(set(rect[21])|set(rect[23]))
                    if rect[21].get(k,0) or rect[23].get(k,0)).encode()
        maskpath.write_bytes(gzip.compress(raw,mtime=0))
        rr=''.join(json.dumps([k,z,n,cost,key],separators=(',',':'))+'\n'
                   for (k,z,n),(cost,key) in sorted(rows.items())).encode()
        recipe.write_bytes(gzip.compress(rr,mtime=0))
        result.update(executed=True,budgets=summaries,dual_replays=checks,
            orbit_representative=min(p for p,(o,t) in tb.which.items() if o==oid).hex(),
            mask_file=maskpath.name,mask_sha256=hashlib.sha256(raw).hexdigest(),
            recipe_file=recipe.name,recipe_sha256=hashlib.sha256(rr).hexdigest(),
            sampled_predicted={D:len(v) for D,v in predicted.items()},
            sampled_source={D:len(v) for D,v in found.items()})
    result['total_seconds']=round(monotonic()-start,3)
    result['scope']='One free orbit, one edge and fixed palette, recorded prefixes only. Native exact union conditional on factorization.'
    args.out.write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(result,indent=2))
if __name__=='__main__':main()
