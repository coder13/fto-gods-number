"""Bounded three-run stripe join over long charged heads."""
from itertools import groupby, product
from functools import lru_cache
from math import prod
from collections import Counter
from pathlib import Path
from time import perf_counter
import gzip
import json

from global_checker_two_run_tail import Join, BOARDS, ZONES, inv, mul, members
from global_checker_two_run_stripe import stripe, selected_lookup
from global_checker_guard_slice_seeds import S
from model import play, step, undo
from extend23 import check

ROOT=Path(__file__).resolve().parent

def put(out,w,value):
    old=out.get(w)
    if old is None or value<old:out[w]=value

def three(join,x,y,selected,first,cap):
    s=first
    e=join.ends[s]
    edge=bytes(x[24:36].index(z) for z in y[24:36])
    out={}
    ntrits=nfirst=0
    for a,p in enumerate(join.edge[s]):
        # The last two trits are recovered from the remaining edge.
        need=mul(inv(p),edge)
        if need not in join.pairs[1-s]:continue
        ntrits+=1
        for c,d in enumerate(e.depth[a::81]):
            if not 0<d<=cap-2:continue
            nfirst+=1
            r=81*c+a
            z=step(step(x,e.core[c]),e.trit[a])
            tail,_=stripe(join,z,y,selected,1-s,cap-d)
            for w,(cost,r2,r3) in tail.items():
                put(out,w,(d+cost,r,r2,r3))
    return out,dict(edge_first_trits=ntrits,first_actions=nfirst)

class PriceGate:
    """Upper bound for this target edge and selected center palette."""
    def __init__(self, join):
        self.join=join
        self.prices=[[Counter(d for d in e.depth[t::81] if d)
                      for t in range(81)] for e in join.ends]

    @lru_cache(maxsize=256)
    def stabilizer(self, board, palette):
        return sum(bytes(palette[i] for i in p)==palette
                   for p in self.join.center_inv[board])

    def upper(self,x,y,selected,first,cap):
        j=self.join
        boards=(first,1-first,first)
        active=[i for i,b in enumerate(boards) if b!=selected]
        last=active[-1]
        edge=bytes(x[24:36].index(z) for z in y[24:36])
        total=triples=0
        for a,p in enumerate(j.edge[first]):
            pairs=j.pairs[1-first].get(mul(inv(p),edge),{})
            for b,mask in pairs.items():
                for c in members(mask):
                    ts=(a,b,c)
                    if sum(j.minprice[s][t] for s,t in zip(boards,ts))>cap:
                        continue
                    triples+=1
                    wanted=y
                    for i in range(2,last,-1):
                        wanted=step(wanted,inv(j.ends[boards[i]].trit[ts[i]]))
                    palette=bytes(wanted[i] for i in ZONES[selected])
                    stab=self.stabilizer(boards[last],palette)
                    assert 1<=stab<=18
                    choices=[[(d,n) for d,n in self.prices[s][t].items()
                              if d<=cap] for s,t in zip(boards,ts)]
                    for profile in product(*choices):
                        if sum(d for d,n in profile)>cap:continue
                        ns=[n for d,n in profile]
                        raw=prod(ns)
                        # Fix all other actions. Each active core must
                        # transport the required selected center palette.
                        bounds=[raw//ns[i]*min(ns[i],stab if i==last else 18)
                                for i in active]
                        total+=min(bounds)
        return total,triples

def direct(join,x,y,selected,first,cap):
    from global_checker_two_run_tail import ZONES
    boards=(first,1-first,first)
    choices=[join.brute_choices(s,cap-1) for s in boards]
    zone=ZONES[selected]
    wanted=bytes(y[i] for i in zone)
    out={}
    for r,d,p in choices[0]:
        if d>cap-2:continue
        z=step(x,p)
        for t,e,q in choices[1]:
            if d+e>cap-1:continue
            zz=step(z,q)
            for u,f,v in choices[2]:
                if d+e+f>cap:continue
                w=step(zz,v)
                if w[24:36]==y[24:36] and bytes(w[i] for i in zone)==wanted:
                    put(out,w,(d+e+f,r,t,u))
    return out

def main():
    start=perf_counter()
    join=Join()
    lookup=selected_lookup()
    gate=PriceGate(join)
    setup=perf_counter()-start
    fixture=ROOT/'results/global-checker-two-run-tail-fixture.tsv'
    with gzip.open(ROOT/'results/global-checker-two-run-stripe.tsv.gz','rt') as f:
        old={(a,bytes.fromhex(b)) for a,b,_ in (l.split() for l in f)}
    rows=[]; receipts=[]; prefix_gates=[]
    for line in fixture.read_text().splitlines():
        label,_,state,word=line.split()
        y=bytes.fromhex(state)
        sol=[int(c,16) for c in word]
        goal=check(y,sol,21)
        gen=undo(sol)
        runs=[list(g) for _,g in groupby(gen,key=lambda m:int(m%8 in BOARDS[1]))]
        head=gen[:-sum(map(len,runs[-3:]))]
        cap=21-len(head)
        assert 3<=cap<=6
        selected=[s for s in (0,1) if (s,bytes(y[i] for i in S[s])) in lookup]
        assert len(selected)==1
        board=1-selected[0]
        # A staged eleven-turn prefix control. Only the priced upper is
        # evaluated for the longer tails, with no full expansion.
        prefix=gen[:11]
        xx=play(goal,prefix)
        for total in (21,23):
            for first in (0,1):
                upper,triples=gate.upper(xx,y,board,first,total-len(prefix))
                prefix_gates.append(dict(label=label,head_turns=len(prefix),
                    total_budget=total,first_board=first,priced_upper=upper,
                    affordable_edge_triples=triples))
        x=play(goal,head)
        union={}
        stats=[]
        js=bs=gs=0.0
        for first in (0,1):
            t=perf_counter()
            got,stat=three(join,x,y,board,first,cap)
            js+=perf_counter()-t
            t=perf_counter()
            brute=direct(join,x,y,board,first,cap)
            bs+=perf_counter()-t
            assert got==brute
            t=perf_counter()
            upper,triples=gate.upper(x,y,board,first,cap)
            gs+=perf_counter()-t
            assert len(got)<=upper
            stats.append(dict(**stat,priced_upper=upper,affordable_edge_triples=triples))
            for w,(cost,r1,r2,r3) in got.items():
                value=(cost,first,r1,r2,r3)
                if w not in union or value<union[w]:union[w]=value
        assert y in union
        for w,(cost,first,r1,r2,r3) in sorted(union.items()):
            path=head+join.ends[first].path(r1)+join.ends[1-first].path(r2)+join.ends[first].path(r3)
            assert len(path)==len(head)+cost<=21 and play(goal,path)==w
            check(w,undo(path),21)
            receipts.append('\t'.join((label,w.hex(),''.join(format(m,'x') for m in undo(path)))))
        rows.append(dict(label=label,head_turns=len(head),tail_budget=cap,
                         distinct=len(union),beyond_two_run_fixture=sum((label,w) not in old for w in union),
                         orders=stats,join_seconds=js,brute_seconds=bs,gate_seconds=gs))
    with gzip.open(ROOT/'results/global-checker-three-run-stripe.tsv.gz','wt') as f:
        f.write('\n'.join(receipts)+'\n')
    out=dict(setup_seconds=setup,total_seconds=perf_counter()-start,
             fixture_sha256=__import__('hashlib').sha256(fixture.read_bytes()).hexdigest(),
             rows=rows,prefix_gates=prefix_gates,receipt_count=len(receipts),
             scope='Five frozen long heads, exactly three alternating tail runs, '
                   'both orders, total cost at most 21. Full-state union; '
                   'comparison to two-run fixture is literal within label.')
    (ROOT/'results/global-checker-three-run-stripe.json').write_text(json.dumps(out,indent=2)+'\n')
    print([(r['label'],r['distinct'],r['beyond_two_run_fixture']) for r in rows],
          'seconds',round(out['total_seconds'],3))

if __name__=='__main__':main()
