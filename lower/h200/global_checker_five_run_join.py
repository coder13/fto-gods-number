"""Exact target-first five-run join, using center palette transporters.

For a fixed body, output the cheapest charged route for each visible corner.
The preflight's lower-priced middle core is replaced by actual transporters.
"""
from collections import Counter,defaultdict
from bisect import bisect_right
from hashlib import sha256
from time import monotonic
import gzip,json
from global_checker_adaptive_stripe import action
from global_checker_five_run_preflight import edge_index,tuples
from global_checker_guard_slice_seeds import ROOT,S
from global_checker_interleaved_fiber import inv,mul,proj
from global_checker_route import A,B,End
from extend23 import check,rename
from model import moves,rotations,solved,step,play,undo

class Transport:
    def __init__(self,end,sites):
        core=[proj(p,sites) for p in end.core]
        self.index={p:i for i,p in enumerate(core)}
        assert len(self.index)==11520
        gens=[proj(moves[m],sites) for m in end.moves[::2]]
        assert all(p in self.index for p in gens)
        self.which={}
        self.stab=[]
        self.core=core
        from global_checker_adaptive_stripe import palettes
        for rep in palettes():
            if rep in self.which:continue
            oid=len(self.stab)
            self.stab.append([p for p in core if action(rep,p)==rep])
            self.which[rep]=(oid,bytes(range(12)))
            queue=[rep]
            for x in queue:
                _,tx=self.which[x]
                for g in gens:
                    y=action(x,g)
                    if y not in self.which:
                        ty=mul(tx,g)
                        assert ty in self.index
                        self.which[y]=(oid,ty)
                        queue.append(y)
                    else:assert self.which[y][0]==oid
            assert len(queue)*len(self.stab[oid])==11520
        assert len(self.which)==369600

def join(target,left,right,side,index,transport,budget,corner_ids):
    rs,ls=S[side],S[1-side]
    tr=transport[side]
    lc=[proj(p,rs) for p in left.core]
    lci=[inv(p) for p in lc]
    rc=[proj(p,ls) for p in right.core]
    rci=[inv(p) for p in rc]
    lt=[proj(p,ls) for p in left.trit]
    rt=[proj(p,rs) for p in right.trit]
    colors=sorted({solved[h] for h in rs})
    rs0=bytes(colors.index(solved[h]) for h in rs)
    ls0=bytes(solved[h] for h in ls)
    pair_src={}
    min_l=[min(left.depth[81*c+t] for c in range(11520)) for t in range(81)]
    min_r=[min(right.depth[81*c+t] for c in range(11520)) for t in range(81)]
    lcorner=[p[:24] for p in left.core]
    rcorner=[p[:24] for p in right.core]
    best={}
    counts=Counter()
    for rr,y,(i,j,k,l,m) in tuples(target,index):
        counts['edge_tuples']+=1
        if min_l[i]+min_r[j]+min_l[k]+min_r[l]+min_l[m]>budget:continue
        if i not in pair_src:
            src={action(action(ls0,lt[i]),p):d for d,p in enumerate(rc)}
            assert len(src)==11520
            pair_src[i]=src
        pairs=[]
        yl=action(bytes(y[h] for h in ls),inv(lt[m]))
        for f,p in enumerate(rci):
            d=pair_src[i].get(action(action(yl,p),inv(lt[k])))
            if d is not None:
                cost=right.depth[81*d+j]+right.depth[81*f+l]
                if cost+min_l[i]+min_l[k]+min_l[m]<=budget:
                    pairs.append((cost,d,f))
        if not pairs:continue
        pairs.sort()
        minpair=pairs[0][0]
        counts['double_pairs']+=len(pairs)
        post=defaultdict(list)
        yr=bytes(colors.index(y[h]) for h in rs)
        for g,p in enumerate(lci):
            cost=left.depth[81*g+m]
            if cost+min_l[i]+min_l[k]+minpair>budget:continue
            w=action(action(yr,p),inv(rt[l]))
            oid,tw=tr.which[w]
            post[oid].append((cost,g,tw))
        for oid in post:post[oid].sort()
        prices={oid:[x[0] for x in row] for oid,row in post.items()}
        prebase=action(rs0,rt[j]) if False else None
        for c,p in enumerate(lc):
            cc=left.depth[81*c+i]
            lim=budget-cc-min_l[k]-minpair
            if lim<0:continue
            z=action(action(rs0,p),rt[j])
            oid,tz=tr.which[z]
            if oid not in post:continue
            n=bisect_right(prices[oid],lim)
            tzi=inv(tz)
            for gc,g,tw in post[oid][:n]:
                for h in tr.stab[oid]:
                    ep=mul(mul(tzi,h),tw)
                    e=tr.index[ep]
                    ec=left.depth[81*e+k]
                    remain=budget-cc-gc-ec
                    if remain<minpair:continue
                    for pc,d,f in pairs:
                        if pc>remain:break
                        cost=cc+pc+ec+gc
                        counts['charged_products']+=1
                        cp=mul(mul(mul(mul(lcorner[c],rcorner[d]),lcorner[e]),
                                   rcorner[f]),lcorner[g])
                        ix=corner_ids[action(action(solved[:24],cp),rotations[rr][:24])]
                        if ix not in best or cost<best[ix][0]:
                            best[ix]=(cost,(c,i,d,j,e,k,f,l,g,m,rr))
    return best,counts

def main():
    start=monotonic()
    a,b=End(A),End(B)
    transports=[Transport(end,S[side]) for side,end in enumerate((a,b))]
    corners=sorted(step(solved,p)[:24] for p in a.core)
    ids={v:i for i,v in enumerate(corners)}
    assert len(ids)==11520
    setup=monotonic()-start
    source=ROOT/'center-fibers-audit/four-run-body-panel-manifest.json'
    selected=[r for r in json.loads(source.read_text())['bodies']
              if r['slice'] in (6,23) and r['sample']==1]
    assert len(selected)==2
    outputs=[dict(slice=r['slice'],sample=r['sample'],body=r['body'],orders=[])
             for r in selected]
    allbest=[{} for _ in selected]
    scan=monotonic()
    for side,(left,right) in enumerate(((a,b),(b,a))):
        index=edge_index(left,right)
        for n,(r,out) in enumerate(zip(selected,outputs)):
            target=bytes(24)+bytes.fromhex(r['body'])
            best,counts=join(target,left,right,side,index,transports,23,ids)
            out['orders'].append(dict(start_side=side,covered=len(best),counts=counts))
            for ix,(cost,path) in best.items():
                if ix not in allbest[n] or cost<allbest[n][ix][0]:
                    allbest[n][ix]=(cost,side,path)
        del index
    scan_seconds=monotonic()-scan
    for r,out,best in zip(selected,outputs,allbest):
        body=bytes.fromhex(r['body'])
        raw=[]
        hist=Counter()
        for ix in range(11520):
            if ix not in best:raw.append(f'{ix}\t-\n');continue
            cost,side,path=best[ix]
            c,i,d,j,e,k,f,l,g,m,rr=path
            left,right=((a,b),(b,a))[side]
            word=(left.path(81*c+i)+right.path(81*d+j)+left.path(81*e+k)
                  +right.path(81*f+l)+left.path(81*g+m))
            state=corners[ix]+body
            assert len(word)==cost and step(play(solved,word),rotations[rr])==state
            sol=rename(rotations[rr],undo(word))
            check(state,sol,23)
            hist[cost]+=1
            raw.append(f'{ix}\t{cost}\t{side}\t'+','.join(map(str,path))+'\t'
                       +''.join(format(v,'x') for v in sol)+'\n')
        raw=''.join(raw).encode()
        dest=ROOT/f"results/global-checker-five-run-s{r['slice']}.tsv.gz"
        dest.write_bytes(gzip.compress(raw,mtime=0))
        out.update(covered21=sum(v for d,v in hist.items() if d<=21),
                   covered23=len(best),holes21=11520-sum(v for d,v in hist.items() if d<=21),
                   holes23=11520-len(best),cost_histogram=dict(sorted(hist.items())),
                   ledger_sha256=sha256(raw).hexdigest(),dual_replayed=len(best))
    # Positive control in each order with a rotated goal. Check the recovered
    # corner and physical replay at the planted target's cost.
    controls=[]
    for side,(left,right) in enumerate(((a,b),(b,a))):
        def short(end):
            return [n for n in range(933120) if 2<=end.depth[n]<=4]
        u,v=short(left),short(right)
        word=left.path(u[17])+right.path(v[41])+left.path(u[73])+right.path(v[101])+left.path(u[129])
        planted=step(play(solved,word),rotations[3])
        index=edge_index(left,right)
        found,_=join(planted,left,right,side,index,transports,23,ids)
        assert ids[planted[:24]] in found and found[ids[planted[:24]]][0]<=len(word)
        controls.append(dict(side=side,known=len(word),recovered=found[ids[planted[:24]]][0]))
        del index
    return dict(input_sha256=sha256(source.read_bytes()).hexdigest(),bodies=outputs,
                planted_controls=controls,setup_seconds=round(setup,3),
                scan_seconds=round(scan_seconds,3),total_seconds=round(monotonic()-start,3),
                scope='Exact five-run membership at <=23 for the two fixed bodies, '
                      'both orders and all frames. All retained words dual-replayed. '
                      'No unrestricted exclusion or slice-wide claim.')
if __name__=='__main__':print(json.dumps(main(),indent=2))
