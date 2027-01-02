"""Lift a paired 12-turn certificate through a three-center equality.

Join distinct ≤2 colored prefixes to distinct ≤3 labelled suffix actions.
The filter observes only the three moved center sites of the relative
permutation. No full length-12 path enumeration is performed.
"""
from collections import Counter,defaultdict
from hashlib import sha256
from time import monotonic
import json

from global_checker_guard_slice_seeds import ROOT,S,transform
from global_checker_interleaved_fiber import inv,mul
from global_checker_route import B,End
from global_checker_index_trace import reduce_prefix
from extend23 import check
from model import frames,group_actions,identity,moves,play,solved,step,undo


def ball(start,depth):
    paths={start:()}
    layer=[start]
    for _ in range(depth):
        new=[]
        for x in layer:
            for m,p in enumerate(moves):
                y=step(x,p)
                if y not in paths:
                    paths[y]=paths[x]+(m,)
                    new.append(y)
        layer=new
    return paths


def main():
    start=monotonic()
    path=ROOT/'results/global-checker-complementary-stripe.json'
    data=json.loads(path.read_text())
    b=End(B)
    ci={p[:24]:i for i,p in enumerate(b.core)}
    ti={p[24:36]:i for i,p in enumerate(b.trit)}
    vi={step(solved,p)[:24]:i for i,p in enumerate(b.core)}
    cinv=[inv(p) for p in b.core]
    def unpack(p):
        c,t=ci[p[:24]],ti[p[24:36]]
        assert mul(b.core[c],b.trit[t])==p
        return 81*c+t
    def norm(z):
        c=vi[z[:24]]; v=step(z,cinv[c])
        t=min(b.trit,key=lambda p:bytes(v[p[i]] for i in range(24,36)))
        tr=mul(cinv[c],t)
        return step(z,tr),tr
    h=bytes.fromhex(data['relative_action'])
    assert unpack(h)>=0
    report=json.loads((ROOT/'results/global-checker-mixed-offsets.json').read_text())
    r,=[r for r in report['reports'] if (r['left'],r['right'])==(10,10)]
    bad={play(identity,[int(c,16) for c in row['scramble']]) for row in r['offsets']}
    assert h not in bad and h[24:36]==identity[24:36]
    # Choose the cheaper one-turn lift of the original pair. Its two
    # 12-turn words have a common five-turn prefix and seven-turn endings.
    words=[]; goals=[]
    for e in data['entries']:
        z=bytes.fromhex(e['state'])
        s=tuple(int(c,16) for c in e['solution'])
        goals.append(check(z,s,13))
        words.append(reduce_prefix((0,)+tuple(undo(s))))
    assert goals[0]==goals[1] and all(len(w)==12 for w in words)
    j=next(i for i,(a,c) in enumerate(zip(*words)) if a!=c)
    assert j==5
    ends=[w[j:] for w in words]
    a,c=[play(identity,w) for w in ends]
    delta=mul(a,mul(h,inv(c)))
    support=[i for i in range(60) if delta[i]!=i]
    assert len(support)==3 and all(i>=36 for i in support)
    assert step(play(goals[0],words[0][:j]),delta)==play(goals[0],words[0][:j])
    # All 9/9 misses for this relative action, obtained from the 2,489
    # radius-nine misses. Inverses act on the left of the target offset.
    hi=inv(h)
    bad9=[]
    for k,d in enumerate(b.depth):
        if d<=9:continue
        cc,tt=divmod(k,81); u=mul(b.core[cc],b.trit[tt])
        if b.depth[unpack(mul(hi,u))]>9:bad9.append(u)
    assert len(bad9)==49
    prefixes=ball(goals[0],2)
    actions=ball(identity,3)
    by_triple=defaultdict(list)
    for v,w in actions.items():
        by_triple[tuple(v[i] for i in support)].append((v,w))
    groups={}
    matched=0
    for x,u in prefixes.items():
        for triple,rows in by_triple.items():
            if len({x[i] for i in triple})!=1:continue
            for v,w in rows:
                q=tuple(u)+tuple(w)
                assert len(q)<=5
                y=step(x,v)
                assert step(y,delta)==y
                zz=[step(y,p) for p in (a,c)]
                assert step(zz[0],h)==zz[1]
                k,t=norm(zz[0]); k2,t2=norm(zz[1])
                assert k==k2
                entry=groups.setdefault(k,{})
                for z,tr,end in zip(zz,(t,t2),ends):
                    word=reduce_prefix(q+tuple(end))
                    assert len(word)<=12 and play(goals[0],word)==z
                    row=(len(word),tr,tuple(undo(word)),q)
                    if z not in entry or row[0]<entry[z][0]:entry[z]=row
                matched+=1
    # Previous one-turn lift catalogue, including all 288 preserving images.
    prior=set()
    original=[]
    for e in data['entries']:
        s=tuple(int(c,16) for c in e['solution'])
        z=bytes.fromhex(e['state']); g=check(z,s,13)
        w=tuple(undo(s))
        original.append((g,w))
    for p,c0 in group_actions():
        pi=inv(p)
        ren=[moves.index(mul(pi,mul(m,p))) for m in moves]
        if {ren[f]%8 for f in B}!=set(B):continue
        for g,w in original:
            for q in [()]+[(m,) for m in range(16)]:
                z=transform(play(g,reduce_prefix(q+w)),p,c0)
                prior.add(norm(z)[0])
    plan=json.loads((ROOT/'results/global-checker-guard-selected-slices.json').read_text())
    slices=[(r['side'],bytes.fromhex(o['representative']))
            for r in plan['rows'] for o in r['color_orbits']]
    # Invert the core/trit palette actions once. A block key's two
    # projections then identify all (factor index, named slice) matches.
    palette_index=[defaultdict(list),defaultdict(list)]
    for side,factors in ((0,b.trit),(1,b.core)):
        sites=S[side]; index={v:i for i,v in enumerate(sites)}
        for j,p in enumerate(factors):
            pi=inv(p)
            ix=[index[pi[i]] for i in sites]
            for rid,(s,colors) in enumerate(slices):
                if s==side:
                    palette_index[side][bytes(colors[i] for i in ix)].append((j,rid))
    slice_totals={kind:Counter() for kind in ('all23','covered21','new23','new21')}
    both=Counter()
    full=0; covered=0; fresh_full=0; fresh_covered=0
    hist=Counter(); samples=[]; replay_counts=Counter(); replay_examples=[]
    for k,entries in groups.items():
        rows=list(entries.items())
        # Any matched pair has both costs ≤12; its 49 misses bound all holes.
        z,(cost,tr,s,q)=rows[0]
        # Find the associated second entry by its exact relative action.
        zz=step(z,h)
        assert zz in entries
        assert cost<=12 and entries[zz][0]<=12
        ti0=inv(tr)
        holes=[mul(ti0,u) for u in bad9]
        initial_holes=holes[:]
        # If the first entry costs <12, all these candidates are still a
        # superset of the true holes, so test it as well.
        for zz,(n,trr,ss,qq) in rows:
            holes=[u for u in holes if n+b.depth[unpack(mul(trr,u))]>21]
            if not holes:break
        assert len(holes)<=49
        n=933120-len(holes)
        covered+=n; full+=not holes; hist[len(holes)]+=1
        category='complete21' if not holes else 'partial21'
        if replay_counts[category]<4:
            repaired=[u for u in initial_holes if u not in holes]
            trials=[mul(b.core[c],b.trit[t]) for c,t in ((0,0),(1,1),(37,9),(11519,80))]
            trials+=repaired[:4]
            for u in trials:
                target=step(k,u)
                for z,(cost,tr,s,q) in rows:
                    v=mul(tr,u); ix=unpack(v)
                    if cost+b.depth[ix]<=21:
                        assert step(z,v)==target
                        sol=undo(b.path(ix))+list(s)
                        check(target,sol,21)
                        if len(replay_examples)<16:
                            replay_examples.append(dict(target=target.hex(),
                                solution=''.join(format(m,'x') for m in sol)))
                        break
                else:
                    assert u in holes
            replay_counts[category]+=1
        cs=palette_index[1].get(bytes(k[i] for i in S[1]),())
        ts=palette_index[0].get(bytes(k[i] for i in S[0]),())
        cm=dict(cs); tm=dict(ts)
        assert len(cm)==len(cs) and len(tm)==len(ts)
        totals=Counter()
        for _,rid in cs:totals[rid]+=81
        for _,rid in ts:totals[rid]+=11520
        double=len(cs)*len(ts)
        missed=Counter(); missed_both=0
        for u in holes:
            cc,tt=divmod(unpack(u),81)
            if cc in cm:missed[cm[cc]]+=1
            if tt in tm:missed[tm[tt]]+=1
            if cc in cm and tt in tm:missed_both+=1
        for rid,v in totals.items():
            slice_totals['all23'][rid]+=v
            slice_totals['covered21'][rid]+=v-missed[rid]
            if k not in prior:
                slice_totals['new23'][rid]+=v
                slice_totals['new21'][rid]+=v-missed[rid]
        both['all23']+=double
        both['covered21']+=double-missed_both
        if k not in prior:
            both['new23']+=double
            both['new21']+=double-missed_both
        if k not in prior:
            fresh_covered+=n;fresh_full+=not holes
            if len(samples)<12:
                z,(cost,tr,s,q)=rows[0]
                check(z,list(s),12)
                samples.append(dict(key=k.hex(),entry=z.hex(),
                    solution=''.join(format(m,'x') for m in s),
                    prefix=''.join(format(m,'x') for m in q),holes=len(holes)))
    return dict(input_sha256=sha256(path.read_bytes()).hexdigest(),
        shared_prefix_length=j,ending_lengths=list(map(len,ends)),
        delta_support=support,projection_prefixes=len(prefixes),
        projection_suffixes=len(actions),matching_joins=matched,
        distinct_B_blocks=len(groups),previous_one_turn_blocks=len(prior),
        blocks_already_in_previous=len(set(groups)&prior),
        complete_at21=full,covered_at21=covered,holes_in_selected=933120*len(groups)-covered,
        new_complete_blocks_vs_previous=fresh_full,
        covered_in_new_blocks_vs_previous=fresh_covered,
        named_slice_intersections={kind:dict(per_slice=[v[i] for i in range(len(slices))],
            both_sides=both[kind],union=sum(v.values())-both[kind])
            for kind,v in slice_totals.items()},
        replayed_blocks=dict(replay_counts),dual_replay_examples=replay_examples,
        hole_histogram=sorted(hist.items()),
        key_digest=sha256(b''.join(sorted(groups))).hexdigest(),
        sample_dual_replays=samples,seconds=round(monotonic()-start,3),
        scope='Exact union of recorded paired lifts and B-only tails in the '
              'generated fixed-frame blocks. New means absent from the prior '
              'pinned one-turn family only; no global or selected-slice novelty claim.')

if __name__=='__main__':
    print(json.dumps(main(),indent=2))
