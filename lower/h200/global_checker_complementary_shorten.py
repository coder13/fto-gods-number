"""Local exact colored-state rewrites for the three pinned complete-at-23 pairs.

Replace a contiguous window of at most seven moves by a shorter path found
with a 3+3 (or smaller) join. This is a positive-only shortening test.
"""
from collections import Counter
from hashlib import sha256
from time import monotonic
import json

from global_checker_guard_slice_seeds import ROOT,transform
from global_checker_interleaved_fiber import inv,mul
from global_checker_route import B,End
from extend23 import check
from model import group_actions,identity,moves,play,solved,step,undo


def ball(x,d):
    out={x:()}
    layer=[x]
    for _ in range(d):
        new=[]
        for z in layer:
            w=out[z]
            for m in range(16):
                y=step(z,moves[m])
                if y not in out:
                    out[y]=w+(m,)
                    new.append(y)
        layer=new
    return out


def shorten(x,w):
    w=tuple(w)
    changes=[]
    while True:
        states=[x]
        for m in w:states.append(step(states[-1],moves[m]))
        best=None
        for n in range(min(7,len(w)),1,-1):
            a=(n-1)//2; b=n-1-a
            for j in range(len(w)-n+1):
                left=ball(states[j],a)
                right=ball(states[j+n],b)
                common=left.keys() & right.keys()
                if not common:continue
                z=min(common,key=lambda z:(len(left[z])+len(right[z]),z))
                v=left[z]+tuple(undo(right[z]))
                candidate=w[:j]+v+w[j+n:]
                assert len(candidate)<len(w) and play(x,candidate)==states[-1]
                if best is None or (len(candidate),candidate)<(len(best),best):
                    best=candidate
        if best is None:return w,changes
        changes.append((len(w),len(best)))
        w=best


def main():
    start=monotonic()
    inp=ROOT/'results/global-checker-complementary-stripe.json'
    lifts=ROOT/'results/global-checker-complementary-lifts.json'
    profile=ROOT/'results/global-checker-complementary-three-prefix.json'
    data=json.loads(inp.read_text()); orig=json.loads(lifts.read_text())
    refs=json.loads(profile.read_text())['results']
    b=End(B)
    ci={p[:24]:i for i,p in enumerate(b.core)}
    ti={p[24:36]:i for i,p in enumerate(b.trit)}
    vi={step(solved,p)[:24]:i for i,p in enumerate(b.core)}
    cinv=[inv(p) for p in b.core]
    def norm(z):
        c=vi[z[:24]]
        v=step(z,cinv[c])
        t=min(range(81),key=lambda j:step(v,b.trit[j])[24:36])
        tr=mul(cinv[c],b.trit[t])
        return step(z,tr),tr
    seeds=[]
    for e in data['entries']:
        z=bytes.fromhex(e['state']); s=tuple(int(c,16) for c in e['solution'])
        seeds.append((check(z,s,13),tuple(undo(s))))
    results=[]
    for ref in refs:
        ex=next(e for e in orig['complete_examples'] if e['key']==ref['key'])
        key=bytes.fromhex(ex['key'])
        rows=[]
        for source,m,gi in ex['origins']:
            g,w=seeds[source]
            from global_checker_index_trace import reduce_prefix
            v=w if m==-1 else reduce_prefix((m,)+w)
            p,c=group_actions()[gi]; pi=inv(p)
            ren=[moves.index(mul(pi,mul(a,p))) for a in moves]
            z=transform(play(g,v),p,c)
            s=tuple(ren[a] for a in undo(v))
            k,t=norm(z)
            assert k==key and play(z,s) in __import__('model').frames
            check(z,s,14)
            short,changes=shorten(z,s)
            check(z,short,14)
            rows.append((z,t,s,short,changes))
        def price(short):
            maps=[]
            for z,tr,s,v,_ in rows:
                c0,t0=ci[tr[:24]],ti[tr[24:36]]
                cm=[ci[mul(b.core[c0],p)[:24]] for p in b.core]
                tm=[ti[mul(b.trit[t0],p)[24:36]] for p in b.trit]
                maps.append((len(v if short else s),cm,tm))
            return sum(min(n+b.depth[81*cm[c]+tm[t]] for n,cm,tm in maps)<=21
                       for c in range(11520) for t in range(81))
        before=price(False); after=price(True)
        assert before==933120-ref['holes_before'] and after>=before
        results.append(dict(key=key.hex(),orbit_blocks=ref['orbit_blocks'],
            costs_before=[len(r[2]) for r in rows],costs_after=[len(r[3]) for r in rows],
            changes=[r[4] for r in rows],within21_before=before,within21_after=after,
            solutions=[''.join(format(m,'x') for m in r[3]) for r in rows],
            states=[r[0].hex() for r in rows]))
    return dict(input_sha256=sha256(inp.read_bytes()).hexdigest(),
        results=results,seconds=round(monotonic()-start,3),
        scope='Exact local colored-state window replacement ≤7, for three pinned '
              'complete-at-23 block orbits only. The search is not an optimality proof.')

if __name__=='__main__':
    print(json.dumps(main(),indent=2))
