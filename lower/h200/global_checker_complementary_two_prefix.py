"""Target the ≤21 holes of the three ≤23-complete lifted block orbits.

Try every 0/1/2-turn goal-end prefix on the two pinned words, modulo the
288 B-preserving symmetries. Restrict to the three already identified block
orbits. All costs include the prefix after sound same-face reduction.
"""
from collections import Counter
from argparse import ArgumentParser
from functools import lru_cache
from hashlib import sha256
from time import monotonic
import json

from global_checker_guard_slice_seeds import ROOT,transform
from global_checker_interleaved_fiber import inv,mul
from global_checker_route import B,End
from global_checker_index_trace import reduce_prefix
from extend23 import check
from model import frames,group_actions,identity,moves,play,solved,step,undo


def main(max_prefix=2):
    start=monotonic()
    inp=ROOT/'results/global-checker-complementary-stripe.json'
    profile=ROOT/'results/global-checker-complementary-lifts.json'
    data=json.loads(inp.read_text())
    old=json.loads(profile.read_text())
    b=End(B)
    ci={p[:24]:i for i,p in enumerate(b.core)}
    ti={p[24:36]:i for i,p in enumerate(b.trit)}
    vi={step(solved,p)[:24]:i for i,p in enumerate(b.core)}
    cinv=[inv(p) for p in b.core]
    @lru_cache(None)
    def norm(z):
        c=vi[z[:24]]
        v=step(z,cinv[c])
        t=min(range(81),key=lambda j:step(v,b.trit[j])[24:36])
        tr=mul(cinv[c],b.trit[t])
        return step(z,tr),tr
    acts=[]
    for p,c in group_actions():
        pi=inv(p); cii=inv(c)
        ren=[moves.index(mul(pi,mul(m,p))) for m in moves]
        if {ren[f]%8 for f in B}==set(B):
            acts.append((p,c,pi,cii,ren))
    assert len(acts)==288
    # One representative per complete ≤23 orbit. Verify the orbit sizes
    # against the independent earlier aggregate rather than assuming freedom.
    targets=[]
    assigned=set()
    for ex in old['complete_examples']:
        k=bytes.fromhex(ex['key'])
        if k in assigned:continue
        lookup={}
        for p,c,pi,cii,ren in acts:
            kk,_=norm(transform(k,p,c))
            lookup.setdefault(kk,[]).append((pi,cii,tuple(ren.index(i) for i in range(16))))
        assert not (assigned & lookup.keys())
        assigned.update(lookup)
        targets.append((k,lookup,{}))
    assert sum(len(l) for _,l,_ in targets)==old['complete_B_blocks']
    seeds=[]
    for e in data['entries']:
        z=bytes.fromhex(e['state'])
        s=tuple(int(c,16) for c in e['solution'])
        g=check(z,s,13)
        assert play(g,undo(s))==z
        seeds.append((g,tuple(undo(s))))
    tested=matches=0
    for source,(g,w) in enumerate(seeds):
        from itertools import product
        for length in range(max_prefix+1):
            prefixes=product(range(16),repeat=length)
            for prefix in prefixes:
                tested+=1
                word=reduce_prefix(prefix+w)
                z=play(g,word)
                assert z==play(g,prefix+w)
                sol=tuple(undo(word))
                k,_=norm(z)
                for target,lookup,entries in targets:
                    for pi,cii,ren in lookup.get(k,()):
                        zz=transform(z,pi,cii)
                        ss=tuple(ren[m] for m in sol)
                        kk,tr=norm(zz)
                        assert kk==target and play(zz,ss) in frames
                        prev=entries.get(zz)
                        if prev is None or len(ss)<len(prev[0]):
                            entries[zz]=(ss,tr,(source,prefix))
                        matches+=1
    def price_maps(t):
        c0,t0=ci[t[:24]],ti[t[24:36]]
        return ([ci[mul(b.core[c0],p)[:24]] for p in b.core],
                [ti[mul(b.trit[t0],p)[24:36]] for p in b.trit])
    def holes(entries,budget):
        rows=sorted(entries.values(),key=lambda r:len(r[0]))
        assert rows
        maps=[(len(s),*price_maps(t)) for s,t,_ in rows]
        return {(c,t) for c in range(11520) for t in range(81)
                if all(n+b.depth[81*cm[c]+tm[t]]>budget for n,cm,tm in maps)}
    results=[]
    for k,lookup,entries in targets:
        # Rebuild the ≤1-prefix baseline on exactly this representative.
        before={z:r for z,r in entries.items() if len(r[2][1])<=1}
        # A cheaper length-two representation may have replaced an earlier
        # one; independently regenerate the baseline to avoid that ambiguity.
        before={}
        for source,(g,w) in enumerate(seeds):
            for pref in [()]+[(m,) for m in range(16)]:
                word=reduce_prefix(pref+w)
                z=play(g,word)
                kk,_=norm(z)
                if kk!=k:continue
                ss=tuple(undo(word)); _,tr=norm(z)
                before[z]=(ss,tr,(source,pref))
        # Include all transported baseline entries, including symmetry ties.
        for source,(g,w) in enumerate(seeds):
            for pref in [()]+[(m,) for m in range(16)]:
                word=reduce_prefix(pref+w); z=play(g,word)
                kk,_=norm(z)
                for pi,cii,ren in lookup.get(kk,()):
                    zz=transform(z,pi,cii); ss=tuple(ren[m] for m in undo(word))
                    _,tr=norm(zz)
                    if zz not in before or len(ss)<len(before[zz][0]):
                        before[zz]=(ss,tr,(source,pref))
        h0=holes(before,21); h=holes(entries,21)
        assert h<=h0
        sample=[]
        for c,t in sorted(h0-h)[:8]:
            u=mul(b.core[c],b.trit[t])
            target=step(k,u)
            for z,(s,tr,origin) in entries.items():
                v=mul(tr,u)
                cc,tt=ci[v[:24]],ti[v[24:36]]
                if len(s)+b.depth[81*cc+tt]<=21:
                    assert step(z,v)==target
                    sol=undo(b.path(81*cc+tt))+list(s)
                    check(target,sol,21)
                    sample.append(dict(target=target.hex(),solution=''.join(format(m,'x') for m in sol)))
                    break
            else:raise AssertionError('missing repair')
        results.append(dict(key=k.hex(),orbit_blocks=len(lookup),entries=len(entries),
            holes_before=len(h0),holes_after=len(h),newly_complete=bool(h0) and not h,
            remaining_offsets_sha256=sha256(repr(sorted(h)).encode()).hexdigest(),
            dual_replayed_repairs=sample))
    return dict(input_sha256=sha256(inp.read_bytes()).hexdigest(),
        profile_sha256=sha256(profile.read_bytes()).hexdigest(),
        max_prefix=max_prefix,tested_goal_end_prefixes=tested,transported_matches=matches,
        selected_orbits=len(results),results=results,
        seconds=round(monotonic()-start,3),
        scope=f'Exact ≤21 union of pinned words with 0–{max_prefix} charged goal-end prefixes, '
              'same-face reduction and B-preserving symmetries, restricted to the '
              'three pinned ≤23-complete block orbits. No global novelty claim.')

if __name__=='__main__':
    p=ArgumentParser()
    p.add_argument('--max-prefix',type=int,choices=(2,3),default=2)
    print(json.dumps(main(p.parse_args().max_prefix),indent=2))
