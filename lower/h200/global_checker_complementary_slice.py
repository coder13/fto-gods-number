"""Intersect the three complete-at-23 lifted B-block orbits with named slices.

The B core fixes the B-center sites and the trit fixes the A-center sites.
Thus selected palette tests factor into a core test and a trit test. Counts
are fixed-frame intersections; side 0/1 overlaps are subtracted exactly.
"""
from collections import Counter
from hashlib import sha256
from operator import itemgetter
from time import monotonic
import json

from global_checker_guard_slice_seeds import ROOT,S,transform
from global_checker_interleaved_fiber import inv,mul
from global_checker_route import B,End
from global_checker_index_trace import reduce_prefix
from extend23 import check
from model import group_actions,moves,play,solved,step,undo


def main():
    start=monotonic()
    files=[ROOT/'results'/n for n in (
        'global-checker-complementary-stripe.json',
        'global-checker-complementary-lifts.json',
        'global-checker-complementary-three-prefix.json',
        'global-checker-guard-selected-slices.json')]
    src,lift,profile,plan=[json.loads(p.read_text()) for p in files]
    reps=[(r['side'],bytes.fromhex(o['representative']))
          for r in plan['rows'] for o in r['color_orbits']]
    assert len(set(reps))==len(reps)==24
    b=End(B)
    ci={p[:24]:i for i,p in enumerate(b.core)}
    ti={p[24:36]:i for i,p in enumerate(b.trit)}
    vi={step(solved,p)[:24]:i for i,p in enumerate(b.core)}
    cinv=[inv(p) for p in b.core]
    def norm(z):
        c=vi[z[:24]]; v=step(z,cinv[c])
        t=min(range(81),key=lambda j:step(v,b.trit[j])[24:36])
        tr=mul(cinv[c],b.trit[t])
        return step(z,tr),tr
    assert all(all(p[i]==i for i in S[0]) for p in b.core)
    assert all(all(p[i]==i for i in S[1]) for p in b.trit)
    acts=[]
    for p,c in group_actions():
        pi=inv(p)
        ren=[moves.index(mul(pi,mul(m,p))) for m in moves]
        if {ren[f]%8 for f in B}==set(B):
            assert all({p[i] for i in s}==set(s) for s in S)
            acts.append((p,c,pi,ren))
    assert len(acts)==288
    seeds=[]
    for e in src['entries']:
        z=bytes.fromhex(e['state']); s=tuple(int(c,16) for c in e['solution'])
        seeds.append((check(z,s,13),tuple(undo(s))))
    counts={str(d):Counter() for d in (21,22,23)}
    allkeys=set(); orbits=[]; controls=0
    for ref in profile['results']:
        key=bytes.fromhex(ref['key'])
        ex=next(e for e in lift['complete_examples'] if e['key']==ref['key'])
        maps=[]
        for source,m,gi in ex['origins']:
            g,w=seeds[source]
            v=w if m==-1 else reduce_prefix((m,)+w)
            p,c=group_actions()[gi]; pi=inv(p)
            ren=[moves.index(mul(pi,mul(a,p))) for a in moves]
            z=transform(play(g,v),p,c)
            s=tuple(ren[a] for a in undo(v))
            k,tr=norm(z); assert k==key and play(z,s)==transform(g,p,c)
            c0,t0=ci[tr[:24]],ti[tr[24:36]]
            cm=[ci[mul(b.core[c0],p)[:24]] for p in b.core]
            tm=[ti[mul(b.trit[t0],p)[24:36]] for p in b.trit]
            maps.append((len(s),cm,tm))
        masks={}
        for d in (21,22,23):
            masks[d]=[sum(1<<t for t in range(81)
                          if any(n+b.depth[81*cm[c]+tm[t]]<=d for n,cm,tm in maps))
                      for c in range(11520)]
            assert sum(m.bit_count() for m in masks[d])==ref['holes_before']*-1+933120 if d==21 else True
        col={d:[sum((masks[d][c]>>t)&1 for c in range(11520))
                for t in range(81)] for d in masks}
        orbit=set()
        for p,cc,_,_ in acts:
            k,_=norm(transform(key,p,cc))
            assert k not in orbit and k not in allkeys
            orbit.add(k)
            # Compute transformed palette images separately for the two factors.
            get0=[p[i] for i in S[0]]; get1=[p[i] for i in S[1]]
            pal0={pal:rid for rid,(side,pal) in enumerate(reps) if side==0}
            pal1={pal:rid for rid,(side,pal) in enumerate(reps) if side==1}
            ts=[]; cs=[]
            for t,q in enumerate(b.trit):
                pal=bytes(cc[key[q[i]]] for i in get0)
                rid=pal0.get(pal)
                if rid is not None:ts.append((t,rid))
            for c,q in enumerate(b.core):
                pal=bytes(cc[key[q[i]]] for i in get1)
                rid=pal1.get(pal)
                if rid is not None:cs.append((c,rid))
            # Check the factor formula on actual full-state images.
            if controls<32:
                c=(controls*359)%11520;t=(controls*17)%81
                zz=transform(step(step(key,b.core[c]),b.trit[t]),p,cc)
                assert bytes(zz[i] for i in S[0])==bytes(cc[key[b.trit[t][i]]] for i in get0)
                assert bytes(zz[i] for i in S[1])==bytes(cc[key[b.core[c][i]]] for i in get1)
                controls+=1
            for d in masks:
                for t,rid in ts:counts[str(d)][rid]+=col[d][t]
                for c,rid in cs:counts[str(d)][rid]+=masks[d][c].bit_count()
                # Each (core,trit) in the intersection has been counted twice.
                counts[str(d)]['both']+=sum((masks[d][c]>>t)&1 for c,_ in cs for t,_ in ts)
        allkeys.update(orbit)
        orbits.append(len(orbit))
    assert len(allkeys)==864 and orbits==[288]*3
    out={}
    for d,counts_d in counts.items():
        both=counts_d.pop('both',0)
        out[d]=dict(per_named_slice=[counts_d[i] for i in range(24)],
                    both_sides=both,union=sum(counts_d.values())-both)
    return dict(input_sha256=[sha256(p.read_bytes()).hexdigest() for p in files],
        complete_at23_blocks=len(allkeys),orbit_sizes=orbits,
        selected_slice_intersections=out,factor_controls=controls,
        seconds=round(monotonic()-start,3),
        scope='Only the three complete-at-23 B-block orbits and exact 24 named '
              'center slices. Counts use fixed-frame states and only pinned '
              'entry routes. No comparison with other catalogues.')

if __name__=='__main__':
    print(json.dumps(main(),indent=2))
