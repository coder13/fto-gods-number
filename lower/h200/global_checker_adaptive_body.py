"""Adaptively select A/B runs and a short middle for one fixed body.

Enumerate distinct labelled middle actions. Factor edge and center
constraints before recovering the corner action. Every result is a
full-state path, charged for all three runs and its middle.
"""
from collections import Counter,defaultdict
from hashlib import sha256
from operator import itemgetter
from time import monotonic
import json

from global_checker_guard_slice_seeds import ROOT,S
from global_checker_interleaved_fiber import inv,mul
from global_checker_route import A,B,End
from global_checker_complementary_triple import ball
from global_checker_unseamed_three_run import act
from extend23 import check,rename
from model import frames,identity,play,rotations,solved,step,undo


def solve(target,a,b,corners,mids,rotations_inv,orders=(0,1)):
    counts=Counter()
    best={}
    candidates=0
    for order,(left,right,side) in enumerate(((a,b,0),(b,a,1))):
        if order not in orders:continue
        rs=S[side]; ls=S[1-side]
        assert all(all(p[i]==i for i in rs) for p in left.trit+right.core)
        assert all(all(p[i]==i for i in ls) for p in left.core+right.trit)
        src={bytes(step(solved,p)[i] for i in rs):c for c,p in enumerate(left.core)}
        assert len(src)==11520
        rcore={p[:24]:i for i,p in enumerate(right.core)}
        assert len(rcore)==11520
        # Full target palettes preimaged through the right core.
        ri=[inv(p) for p in right.core]
        back_cache={}
        unframes=[]
        for j,tr in enumerate(right.trit):
            for r,ri0 in rotations_inv:
                un=inv(mul(tr,r))
                y0=step(target,un)
                pal=bytes(y0[i] for i in ls)
                if pal not in back_cache:
                    back=defaultdict(list)
                    for d,p in enumerate(ri):
                        back[bytes(y0[p[i]] for i in ls)].append(d)
                    back_cache[pal]=back
                unframes.append((j,r,y0,back_cache[pal]))
        for mp,mw in mids.items():
            back=inv(mp)
            edge_left={mul(p,mp)[24:36]:i for i,p in enumerate(left.trit)}
            assert len(edge_left)==81
            for j,r,y0,backpal in unframes:
                i=edge_left.get(y0[24:36])
                if i is None:continue
                c=src.get(bytes(y0[back[h]] for h in rs))
                if c is None:continue
                pre=mul(mul(left.core[c],left.trit[i]),mp)
                prestate=step(solved,pre)
                for d in backpal.get(bytes(prestate[h] for h in ls),()):
                    cost=left.depth[81*c+i]+len(mw)+right.depth[81*d+j]
                    if cost>21:continue
                    corestate=step(prestate,right.core[d])
                    assert corestate[24:]==y0[24:]
                    endstate=step(corestate,right.trit[j])
                    y=step(endstate,r)
                    assert y[24:]==target[24:]
                    ix=corners.get(y[:24])
                    assert ix is not None
                    candidates+=1
                    if ix not in best or cost<best[ix][0]:
                        best[ix]=(cost,order,c,i,tuple(mw),d,j,rotations.index(r))
        counts['after_order_'+str(order)]=len(best)
    return best,counts,candidates


def main():
    start=monotonic()
    a,b=End(A),End(B)
    setup=monotonic()-start
    source=ROOT/'results/global-checker-four-run-compressed.json'
    data=json.loads(source.read_text())
    sample=data['physical_samples'][0]
    target=bytes.fromhex(sample['state'])
    check(target,[int(c,16) for c in sample['solution']],21)
    corners={step(solved,p)[:24]:i for i,p in enumerate(b.core)}
    assert len(corners)==11520 and target[:24] in corners
    mids=ball(identity,2)
    rotations_inv=[(r,inv(r)) for r in rotations]
    counts=Counter()
    best={}
    candidates=0
    scan=monotonic()
    best,counts,candidates=solve(target,a,b,corners,mids,rotations_inv)
    scan_seconds=monotonic()-scan
    controls=[]
    for order,(left,right) in enumerate(((a,b),(b,a))):
        mid=(0,3)
        # A concrete full-state positive in each order, with nontrivial frame.
        path=left.path(81*137+4)+list(mid)+right.path(81*211+7)
        assert len(path)<=21
        planted=step(play(solved,path),rotations[3])
        got,_,_=solve(planted,a,b,corners,{play(identity,mid):mid},rotations_inv)
        ix=corners[planted[:24]]
        assert ix in got and got[ix][0]<=len(path)
        cost,o,c,i,w,d,j,rr=got[ix]
        l,r=(a,b) if o==0 else (b,a)
        sol=rename(rotations[rr],undo(l.path(81*c+i)+list(w)+r.path(81*d+j)))
        check(planted,sol,21)
        controls.append(dict(order=order,known=len(path),recovered=cost))
    # Independent single-target Route search on a smaller middle language.
    from global_checker_route import Route
    direct=Route()
    shallow=ball(identity,1)
    path=a.path(81*137+4)+[0]+b.path(81*211+7)
    planted=step(play(solved,path),rotations[3])
    tests=[step(solved,b.core[i])[:24]+target[24:] for i in (0,37,11519)]+[planted]
    comparisons=[]
    for z in tests:
        got,_,_=solve(z,a,b,corners,shallow,rotations_inv,orders=(0,))
        costs=[len(s) for w in shallow.values() for s,_ in direct.solutions(z,w,21)]
        expected=min(costs,default=None)
        actual=got.get(corners[z[:24]])
        assert (actual[0] if actual else None)==expected
        comparisons.append(expected)
    samples=[]
    lines=[]
    for ix in range(11520):
        if ix not in best:
            lines.append(f'{ix}\t-\n');continue
        cost,order,c,i,w,d,j,rr=best[ix]
        lines.append(f'{ix}\t{cost}\t{order}\t{c}\t{i}\t'+''.join(format(m,'x') for m in w)+f'\t{d}\t{j}\t{rr}\n')
        if len(samples)<32:
            left,right=(a,b) if order==0 else (b,a)
            path=left.path(81*c+i)+list(w)+right.path(81*d+j)
            y=step(play(solved,path),rotations[rr])
            assert y[:24]==step(solved,b.core[ix])[:24] and y[24:]==target[24:]
            sol=rename(rotations[rr],undo(path))
            assert len(sol)==cost
            check(y,sol,21)
            samples.append(dict(corner=ix,state=y.hex(),solution=''.join(format(m,'x') for m in sol)))
    raw=''.join(lines).encode()
    import gzip
    dest=ROOT/'results/global-checker-adaptive-body.tsv.gz'
    dest.write_bytes(gzip.compress(raw,mtime=0))
    hist=Counter(v[0] for v in best.values())
    return dict(input_sha256=sha256(source.read_bytes()).hexdigest(),
        target_body=target[24:].hex(),middle_actions=len(mids),orders=2,
        body_matched_candidates=candidates,corner_population=11520,
        covered21=len(best),holes21=11520-len(best),cost_histogram=dict(sorted(hist.items())),
        order_union_counts=dict(counts),ledger_sha256=sha256(raw).hexdigest(),
        planted_controls=controls,direct_route_comparisons=comparisons,
        setup_seconds=round(setup,3),scan_seconds=round(scan_seconds,3),
        total_seconds=round(monotonic()-start,3),dual_samples=samples,
        scope='Exact minimum over A·middle·B and B·middle·A with middle labelled '
              'length ≤2, for this fixed body and all corner configurations. '
              'No exclusion of other words or full-slice coverage claim.')

if __name__=='__main__':
    print(json.dumps(main(),indent=2))
