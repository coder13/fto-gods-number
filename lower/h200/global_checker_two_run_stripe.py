"""Exact priced two-run endpoint union on a fixed edge/center stripe.

Each input head is a physical state with a charged word. The stripe fixes
the target edge and one center palette. Other centers and corners are free.
"""
from collections import Counter
from hashlib import sha256
from itertools import groupby
from pathlib import Path
from time import perf_counter
import gzip
import json

from global_checker_two_run_tail import Join, ZONES, BOARDS, inv, members
from global_checker_guard_slice_seeds import S
from model import group_actions, moves, play, step, undo
from extend23 import check

ROOT = Path(__file__).resolve().parent

def insert(out, state, cost, r1, r2):
    old = out.get(state)
    v = (cost,r1,r2)
    if old is None or v < old: out[state] = v

def stripe(join, x, y, selected, first, cap):
    """All endpoints in the stripe after exactly two alternating runs."""
    s,v = first,1-first
    e,f = join.ends[s],join.ends[v]
    edge = bytes(x[24:36].index(z) for z in y[24:36])
    pairs = join.pairs[s].get(edge,{})
    out = {}
    stats = Counter()
    for a,mask in pairs.items():
        da=join.minprice[s][a]
        if da>=cap: continue
        for b in members(mask & join.affordable[v][cap-da]):
            stats['edge_pairs']+=1
            if selected==v:
                zone=ZONES[v]
                src=bytes(x[i] for i in zone)
                wanted=step(y,inv(f.trit[b]))
                dst=bytes(wanted[i] for i in zone)
                active=join.preimages(s,dst).get(src,())
                for c in active:
                    r1=81*c+a
                    d1=e.depth[r1]
                    if not d1 or d1+join.minprice[v][b]>cap: continue
                    z=step(step(x,e.core[c]),e.trit[a])
                    for d in range(11520):
                        r2=81*d+b
                        d2=f.depth[r2]
                        if not d2 or d1+d2>cap: continue
                        w=step(step(z,f.core[d]),f.trit[b])
                        assert w[24:36]==y[24:36]
                        assert all(w[i]==y[i] for i in zone)
                        stats['priced_pairs']+=1
                        insert(out,w,d1+d2,r1,r2)
            else:
                zone=ZONES[s]
                z=step(x,e.trit[a])
                src=bytes(z[i] for i in zone)
                dst=bytes(y[i] for i in zone)
                active=join.preimages(v,dst).get(src,())
                for d in active:
                    r2=81*d+b
                    d2=f.depth[r2]
                    if not d2 or d2+join.minprice[s][a]>cap: continue
                    for c in range(11520):
                        r1=81*c+a
                        d1=e.depth[r1]
                        if not d1 or d1+d2>cap: continue
                        w=step(step(step(z,e.core[c]),f.core[d]),f.trit[b])
                        assert w[24:36]==y[24:36]
                        assert all(w[i]==y[i] for i in zone)
                        stats['priced_pairs']+=1
                        insert(out,w,d1+d2,r1,r2)
    return out,stats

def brute_stripe(join,x,y,selected,first,cap):
    left=join.brute_choices(first,cap)
    right=join.brute_choices(1-first,cap)
    zone=ZONES[selected]
    target=bytes(y[i] for i in zone)
    out={}
    for r,d,p in left:
        z=step(x,p)
        for t,c,q in right:
            if d+c>cap: continue
            w=step(z,q)
            if w[24:36]!=y[24:36] or bytes(w[i] for i in zone)!=target: continue
            insert(out,w,d+c,r,t)
    return out

def selected_lookup():
    data=json.loads((ROOT/'results/global-checker-guard-selected-slices.json').read_text())
    lookup={}
    group=group_actions()
    for row in data['rows']:
        side=row['side']
        for item in row['color_orbits']:
            d=dict(zip(S[side],bytes.fromhex(item['representative'])))
            for p,c in group:
                s=next(s for s in (0,1) if p[S[s][0]] in d)
                key=s,bytes(c[d[p[i]]] for i in S[s])
                lookup[key]=True
    return lookup

def main():
    start=perf_counter()
    join=Join()
    lookup=selected_lookup()
    setup=perf_counter()-start
    fixture=ROOT/'results/global-checker-two-run-tail-fixture.tsv'
    rows=[]
    receipts=[]
    for line in fixture.read_text().splitlines():
        label,_,state,word=line.split()
        y=bytes.fromhex(state)
        solution=[int(c,16) for c in word]
        goal=check(y,solution,21)
        gen=undo(solution)
        runs=[list(g) for _,g in groupby(gen,key=lambda m:int(m%8 in BOARDS[1]))]
        head=gen[:-len(runs[-2])-len(runs[-1])]
        cap=21-len(head)
        assert 2<=cap<=5
        selected=[s for s in (0,1) if (s,bytes(y[i] for i in S[s])) in lookup]
        assert len(selected)==1
        selected_board=1-selected[0]  # S is ordered B,A; ZONES is A,B.
        # Five equally charged heads, including the original. Changed heads
        # preserve the final head board and its boundary with the suffix.
        alternatives=[head]
        board=int(head[-1]%8 in BOARDS[1])
        alternatives += [head[:-1]+[m] for m in range(16)
                         if m%8 in BOARDS[board] and m!=head[-1]][:4]
        union={}
        counts=[]
        join_s=brute_s=0.0
        for hi,h in enumerate(alternatives):
            x=play(goal,h)
            local={}
            for first in (0,1):
                t=perf_counter()
                got,stats=stripe(join,x,y,selected_board,first,cap)
                join_s+=perf_counter()-t
                t=perf_counter()
                direct=brute_stripe(join,x,y,selected_board,first,cap)
                brute_s+=perf_counter()-t
                assert got==direct
                for w,(cost,r1,r2) in got.items():
                    old=local.get(w)
                    if old is None or cost<old[0]:local[w]=(cost,first,r1,r2)
            new=0
            for w,(cost,first,r1,r2) in local.items():
                if w not in union: new+=1
                old=union.get(w)
                if old is None or len(h)+cost<old[0]:
                    union[w]=(len(h)+cost,hi,first,r1,r2)
            counts.append(dict(head=hi,distinct=len(local),new=new,
                               cumulative=len(union)))
        assert y in union  # The frozen positive must survive the stripe mapping.
        # Keep the full union and its cheapest physical provenance.
        for w,(cost,hi,first,r1,r2) in sorted(union.items()):
            path=alternatives[hi]+join.ends[first].path(r1)+join.ends[1-first].path(r2)
            assert len(path)==cost<=21 and play(goal,path)==w
            check(w,undo(path),21)
            receipts.append('\t'.join((label,w.hex(),''.join(format(m,'x') for m in undo(path)))))
        rows.append(dict(label=label,selected_side=selected[0],head_turns=len(head),
                         tail_budget=cap,heads=counts,distinct=len(union),
                         join_seconds=join_s,brute_seconds=brute_s))
    outpath=ROOT/'results/global-checker-two-run-stripe.tsv.gz'
    with gzip.open(outpath,'wt') as f:
        f.write('\n'.join(receipts)+'\n')
    out=dict(fixture_sha256=sha256(fixture.read_bytes()).hexdigest(),
             setup_seconds=setup,total_seconds=perf_counter()-start,
             receipt_count=len(receipts),rows=rows,
             scope='Five frozen target stripes, five charged heads each, both '
                   'two-run orders. Exact full-state union within each stripe. '
                   'No claim of coverage beyond these stripes or against other '
                   'catalogues. Every endpoint replayed in the native model.')
    (ROOT/'results/global-checker-two-run-stripe.json').write_text(json.dumps(out,indent=2)+'\n')
    print([(r['label'],r['distinct']) for r in rows], 'seconds',round(out['total_seconds'],3))

if __name__=='__main__':main()
