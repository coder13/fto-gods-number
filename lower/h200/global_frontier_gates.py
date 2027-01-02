"""Necessary volume, never positive coverage. All numbers are integers."""
from pathlib import Path
from itertools import accumulate
from hashlib import sha256
import json

ROOT = Path(__file__).resolve().parent/'results'
PAIRS = 15400**2
UNIT = 48*239500800*11520
ALL = PAIRS*UNIT
HARD = 4*UNIT


def require(test,msg):
    if not test:
        raise ValueError(msg)


def read(name):
    data = (ROOT/f'global-frontier-{name}.tsv').read_bytes()
    return [tuple(map(int,row.split())) for row in data.splitlines()], sha256(data).hexdigest()


def report():
    # 4 choices of first axis then 3, 4 single turns or 4 double
    # turns on that axis. A double uses each opposite face once.
    normal = [1,16,208]
    for _ in range(3,24):
        normal.append(12*(normal[-1]+normal[-2]))
    ball = list(accumulate(normal))
    volumes,vhash = read('gates')
    middle,mhash = read('middle')
    probes,phash = read('probe')
    distinct,dhash = read('distinct')
    checks,chash = read('recount')
    require(len(distinct)==len(middle) and
            all(x==y and 0<r<=s for (x,m,s,h),(y,r) in zip(middle,distinct)),
            'independent prefix catalogue')
    opt = {}
    for lo,hi,b,h,home,rare,n,x,y,k,z,t in volumes:
        require(b==sum((ball[d] if d==lo else normal[d])*ball[23-d]
                       for d in range(lo,hi+1)), 'path normalization')
        require(b>=x>=ALL and h>=t>=HARD and n>=1 and k>=1,'thresholds')
        require(11<=lo<=hi<=16 and (lo<=13 or rare==0),'home budget')
        opt[f'{lo}-{hi}'] = dict(min_groups_overall=n,min_groups_for_four=k,
                                 rare_volume_at_global_cut=y,home_ceiling=home,
                                 home_ceiling_for_four=rare)
    require(len(opt)==8 and len(middle)==len(set(r[0] for r in middle))==256,'inventory')
    scores = [(ball[12]+(PAIRS//4)*r)*m*s for _,m,s,r in middle]
    require(scores==sorted(scores,reverse=True),'priority')
    # The first 256 are the largest raw mixed scores over the complete
    # orbit list. An unselected orbit cannot improve after deduplication.
    top = max((ball[12]+(PAIRS//4)*r)*m*s
              for (_,m,_,r),(_,s) in zip(middle,distinct))
    limit = max(top,scores[-1])
    universal = dict(continuations=ball[12],min_distinct_prefixes=(ALL+ball[12]-1)//ball[12],
                     highest_measured_mixed_score=top,unmeasured_mixed_cap=scores[-1],
                     required_mixed=2*ALL,min_intermediate_orbits=(2*ALL+limit-1)//limit)
    stats = {}
    for n,b,h,weak,depth,local,blocked,loss in probes:
        if n:
            rows = middle[:n]
            seeds = sum(m*s for _,m,s,r in rows)
            require(b==seeds*ball[12] and h==sum(m*s*r for _,m,s,r in rows),
                    'selected totals')
        else:
            seeds = 1
            require(b==ball[23],'full control')
        require(0<=blocked<=PAIRS and (local<UNIT)==(blocked>0) and
                0<=loss<=blocked*UNIT and b+loss>=ALL,'deficit')
        stats[str(n) if n else 'unrestricted'] = dict(
            normal_prefixes=seeds,normal_pairs_or_paths=b,four_paths=h,
            weakest_pair_rank=weak,distance=depth,minimum_paths=local,
            insufficient_pairs=blocked,unreachable_by_strategy_at_least=loss)
    require(len(stats)==3,'missing controls')
    revised = {}
    for n,b,h,weak,depth,local,blocked,loss in checks:
        rows = list(zip(middle[:n],distinct[:n]))
        seeds = sum(m*r for (_,m,_,_),(_,r) in rows)
        raw = stats[str(n)]['normal_prefixes']
        require(b==seeds*ball[12] and h==sum(m*r*t for (_,m,_,t),(_,r) in rows),
                'distinct horizon')
        require(0<=blocked<=PAIRS and (local<UNIT)==(blocked>0) and
                0<=loss<=blocked*UNIT and b+loss>=ALL,'recount deficit')
        revised[str(n)] = dict(distinct_prefixes=seeds,removed=raw-seeds,
                               max_positions=b,four_paths=h,weakest_pair_rank=weak,
                               distance=depth,minimum_paths=local,
                               insufficient_pairs=blocked,unreachable_by_strategy_at_least=loss)
    require(set(revised)=={'64','256'},'distinct checks')
    return dict(sha256=dict(gates=vhash,middle=mhash,probe=phash,distinct=dhash,recount=chash),
                all_positions=ALL,required_per_pair=UNIT,required_for_four=HARD,
                optimistic_necessary_counts=opt,controls=stats,after_deduplication=revised,
                necessary_for_any_11_12_selection=universal)


if __name__=='__main__':
    print(json.dumps(report(),indent=2))
