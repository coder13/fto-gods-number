"""Exact priced center join for a specified trit sequence and goal frame.

The work caps are operational. A capped result is explicitly incomplete.
"""
from collections import Counter,defaultdict
from functools import cached_property
from global_checker_adaptive_stripe import action
from global_checker_five_run_join import Transport
from global_checker_guard_slice_seeds import S
from global_checker_interleaved_fiber import inv,mul,proj
from global_checker_route import A,B,End
from model import solved,rotations,step,play,undo
from extend23 import check,rename

ED=tuple(range(24,36))
UNIT=bytes(range(12))

class WorkLimit(Exception):
    pass

class Join:
    def __init__(self):
        self.ends=(End(A),End(B))
        self.col=tuple(sorted({solved[i] for i in sites}) for sites in S)
        self.core=tuple(tuple(proj(p,S[s]) for p in e.core)
                        for s,e in enumerate(self.ends))
        self.trit=tuple(tuple(proj(p,S[1-s]) for p in e.trit)
                        for s,e in enumerate(self.ends))
        self.ec=tuple(tuple(proj(p,ED) for p in e.trit) for e in self.ends)
        self.corner=tuple(tuple(p[:24] for p in e.core) for e in self.ends)
        for s,e in enumerate(self.ends):
            assert all(proj(p,S[s])==UNIT for p in e.trit)
            assert all(proj(p,S[1-s])==UNIT and proj(p,ED)==UNIT for p in e.core)
            assert all(p[:24]==bytes(range(24)) for p in e.trit)
        self.options=[]
        for e in self.ends:
            by=[[] for _ in range(81)]
            for c in range(11520):
                for t in range(81):
                    d=e.depth[81*c+t]
                    if d:by[t].append((d,c))
            self.options.append(tuple(tuple(sorted(v)) for v in by))
        self.initial=tuple(self.encode(solved,s) for s in range(2))

    @cached_property
    def tr(self):
        # Only the independent one-sided transporter implementation needs this.
        return tuple(Transport(e,S[s]) for s,e in enumerate(self.ends))

    def encode(self,state,s):
        return bytes(self.col[s].index(state[i]) for i in S[s])

    def side_rows(self,side,sides,trits,goal,budget,run_cap,stats,work_cap):
        """All (price, core indices) satisfying this center palette."""
        own=[j for j,s in enumerate(sides) if s==side]
        if not own:raise ValueError('both boards must occur')
        # On this palette own trits and opposite cores act trivially.
        before=UNIT
        between=[]
        for j,s in enumerate(sides):
            if s!=side:before=mul(before,self.trit[s][trits[j]])
            else:
                between.append(before)
                before=UNIT
        tail=before
        start=action(self.initial[side],between[0])
        # Between entries are fixed opposite trits after the previous core.
        gaps=between[1:]
        goal=action(goal,inv(tail))
        tr=self.tr[side];cores=self.core[side]
        ts=[trits[j] for j in own]
        opts=[tuple((d,c) for d,c in self.options[side][t]
                    if d<=run_cap) for t in ts]
        if any(not v for v in opts):return []
        mins=[v[0][0] for v in opts]
        remaining=[0]*(len(mins)+1)
        for i in range(len(mins)-1,-1,-1):remaining[i]=remaining[i+1]+mins[i]
        out=[]
        def visit(i,x,cost,path):
            stats['prefix_nodes']+=1
            if stats['prefix_nodes']>work_cap:raise WorkLimit('prefix cap')
            if i==len(ts)-1:
                # All transporters, including stabilizer ties, are retained.
                ox,tx=tr.which[x];oy,ty=tr.which[goal]
                if ox!=oy:return
                for h in tr.stab[ox]:
                    c=tr.index[mul(mul(inv(tx),h),ty)]
                    d=self.ends[side].depth[81*c+ts[i]]
                    if 0<d<=run_cap and cost+d<=budget:
                        out.append((cost+d,path+(c,)))
                        stats['center_rows']+=1
                        if stats['center_rows']>work_cap:raise WorkLimit('row cap')
                return
            lim=budget-cost-remaining[i+1]
            for d,c in opts[i]:
                if d>lim:break
                y=action(action(x,cores[c]),gaps[i])
                visit(i+1,y,cost+d,path+(c,))
        if remaining[0]<=budget:visit(0,start,0,())
        return sorted(out)

    def side_rows_mitm(self,side,sides,trits,goal,budget,run_cap,stats,work_cap):
        """Meet on the center palette; enumerate both halves with exact prices."""
        own=[j for j,s in enumerate(sides) if s==side]
        before=UNIT;between=[]
        for j,s in enumerate(sides):
            if s!=side:before=mul(before,self.trit[s][trits[j]])
            else:between.append(before);before=UNIT
        tail=before
        start=action(self.initial[side],between[0])
        gaps=between[1:]
        goal=action(goal,inv(tail))
        ts=[trits[j] for j in own]
        opts=[tuple((d,c) for d,c in self.options[side][t] if d<=run_cap)
              for t in ts]
        if any(not x for x in opts):return []
        mins=[v[0][0] for v in opts]
        if sum(mins)>budget:return []
        split=len(ts)//2
        suffix=defaultdict(list)
        cores=self.core[side]
        ci=tuple(inv(p) for p in cores)
        gi=tuple(inv(p) for p in gaps)
        def tick():
            stats['half_nodes']+=1
            if stats['half_nodes']>work_cap:raise WorkLimit('half-node cap')
        def reverse(i,x,d,path):
            tick()
            if i<split:
                suffix[x].append((d,path))
                return
            lim=budget-d-sum(mins[:i])
            for cost,c in opts[i]:
                if cost>lim:break
                y=action(x,ci[c])
                if i>split:y=action(y,gi[i-1])
                reverse(i-1,y,d+cost,(c,)+path)
        reverse(len(ts)-1,goal,0,())
        for row in suffix.values():row.sort()
        out=[]
        def forward(i,x,d,path):
            tick()
            if i==split:
                for e,q in suffix.get(x,()):
                    if d+e>budget:break
                    out.append((d+e,path+q))
                    stats['center_rows']+=1
                    if stats['center_rows']>work_cap:raise WorkLimit('row cap')
                return
            lim=budget-d-sum(mins[i+1:])
            for cost,c in opts[i]:
                if cost>lim:break
                y=action(action(x,cores[c]),gaps[i])
                forward(i+1,y,d+cost,path+(c,))
        forward(0,start,0,())
        return sorted(out)

    def solve(self,target,sides,trits,frame,budget=23,run_cap=11,work_cap=100000,cache=None):
        if len(sides)!=len(trits) or not sides or set(sides)!={0,1}:
            raise ValueError('invalid run specification')
        if any(a==b for a,b in zip(sides,sides[1:])):
            raise ValueError('runs must alternate')
        y=step(target,inv(rotations[frame]))
        edge=UNIT
        for s,t in zip(sides,trits):edge=mul(edge,self.ec[s][t])
        want=bytes(i-24 for i in y[24:36])
        stats=Counter();best={}
        if edge!=want:return best,dict(stats,complete=True,edge_match=False)
        try:
            rows=[]
            for s in range(2):
                goal=self.encode(y,s)
                key=(s,tuple(sides),tuple(trits),goal,budget,run_cap)
                if cache is not None and key in cache:
                    stats['side_cache_hits']+=1
                    rows.append(cache[key])
                else:
                    row=self.side_rows_mitm(s,sides,trits,goal,budget,run_cap,
                                            stats,work_cap)
                    # Only complete side enumerations are cached.
                    if cache is not None:cache[key]=row
                    rows.append(row)
            for d,a in rows[0]:
                for e,b in rows[1]:
                    if d+e>budget:break
                    stats['products']+=1
                    if stats['products']>work_cap:raise WorkLimit('product cap')
                    ix=[0,0];seq=[];cp=bytes(range(24))
                    for s,t in zip(sides,trits):
                        c=(a,b)[s][ix[s]];ix[s]+=1
                        seq.append(c)
                        cp=mul(cp,self.corner[s][c])
                    corner=step(step(solved[:24],cp),rotations[frame][:24])
                    if corner not in best or d+e<best[corner][0]:
                        best[corner]=(d+e,tuple(seq))
        except WorkLimit as exc:
            return best,dict(stats,complete=False,edge_match=True,reason=str(exc))
        return best,dict(stats,complete=True,edge_match=True)

    def witness(self,sides,trits,cores,frame):
        word=[]
        for s,t,c in zip(sides,trits,cores):
            word+=self.ends[s].path(81*c+t)
        return word
