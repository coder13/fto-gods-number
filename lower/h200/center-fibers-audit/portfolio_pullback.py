"""Measure correlated misses for two entrances using exact two-run certificates."""
from collections import defaultdict
from hashlib import sha256
from pathlib import Path
import gzip,json,sys
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent))
from global_checker_route import A,B,End
from global_checker_guard_slice_seeds import S
from global_checker_interleaved_fiber import proj,inv
from global_checker_unseamed_three_run import act
from model import frames,identity,moves,rotations,solved,step,play,undo,group_actions
from extend23 import check,rename

def part(x):
    return bytes(x.index(c) for c in x)

def targets():
    cfg=json.loads((HERE/'portfolio-targets.json').read_text())
    out=[set(),set()]
    site0={v:i for i,v in enumerate(S[0])}
    for p,_ in group_actions():
        side=next(s for s in range(2) if p[S[s][0]] in site0)
        for h in cfg['representatives']:
            z=bytes.fromhex(h)
            out[side].add(part(bytes(z[site0[p[i]]] for i in S[side])))
    assert [len(s) for s in out]==[cfg['seeds']]*2
    return out

def main():
    k=targets()
    def enters(body):
        full=bytes(24)+body
        return any(part(bytes(full[i] for i in sites)) in k[s]
                   for s,sites in enumerate(S))
    actions={}
    for i in range(16):
        for j in range(16):
            if i%8!=j%8:actions.setdefault(step(moves[i],moves[j]),(i,j))
    assert len(actions)==208
    short=[identity,*moves]
    manifest=json.loads((HERE/'four-run-body-panel-manifest.json').read_text())
    selected=[]
    for r in sorted(manifest['bodies'],key=lambda r:(r['slice'],r['sample'])):
        body=bytes.fromhex(r['body'])
        if any(enters(step(bytes(24)+body,p)[24:]) for p in short):continue
        routes=[(p,w) for p,w in actions.items() if enters(step(bytes(24)+body,p)[24:])]
        if len(routes)>=2:
            selected.append((r,body,routes))
            if len(selected)==4:break
    assert len(selected)==4
    ends=[End(A),End(B)]
    corners=sorted(step(solved,p)[:24] for p in ends[0].core)
    ci={c:i for i,c in enumerate(corners)}
    assert len(ci)==11520
    palettes=[bytes(solved[i] for i in sites) for sites in S]
    core=[[ [proj(p,sites) for p in e.core] for sites in S] for e in ends]
    trit=[[ [proj(p,sites) for p in e.trit] for sites in S] for e in ends]
    # Edge products identify at most one pair of trits in either order.
    edgeidx=[]
    for side in range(2):
        d={}
        for a,p in enumerate(ends[side].trit):
            for b,q in enumerate(ends[1-side].trit):
                e=step(p,q)[24:36]
                assert e not in d
                d[e]=(a,b)
        edgeidx.append(d)
    firstidx=[]
    for side in range(2):
        d=defaultdict(list)
        for c,p in enumerate(core[side][side]):d[act(palettes[side],p)].append(c)
        firstidx.append(d)
    destcache={}
    def catalogue(body):
        if body in destcache:return destcache[body]
        best={}
        for rr,rot in enumerate(rotations):
            y=step(bytes(24)+body,inv(rot))
            for side in range(2):
                other=1-side
                pair=edgeidx[side].get(y[24:36])
                if pair is None:continue
                a,b=pair
                ys=bytes(y[i] for i in S[side])
                yt=bytes(y[i] for i in S[other])
                cs=firstidx[side].get(act(ys,inv(trit[other][side][b])),())
                mid=act(palettes[other],trit[side][other][a])
                ds=[d for d,p in enumerate(core[other][other]) if act(mid,p)==yt]
                left,right=ends[side],ends[other]
                for c in cs:
                    x=left.depth[81*c+a]
                    for d in ds:
                        cost=x+right.depth[81*d+b]
                        if cost>21:continue
                        cp=step(left.core[c],right.core[d])
                        corner=act(act(solved[:24],cp[:24]),rot[:24])
                        ix=ci[corner]
                        if ix not in best or cost<best[ix][0]:
                            best[ix]=(cost,side,c,a,d,b,rr)
        for ix,(cost,side,c,a,d,b,rr) in best.items():
            left,right=ends[side],ends[1-side]
            w=left.path(81*c+a)+right.path(81*d+b)
            assert len(w)==cost and step(play(solved,w),rotations[rr])==corners[ix]+body
        # Independent physical replay of evenly spaced retained certificates.
        indices=sorted(best)
        for ix in indices[::max(1,len(indices)//8)]:
            cost,side,c,a,d,b,rr=best[ix]
            left,right=ends[side],ends[1-side]
            w=left.path(81*c+a)+right.path(81*d+b)
            check(corners[ix]+body,rename(rotations[rr],undo(w)),21)
        destcache[body]=best
        return best
    def solution(row):
        cost,side,c,a,d,b,rr=row
        left,right=ends[side],ends[1-side]
        return rename(rotations[rr],undo(left.path(81*c+a)+right.path(81*d+b)))
    controls=[]
    for side,rr in ((0,0),(1,3),(0,7),(1,11)):
        left,right=ends[side],ends[1-side]
        li=next(i for i,d in enumerate(left.depth) if d==5 and i%81!=0)
        ri=next(i for i,d in enumerate(right.depth) if d==6 and i%81!=0)
        word=left.path(li)+right.path(ri)
        state=step(play(solved,word),rotations[rr])
        cat=catalogue(state[24:])
        ix=ci[state[:24]]
        assert ix in cat and cat[ix][0]<=len(word)
        check(state,solution(cat[ix]),21)
        controls.append(dict(side=side,frame=rr,planted=len(word),found=cat[ix][0]))
    rows=[]
    masks=[]
    for r,body,routes in selected:
        pulls=[]
        for p,w in routes[:2]:
            db=step(bytes(24)+body,p)[24:]
            cat=catalogue(db)
            pulled={i for i,c in enumerate(corners) if ci[act(c,p[:24])] in cat}
            pulls.append(pulled)
            mask=sum(1<<i for i in pulled).to_bytes(1440,'little')
            masks.append(dict(slice=r['slice'],sample=r['sample'],entrance=list(w),
                              destination_body=db.hex(),mask=mask.hex()))
            for i in sorted(pulled)[::max(1,len(pulled)//4)]:
                destix=ci[act(corners[i],p[:24])]
                sol=list(w)+solution(cat[destix])
                assert play(corners[i]+body,sol) in frames and len(sol)<=23
                check(corners[i]+body,sol,23)
        a,b=pulls
        rows.append(dict(slice=r['slice'],sample=r['sample'],eligible_two_turns=len(routes),
                         entrances=[list(w) for _,w in routes[:2]],
                         success=[len(a),len(b)],both_success=len(a&b),
                         both_miss=11520-len(a|b),miss_by_route=[11520-len(a),11520-len(b)],
                         independent_miss_reference=(11520-len(a))*(11520-len(b))/11520))
    raw=json.dumps(masks,separators=(',',':')).encode()
    (HERE/'portfolio-pullback-masks.json.gz').write_bytes(gzip.compress(raw,mtime=0))
    return dict(rows=rows,planted_controls=controls,distinct_destination_bodies=len(destcache)-4,
                mask_sha256=sha256(raw).hexdigest(),
                scope='First four frozen panel bodies with no <=1-turn entrance and at least '
                      'two distinct 2-turn actions into the portfolio K. First two actions in '
                      'native lexicographic order. Masks use exact <=21 two-run certificates '
                      'over both orders and all 12 frames. Missing bits are catalogue misses, '
                      'not unrestricted distance exclusions. Other entrances may repair them.')
if __name__=='__main__':
    print(json.dumps(main(),indent=2))
