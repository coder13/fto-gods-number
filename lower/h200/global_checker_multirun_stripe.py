"""Enumerate a fixed-trit stripe with one free center palette.

This is a costed generator, not a search over all trit sequences. A partial
result remains a set of sound witnesses and is never a negative certificate.
"""
from collections import Counter
from global_checker_multirun_join import WorkLimit,ED,UNIT
from global_checker_adaptive_stripe import action
from global_checker_interleaved_fiber import inv,mul
from global_checker_guard_slice_seeds import S
from model import solved,rotations,step

def stripe(j,target,sides,trits,frame,budget=23,run_cap=3,node_cap=100000,
           product_cap=10000):
    if len(sides)!=len(trits) or set(sides)!={0,1}:
        raise ValueError('both boards and one trit per run required')
    if any(a==b for a,b in zip(sides,sides[1:])):
        raise ValueError('runs must alternate')
    y=step(target,inv(rotations[frame]))
    edge=UNIT
    for s,t in zip(sides,trits):edge=mul(edge,j.ec[s][t])
    stats=Counter();best={}
    if edge!=bytes(i-24 for i in y[24:36]):
        return best,dict(complete=True,edge_match=False)
    try:
        fixed=j.side_rows_mitm(0,sides,trits,j.encode(y,0),budget,run_cap,
                               stats,node_cap)
        if not fixed:return best,dict(stats,complete=True,edge_match=True)
        # On side 1, a board-0 run acts by its fixed trit and a board-1
        # run acts by its core. Enumerate only the latter.
        own=[i for i,s in enumerate(sides) if s==1]
        opts=[tuple((d,c) for d,c in j.options[1][trits[i]] if d<=run_cap)
              for i in own]
        if any(not o for o in opts):
            return best,dict(stats,complete=True,edge_match=True)
        # Exact number of affordable core tuples before visible-state
        # collisions. This is an upper bound even if enumeration is stopped.
        hist=Counter({0:1})
        for opt in opts:
            prices=Counter(d for d,c in opt)
            nxt=Counter()
            for d,n in hist.items():
                for e,m in prices.items():
                    if d+e<=budget:nxt[d+e]+=n*m
            hist=nxt
        fixed_prices=Counter(d for d,c in fixed)
        stats['priced_tuple_upper']=sum(n*m for d,n in hist.items()
                                        for e,m in fixed_prices.items() if d+e<=budget)
        suffix=[0]*(len(own)+1)
        for i in range(len(own)-1,-1,-1):suffix[i]=suffix[i+1]+opts[i][0][0]
        # Fixed trits before each board-1 core and after the last.
        before=UNIT;between=[]
        for s,t in zip(sides,trits):
            if s==0:before=mul(before,j.trit[0][t])
            else:between.append(before);before=UNIT
        tail=before
        start=action(j.initial[1],between[0])
        gaps=between[1:]+[tail]
        def visit(i,p,d,path):
            stats['free_nodes']+=1
            if stats['free_nodes']>node_cap:raise WorkLimit('free-node cap')
            if i==len(own):
                for e,other in fixed:
                    if d+e>budget:break
                    stats['products']+=1
                    if stats['products']>product_cap:raise WorkLimit('product cap')
                    seq=[];idx=[0,0];paths=(other,path);cp=bytes(range(24))
                    for s in sides:
                        c=paths[s][idx[s]];idx[s]+=1
                        seq.append(c);cp=mul(cp,j.corner[s][c])
                    corner=step(step(solved[:24],cp),rotations[frame][:24])
                    key=(p,corner) # side-1 palette in unframed coordinates
                    if key not in best or d+e<best[key][0]:
                        best[key]=(d+e,tuple(seq))
                return
            lim=budget-fixed[0][0]-d-suffix[i+1]
            for cost,c in opts[i]:
                if cost>lim:break
                q=action(action(p,j.core[1][c]),gaps[i])
                visit(i+1,q,d+cost,path+(c,))
        visit(0,start,0,())
    except WorkLimit as exc:
        return best,dict(stats,complete=False,edge_match=True,reason=str(exc))
    assert stats['products']==stats['priced_tuple_upper']
    return best,dict(stats,complete=True,edge_match=True)

def physical_state(j,target,frame,palette,corner):
    """Reconstruct a full framed state from a stripe output key."""
    from model import identity
    from global_checker_interleaved_fiber import inv
    y=bytearray(step(target,inv(rotations[frame])))
    y[:24]=step(corner,inv(rotations[frame][:24]))
    for i,c in zip(S[1],palette):y[i]=j.col[1][c]
    return step(bytes(y),rotations[frame])
