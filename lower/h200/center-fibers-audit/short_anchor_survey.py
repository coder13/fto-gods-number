"""Survey charged interleaved families from all <=2-turn solved-frame anchors.

Per-slice counts are exact for each single anchor. Different anchors may
overlap, so the best single count is a lower bound on the union.
"""
from collections import Counter
from operator import itemgetter
from pathlib import Path
import json
import sys
import time

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent))
from global_checker_interleaved_fiber import act,inv,mul,proj
from global_checker_route import A,B,End
from global_checker_guard_slice_seeds import S
from model import frames,play,undo
from family_wave_dual import check


def setup(left,right,sites):
    edges=tuple(range(24,36))
    ta={proj(p,edges) for p in left.trit}
    tb={proj(p,edges) for p in right.trit}
    assert len(ta)==len(tb)==81
    assert len({proj(p,sites) for p in left.trit})==1
    assert len({proj(p,sites) for p in right.core})==1
    right_trit={proj(p,sites):i for i,p in enumerate(right.trit)}
    assert len(right_trit)==81
    siteindex={v:i for i,v in enumerate(sites)}
    getters=[itemgetter(*(siteindex[p[i]] for i in sites)) for p in left.core]
    ca_cost=[Counter(left.depth[81*c+t] for t in range(81)) for c in range(11520)]
    cb_cost=[Counter(right.depth[81*c+t] for c in range(11520)) for t in range(81)]
    best_l=[min(range(81),key=lambda t:left.depth[81*c+t]) for c in range(11520)]
    best_r=[min(range(11520),key=lambda c:right.depth[81*c+t]) for t in range(81)]
    middles=[]; seen=set()
    for b in right.moves:
        for a in left.moves:
            u=play(bytes(range(60)),(b,a)); ue=proj(u,edges)
            assert ta & {mul(mul(ue,p),inv(ue)) for p in tb}=={bytes(range(12))}
            coset=frozenset(mul(mul(p,ue),q) for p in ta for q in tb)
            if coset in seen:continue
            assert not any(coset & old for old in seen)
            seen.add(coset);middles.append(((b,a),inv(proj(u,sites))))
    assert len(middles)==49
    # The target, middle and right trit determine the required initial
    # palette after the left core. Cache this inverse lookup across anchors.
    trits=[(p,right_trit[p]) for p in right_trit]
    def queries(target):
        return [(act(act(target,inv(p)),ui),word,ib)
                for word,ui in middles for p,ib in trits]
    return getters,ca_cost,cb_cost,best_l,best_r,queries


def main():
    start=time.monotonic()
    manifest=json.loads((HERE.parent/'results/global-checker-guard-selected-slices.json').read_text())
    reps=[(r['side'],bytes.fromhex(o['representative']))
          for r in manifest['rows'] for o in r['color_orbits']]
    assert len(reps)==24
    left,right=End(A),End(B)
    anchors=[]
    for d in range(3):
        words=[()] if d==0 else [(m,) for m in range(16)] if d==1 else [
            (m,n) for m in range(16) for n in range(16) if m%8!=n%8]
        for fi,f in enumerate(frames):
            for word in words:
                anchors.append((play(f,word),fi,word))
    result=[]; stats=[]
    for side in range(2):
        l,r=(left,right) if side==0 else (right,left)
        sites=S[side]
        getters,lc,rc,bl,br,queries=setup(l,r,sites)
        targets=[(i,t,queries(t)) for i,(s,t) in enumerate(reps) if s==side]
        # Same palette and no greater anchor cost gives identical or better
        # counts. The other pieces differ but do not affect injectivity.
        unique={}
        for x,fi,w in anchors:
            palette=bytes(x[i] for i in sites)
            if palette not in unique or len(w)<len(unique[palette][2]):
                unique[palette]=(x,fi,w)
        best={}; free=0; free_by_depth=Counter()
        for palette,(x,fi,w) in unique.items():
            index={bytes(get(palette)):i for i,get in enumerate(getters)}
            if len(index)!=11520:continue
            free+=1;free_by_depth[len(w)]+=1
            budget=21-len(w)-2
            for rid,target,qs in targets:
                total=0; witness=None
                for want,word,ib in qs:
                    ca=index.get(want)
                    if ca is None:continue
                    n=sum(a*b for da,a in lc[ca].items() for db,b in rc[ib].items()
                          if da+db<=budget)
                    total+=n
                    if n and witness is None:
                        ia,cb=bl[ca],br[ib]
                        cost=len(w)+2+l.depth[81*ca+ia]+r.depth[81*cb+ib]
                        assert cost<=21
                        witness=(cost,word,ca,ia,cb,ib)
                if rid not in best or total>best[rid][0]:
                    best[rid]=(total,x,fi,w,witness)
        stats.append(dict(side=side,distinct_palettes=len(unique),free_palettes=free,
                          free_by_cost=dict(sorted(free_by_depth.items()))))
        for rid,(n,x,fi,w,win) in best.items():
            example=None
            if win:
                # The edge cosets identify the middle and both trits;
                # the free palette identifies the left core, then the
                # corner action identifies the right core.
                assert len(set(x[24:36]))==12
                assert len({act(x[:24],p[:24]) for p in r.core})==11520
                assert all(p[24:36]==bytes(range(24,36)) for p in l.core+r.core)
                assert all(p[:24]==bytes(range(24)) for p in l.trit+r.trit)
                cost,word,ca,ia,cb,ib=win
                path=l.path(81*ca+ia)+list(word)+r.path(81*cb+ib)
                y=play(x,path); sol=undo(path)+undo(w)
                assert len(sol)==cost and bytes(y[i] for i in sites)==reps[rid][1]
                check(y,sol,21)
                example=dict(state=y.hex(),solution=''.join(format(m,'x') for m in sol))
            result.append(dict(slice=rid,side=side,states=n,anchor_frame=fi,
                               anchor_word=''.join(format(m,'x') for m in w),example=example))
    print(json.dumps(dict(anchor_candidates=len(anchors),stats=stats,
        slices=sorted(result,key=lambda r:r['slice']),seconds=round(time.monotonic()-start,3),
        scope='Best single free-palette anchor per named slice. Counts across slices '
              'and anchors may overlap. No full-slice coverage or historical novelty claim.'),indent=2))


if __name__=='__main__':main()
