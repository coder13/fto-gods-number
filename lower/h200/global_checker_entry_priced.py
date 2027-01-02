"""Price every single-checkerboard tail after a bounded arbitrary prefix.

Counts full-state tuples, not distinct endpoints. The palette projection
filters impossible tuples and charges exact internal checkerboard prices.
"""
from collections import defaultdict
from pathlib import Path
from time import monotonic
import json,struct,subprocess,tempfile,random
from global_checker_entry_supply import ROOT,POP,H,pack
from global_checker_guard_slice_seeds import S
from global_checker_route import A,B,End
from global_checker_interleaved_fiber import act,hist,inv
from global_checker_fixed13_ceiling import normal_counts
from model import moves,rotations,frames,solved,allow,step,play,undo,identity


def hist_cache_check(table,p,sites,d):
    from global_checker_interleaved_fiber import proj
    pi=inv(proj(p,sites))
    return any(q==pi and h[d]>0 for q,h in table)


def main():
    start=monotonic()
    sites=S[0];idx={v:i for i,v in enumerate(sites)}
    colors=sorted({solved[i] for i in sites})
    perms=[[idx[m[i]] for i in sites] for m in moves]
    initial=bytes(colors.index(solved[i]) for i in sites)
    invrot=[[idx[r.index(i)] for i in sites] for r in rotations]
    plan=json.loads((ROOT/'results/global-checker-guard-selected-slices.json').read_text())
    targets=[bytes(colors.index(v) for v in bytes.fromhex(o['representative']))
             for r in plan['rows'] for o in r['color_orbits']]
    assert len(targets)==24 and all(sorted(z)==sorted(initial) for z in targets)
    payload=' '.join(map(str,[v for p in perms for v in p]+list(allow)+list(initial)))
    with tempfile.TemporaryDirectory(prefix='fto-priced-entry-') as td:
        exe=str(Path(td)/'count')
        subprocess.run(['c++','-O3','-std=c++17',str(ROOT/'global_checker_entry_supply.cpp'),
                        '-o',exe],check=True,timeout=30)
        raw=subprocess.run([exe,'--depths'],input=payload.encode(),stdout=subprocess.PIPE,
                           check=True,timeout=60).stdout
    rec=struct.Struct('<I16Q')
    assert len(raw)==369600*rec.size
    offsets={rec.unpack_from(raw,i)[0]:i+4 for i in range(0,len(raw),rec.size)}
    assert len(offsets)==369600
    depths=struct.Struct('<16Q')
    lookup=lambda z:depths.unpack_from(raw,offsets[pack(z)])
    sums=[0]*16
    for off in offsets.values():
        for d,v in enumerate(depths.unpack_from(raw,off)):sums[d]+=v
    assert sums==normal_counts(15)
    # Independent physical checkerboard distance tables. Each projected
    # permutation is indexed with the histogram of actual full-site prices.
    tables=[]; ends=[]
    for faces in (A,B):
        end=End(faces);ends.append(end)
        h=hist(end,sites)
        assert sum(map(sum,h.values()))==H
        tables.append([(inv(p),v) for p,v in h.items()])
    # Transport physical controls through every frame and check actual
    # checkerboard words against the projected histogram and prefix table.
    from extend23 import check
    rng=random.Random(20270102);controls=0
    for side,end in enumerate(ends):
        for r in rotations:
            ri=bytes(r.index(i) for i in range(60))
            d=rng.randrange(0,10);w=[]
            for _ in range(d):
                options=[m for m in range(16) if not w or allow[16*w[-1]+m]]
                w.append(rng.choice(options))
            wp=[moves.index(step(ri,step(moves[m],r))) for m in w]
            x=play(frames[rotations.index(r)],wp)
            assert x==step(play(solved,w),r)
            z=bytes(colors.index(x[i]) for i in sites)
            zn=bytes(z[idx[r.index(i)]] for i in sites)
            assert lookup(zn)[d]>0
            a=rng.randrange(933120);tail=end.path(a)
            p=play(identity,tail)
            assert len(tail)==end.depth[a]
            assert hist_cache_check(tables[side],p,sites,len(tail))
            y=play(x,tail)
            assert bytes(colors.index(y[i]) for i in sites)==act(z,bytes(idx[p[i]] for i in sites))
            check(y,undo(wp+tail),23);controls+=1
    supply=json.loads((ROOT/'results/global-checker-entry-supply.json').read_text())
    rows=[]
    for sid,z in enumerate(targets):
        byside=[]
        for side,table in enumerate(tables):
            # Aggregate the price histogram of tails taking y to z.
            weights={}
            for pi,h in table:
                y=act(z,pi)
                if y not in weights:weights[y]=[0]*12
                v=weights[y]
                for d,n in enumerate(h):v[d]+=n
            assert sum(map(sum,weights.values()))==H
            # Each prefix is normalized from its own goal frame.
            # A distinct prefix word and tail action determine at most one
            # full endpoint. Keep multiplicities for a safe union bound.
            tuples={D:[0]*16 for D in (21,23)}
            for y,h in weights.items():
                cum=[];n=0
                for v in h:n+=v;cum.append(n)
                prefix=[0]*16
                for r in invrot:
                    v=lookup(act(y,r))
                    for d in range(16):prefix[d]+=v[d]
                for D in (21,23):
                    for d,n in enumerate(prefix):
                        if D-d>=0:tuples[D][d]+=n*cum[min(11,D-d)]
            caps={}
            for D in (21,23):
                acc=0;caps[str(D)]={}
                for d,n in enumerate(tuples[D]):
                    acc+=n
                    if d>=10:caps[str(D)][str(d)]=min(POP,acc)
            byside.append(dict(palette_orbit=len(weights),priced_upper=caps))
        union={str(D):{str(d):min(POP,sum(s['priced_upper'][str(D)][str(d)]
                         for s in byside)) for d in range(10,16)} for D in (21,23)}
        for side,bs in enumerate(byside):
            sb=supply['rows'][sid]['sides'][side]
            assert bs['priced_upper']['21']['10']==sb['one_root_21']
            assert bs['priced_upper']['23']['12']==sb['one_root_23']
            for D in (21,23):
                for d in (10,12,13,14,15):
                    assert bs['priced_upper'][str(D)][str(d)]<=sb['any_roots_by_depth'][str(d)]
        rows.append(dict(slice=sid,sides=byside,union_upper=union,
            union_holes_lower={D:{d:POP-v for d,v in ds.items()} for D,ds in union.items()}))
    out=dict(population=POP,rows=rows,physical_controls=controls,seconds=round(monotonic()-start,3),
        scope='Upper bounds for arbitrary prefix through depth d followed by one '
              'exact-price checkerboard action, both sides and all goal frames. '
              'All words and tails counted with multiplicity. No physical coverage lower bound.')
    (ROOT/'results/global-checker-entry-priced.json').write_text(json.dumps(out,indent=2)+'\n')
    print(json.dumps(dict(seconds=out['seconds'],rows=len(rows),
        max23_by_depth={str(d):max(r['union_upper']['23'][str(d)] for r in rows)
                        for d in range(10,16)}),indent=2))

if __name__=='__main__':main()
