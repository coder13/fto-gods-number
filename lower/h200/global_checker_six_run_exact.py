"""Capped exact six-run search for a fixed body, with a shallow BFS control.

The result is complete only if every affordable edge tuple was processed
and every center join completed. The cap never turns missing work into
an exclusion. This is a research prototype.
"""
from collections import Counter
from hashlib import sha256
from time import monotonic
import json
from global_checker_six_run_preflight import triple_index
from global_checker_six_run_control import join_tuple
from global_checker_five_run_join import Transport
from global_checker_guard_slice_seeds import ROOT,S
from global_checker_interleaved_fiber import inv,mul
from global_checker_route import A,B,End
from extend23 import check,rename
from model import moves,rotations,solved,step,play,undo

def edge_matches(target,first,second,budget):
    _,_,prefixes=first
    suffix,_,_=second
    for rr,rot in enumerate(rotations):
        y=step(target,inv(rot))
        edge=bytes(v-24 for v in y[24:36])
        for pi,cost,abc in prefixes:
            if cost>budget:continue
            for d,def_ in suffix.get(mul(pi,edge),()):
                if cost+d<=budget:yield rr,abc+def_

def solve(target,ends,transports,indexes,ids,budget,max_tuples):
    minima=[[min(end.depth[81*c+t] for c in range(11520))
             for t in range(81)] for end in ends]
    best={}
    stats=Counter()
    complete=True
    for side,(left,right) in enumerate((ends,ends[::-1])):
        first,second=(indexes if side==0 else indexes[::-1])
        for frame,trits in edge_matches(target,first,second,budget):
            if stats['processed']>=max_tuples:
                complete=False
                break
            found,detail=join_tuple(target,side,frame,trits,left,right,
                                    transports,ids,budget,
                                    (minima[side],minima[1-side]))
            stats['processed']+=1
            stats['priced_products']+=detail['priced_products']
            if detail['stopped']:
                stats['stopped_center_joins']+=1
                complete=False
                continue
            for ix,(cost,path) in found.items():
                if ix not in best or cost<best[ix][0]:
                    best[ix]=(cost,side,path)
        if stats['processed']>=max_tuples and not complete:break
    return best,dict(stats,complete=complete)

def main():
    start=monotonic()
    a,b=End(A),End(B)
    ts=[Transport(end,S[i]) for i,end in enumerate((a,b))]
    indexes=[triple_index(a,b),triple_index(b,a)]
    corners=sorted(step(solved,p)[:24] for p in a.core)
    ids={v:i for i,v in enumerate(corners)}
    setup=monotonic()-start
    controls=[]
    for frame,word in ((3,[0,3,1,4]),(7,[3,0,4])):
        target=step(play(solved,word),rotations[frame])
        best,stats=solve(target,(a,b),ts,indexes,ids,len(word),64)
        assert stats['complete']
        frontier={solved};dist={solved:0}
        for depth in range(1,len(word)+1):
            nxt={step(x,m) for x in frontier for m in moves}-dist.keys()
            dist.update((x,depth) for x in nxt)
            frontier=nxt
        expected={}
        for x,d in dist.items():
          for rot in rotations:
            y=step(x,rot)
            if y[24:]!=target[24:]:continue
            ix=ids[y[:24]]
            expected[ix]=min(expected.get(ix,255),d)
        assert {ix:v[0] for ix,v in best.items()}==expected
        for ix,(cost,side,path) in best.items():
            c,i,d,j,e,k,f,l,g,m,h,n,rr=path
            left,right=((a,b),(b,a))[side]
            w=(left.path(81*c+i)+right.path(81*d+j)+left.path(81*e+k)
               +right.path(81*f+l)+left.path(81*g+m)+right.path(81*h+n))
            assert len(w)==cost and step(play(solved,w),rotations[rr])==corners[ix]+target[24:]
            check(corners[ix]+target[24:],rename(rotations[rr],undo(w)),len(word))
        controls.append(dict(budget=len(word),frame=frame,
                             corners=len(best),stats=stats,bfs_states=len(dist)))
    return dict(setup_seconds=round(setup,3),total_seconds=round(monotonic()-start,3),
                controls=controls,scope='Complete only for the shallow planted '
                'bodies. The full selected bodies exceed the tuple cap; '
                'no six-run distance exclusions are claimed.')
if __name__=='__main__':print(json.dumps(main(),indent=2))
