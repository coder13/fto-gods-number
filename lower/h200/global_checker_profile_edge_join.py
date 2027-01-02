"""Bounded target-first eight-run profile preflight, not an exhaustive solve."""
from collections import Counter
from pathlib import Path
from time import monotonic
import json
import sys
import subprocess
import tempfile

from global_checker_guard_slice_seeds import ROOT
from global_checker_interleaved_fiber import inv, proj, mul
from global_checker_multirun_join import Join
from model import solved, frames, rotations, play, step

PROFILE=(3,2,3,2,3,2,3,3)
SIDES=(0,1)*4
BASE=ROOT/'center-fibers-audit/boundary-b'


def main():
    start=monotonic()
    full="--full-one" in sys.argv
    # Inverse core permutations are immutable across all candidate schedules.
    # Cache them to avoid rebuilding 11,520 inverses in each center join.
    from functools import lru_cache
    import global_checker_multirun_join as join_module
    join_module.inv=lru_cache(maxsize=32768)(join_module.inv)
    j=Join()
    # The profile's run prices are at most three. Drop other core choices
    # once, rather than rescanning all 11,520 cores for every schedule.
    j.options=tuple(tuple(tuple((d,c) for d,c in opts if d<=3)
                          for opts in side) for side in j.options)
    prices=[[min(e.depth[81*c+t] for c in range(11520)) for t in range(81)]
            for e in j.ends]
    assert all(Counter(v)=={0:1,1:8,2:24,3:32,4:16} for v in prices)
    edges=[[proj(p,tuple(range(24,36))) for p in e.trit] for e in j.ends]
    # Plant a full physical route with these exact minimum trit prices.
    plant=tuple(next(t for t,d in enumerate(prices[s]) if d==p)
                for s,p in zip(SIDES,PROFILE))
    cores=tuple(next(c for c in range(11520) if j.ends[s].depth[81*c+t]==p)
                for s,t,p in zip(SIDES,plant,PROFILE))
    word=j.witness(SIDES,plant,cores,0)
    planted=play(solved,word)
    assert len(word)==sum(PROFILE)==21
    targets=[('planted',planted,0)]
    for name in (('B04',) if full else ('B04','B0d')):
        v=json.loads((BASE/f'live-witness-{name}.json').read_text())['witness']
        state=bytes.fromhex(v['state']);f=v['frame']
        assert play(state,[int(x,16) for x in v['solution']])==frames[f]
        targets.append((name,state,f))
    data=''
    for s,p in zip(SIDES,PROFILE):
        ts=[t for t,d in enumerate(prices[s]) if d==p]
        data+=str(len(ts))+'\n'
        for t in ts:data+=' '.join(map(str,(t,*edges[s][t])))+'\n'
    data+=str(len(targets))+'\n'
    for _,state,f in targets:
        y=step(state,inv(rotations[f]))
        data+=' '.join(str(v-24) for v in y[24:36])+'\n'
    with tempfile.TemporaryDirectory(prefix='fto-profile-edge-') as td:
        exe=str(Path(td)/'join')
        subprocess.run(['c++','-O3','-std=c++17',str(ROOT/'global_checker_profile_edge_join.cpp'),
                        '-o',exe],check=True,timeout=30)
        raw=subprocess.run([exe],input=data,text=True,capture_output=True,check=True,
                           timeout=30).stdout
        # Independently enumerate a 2^8 edge subproblem to check composition,
        # indexing and multiplicity of the meet-in-the-middle count.
        from itertools import product
        small=''
        choices=[]
        for side,price in zip(SIDES,PROFILE):
            ts=[t for t,d in enumerate(prices[side]) if d==price][:2]
            choices.append(ts)
            small+=str(len(ts))+'\n'
            for t in ts:small+=' '.join(map(str,(t,*edges[side][t])))+'\n'
        want=bytes(v-24 for v in planted[24:36])
        small+='1\n'+' '.join(map(str,want))+'\n'
        brute=0
        for ts in product(*choices):
            p=bytes(range(12))
            for side,t in zip(SIDES,ts):p=mul(p,edges[side][t])
            brute+=p==want
        smallout=subprocess.run([exe],input=small,text=True,capture_output=True,
                                check=True,timeout=10).stdout
        smallcount=int(next(v.split()[2] for v in smallout.splitlines()
                            if v.startswith('count ')))
        assert smallcount==brute and brute>0
    schedules={i:[] for i in range(len(targets))};counts={}
    for line in raw.splitlines():
        kind,idx,value=line.split();idx=int(idx);value=int(value)
        if kind=='count':counts[idx]=value
        else:
            ts=tuple((value>>(7*k))&127 for k in range(8))
            assert all(t<81 and prices[s][t]==p for s,t,p in zip(SIDES,ts,PROFILE))
            schedules[idx].append(ts)
    assert counts[0]>0
    # A forced control tests full physical reconstruction even if the first
    # four edge matches do not include the planted schedule.
    schedules[0]=[plant]+[x for x in schedules[0] if x!=plant][:3]
    results=[]
    total_nodes=0
    receipts=[]
    for i,(name,state,f) in enumerate(targets):
        checks=[]
        corners={}
        duplicates=0
        candidates=schedules[i] if full and i else schedules[i][:4]
        if full and i:assert len(candidates)==counts[i] and len(set(candidates))==len(candidates)
        for ts in candidates:
            if full and i and (total_nodes>=1000000 or monotonic()-start>=30):
                break
            best,stats=j.solve(state,SIDES,ts,f,budget=21,run_cap=3,work_cap=20000)
            total_nodes+=stats.get('half_nodes',0)+stats.get('center_rows',0)+stats.get('products',0)
            if full and i:
                for corner,(price,cores) in best.items():
                    if corner in corners:
                        duplicates+=1
                    if corner not in corners or price<corners[corner][0]:
                        corners[corner]=(price,ts,cores)
            hit=best.get(state[:24])
            if hit:
                cost,cs=hit
                w=j.witness(SIDES,ts,cs,f)
                assert len(w)==cost<=21
                assert step(play(solved,w),rotations[f])==state
                from extend23 import check, rename
                from model import undo
                check(state,rename(rotations[f],undo(w)),21)
            checks.append(dict(trits=ts,hit=bool(hit),cost=hit[0] if hit else None,
                               solution=''.join(format(m,'x') for m in rename(rotations[f],undo(w))) if hit else None,
                               stats=stats))
        if full and i:
            from extend23 import check, rename
            from model import undo, corner_tree, identity
            legal_corners={step(c+identity[24:],rotations[f])[:24] for c in corner_tree()}
            assert len(legal_corners)==11520 and corners.keys()<=legal_corners
            for corner,(price,ts,cores) in sorted(corners.items()):
                w=j.witness(SIDES,ts,cores,f)
                assert len(w)==price<=21
                x=corner+state[24:]
                assert step(play(solved,w),rotations[f])==x
                sol=rename(rotations[f],undo(w))
                check(x,sol,21)
                receipts.append(dict(state=x.hex(),solution=''.join(format(m,'x') for m in sol),
                                     trits=ts,cores=cores,price=price))
            results.append(dict(target=name,edge_schedules=counts[i],tested=len(checks),
                complete=len(checks)==counts[i] and all(c['stats']['complete'] for c in checks),
                hits=[c for c in checks if c['hit']],
                corner_population=11520,distinct_corners=len(corners),
                repeated_corner_offers=duplicates,dual_replays=len(corners),
                censored=sum(not c['stats']['complete'] for c in checks),
                half_nodes=sum(c['stats'].get('half_nodes',0) for c in checks),
                center_rows=sum(c['stats'].get('center_rows',0) for c in checks),
                products=sum(c['stats'].get('products',0) for c in checks)))
        else:
            results.append(dict(target=name,edge_schedules=counts[i],checks=checks))
    assert results[0]['checks'][0]['hit']
    out=dict(profile=PROFILE,head_minimum=18,edge_control=dict(tuples=256,matches=brute),targets=results,receipts=receipts,
             seconds=round(monotonic()-start,3),
             scope='One exact trit-minimum price profile, fixed frames. Edge schedules '
                   'counted exactly; at most four schedules per target checked. '
                   'Work-capped joins do not exclude other schedules or routes.')
    filename='global-checker-profile-edge-exhaust.json' if full else 'global-checker-profile-edge-join.json'
    (ROOT/'results'/filename).write_text(json.dumps(out,indent=2)+'\n')
    print(json.dumps(out,indent=2))


if __name__=='__main__':main()
