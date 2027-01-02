"""Upper bound for arbitrary heads, priced short triples and B tails."""
from collections import Counter
from pathlib import Path
from time import perf_counter
import json,struct,subprocess,tempfile
from global_checker_short_triple_inventory import ROOT,inputs,ball,A,B,S,check_encoding
from global_checker_cells import HIST,histogram
from model import moves,play,identity,step,allow,frames
from itertools import product
from collections import Counter
import argparse

N=1019744590233600000

def nonempty_ball(side,depth):
    b=ball(side,depth)
    # The identity has a two-turn nonempty representative. All other
    # entries already have shortest positive words.
    assert all(p!=identity for p in moves)
    m=side[0]
    assert play(identity,(m,m^8))==identity
    b[identity]=(m,m^8)
    return b

def native(frame,td,origins):
    td=Path(td)
    with (td/'input').open('wb') as f:
        f.write(frame)
        f.write(struct.pack('<I',len(origins)))
        for origin in origins:f.write(origin)
        for p in moves:f.write(p)
        for side in (A,B):
            b=nonempty_ball(side,5)
            f.write(struct.pack('<I',len(b)))
            for p,w in b.items():f.write(bytes([len(w)])+bytes(w)+p)
    subprocess.run(['c++','-O3','-std=c++17',
        str(ROOT/'global_checker_priced_prefix_capacity.cpp'),'-o',str(td/'exe')],
        check=True,timeout=30)
    run=subprocess.run([str(td/'exe'),str(td/'input')],capture_output=True,
        text=True,check=True,timeout=90)
    return {(int(h),int(t)):int(n) for h,t,n in
            (line.split() for line in run.stdout.splitlines())}

def shallow(frame,origins):
    # Independently enumerate literal 0/1/2-turn heads and triples
    # of price at most four, including nonempty identity actions.
    boards=[nonempty_ball(side,2) for side in (A,B)]
    triples=[]
    for s in (0,1):
        for a,wa in boards[s].items():
            for b,wb in boards[1-s].items():
                if len(wb)>2:continue
                for c,wc in boards[s].items():
                    t=len(wa)+len(wb)+len(wc)
                    if t>4:continue
                    triples.append((step(step(a,b),c),t))
    # Count by required palette, independently using permutation inverses.
    from collections import defaultdict
    need=defaultdict(Counter)
    for p,t in triples:
        q=bytes(frame[j] for j in S[0])
        inv=bytes(p.index(j) for j in range(60))
        # q is the target reading on S[0].
        pre=bytes(frame[inv[j]] for j in S[0])
        need[pre][t]+=1
    out={}
    for h in range(3):
        cnt=Counter()
        for origin in origins:
            for w in product(range(16),repeat=h):
                if any(not allow[16*a+b] for a,b in zip(w,w[1:])):continue
                x=play(origin,w)
                cnt.update(need.get(bytes(x[j] for j in S[0]),{}))
        for t in (3,4):out[h,t]=cnt[t]
    return out

def main(all_goals=False):
    start=perf_counter()
    frame,heads,sources=inputs()
    check_encoding(frame)
    desc={(7,0),(6,1),(3,2),(5,4)}
    assert all(bool(allow[16*a+b]) == (a%8!=b%8 and (a%8,b%8) not in desc)
               for a in range(16) for b in range(16))
    assert all(bytes(step(frame,moves[f+e])[j] for j in S[0]) ==
               bytes(frame[j] for j in S[0]) for f in B for e in (0,8))
    # Rebuild the B action-distance distribution independently of the
    # projected prefix dynamic program.
    assert list(map(sum,zip(*histogram(B))))==HIST
    assert [len(w) for w in heads]==[0]+[5]*14
    assert all(bytes(s[j] for j in S[0])==bytes(frame[j] for j in S[0])
               for s in sources)
    origins=frames if all_goals else [frame]
    assert all(Counter(s[j] for j in S[0])==Counter(frame[j] for j in S[0])
               for s in origins)
    assert len(origins)*16*14**14 < 2**64
    with tempfile.TemporaryDirectory(prefix='fto-priced-cap-') as td:
        counts=native(frame,td,origins)
    control=shallow(frame,origins)
    assert all(counts[k]==v for k,v in control.items())
    assert len(counts)==16*8
    # H[d] is the number of B actions at distance at most d.
    H=[sum(HIST[:min(d,11)+1]) for d in range(12)]
    assert H[-1]==933120
    rows={}
    for budget in (21,23):
        # 5 common access turns, plus the actual pinned source price.
        by_h=[]
        for h in range(16):
            cap=0
            charges=((0,1),) if all_goals else ((0,1),(5,14))
            for source_cost,mult in charges:
                for t in range(8):
                    d=budget-5-source_cost-h-t
                    if d>=0:cap+=mult*counts[h,t]*H[min(d,11)]
            by_h.append(cap)
        cumulative=[]
        for x in by_h:cumulative.append(x+(cumulative[-1] if cumulative else 0))
        rows[budget]=dict(exact_head_upper=by_h,cumulative_upper=cumulative,
            first_radius_not_vetoed=next((h for h,x in enumerate(cumulative) if x>=N),None))
    out=dict(slice_population=N,projected_palettes=369600,origin_count=len(origins),
        head_prices=list(range(16)),
        projected_tuple_counts={str(h):[counts[h,t] for t in range(8)] for h in range(16)},
        budgets=rows,shallow_independent_controls=len(control),
        seconds=round(perf_counter()-start,3),
        scope=('All 12 goal frames and arbitrary charged sources absorbed into the prefix. '
               if all_goals else 'Fixed 15 sources. ') +
              'Arbitrary prefix normalized by the physical '
              'opposite-face rule, board-action triple '
              'with shortest nonempty representative prices, including identities at cost two, '
              'middle <=2 and outer sum <=5, then B suffix. '
              'Upper counts tuples with multiplicity and ignores full-state collisions. '
              'No new solved states or unrestricted-route exclusion.')
    name='global-checker-all-goal-priced-prefix-capacity.json' if all_goals else 'global-checker-priced-prefix-capacity.json'
    (ROOT/'results'/name).write_text(json.dumps(out,indent=2)+'\n')
    for b,row in rows.items():
        print(b,'first unvetoed radius',row['first_radius_not_vetoed'],
              'maximum upper',row['cumulative_upper'][-1])
    print('seconds',out['seconds'])
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--all-goals',action='store_true')
    main(p.parse_args().all_goals)
