"""Offline checks. Compare supplied sets only. No exclusion inference."""
from collections import defaultdict
import json
from pathlib import Path
import re
import tarfile
from campaign import schedule
from random import Random
from model import close_corners, require
from pair_walk_order import *
from target_ledger import catalogue_bases


def brute():
    x = play(solved,[1,10,7,8,4])
    for last in (-1,4,15):
        for d in (1,2,3):
            total = 0
            for w in words(d):
                if last!=-1 and not allow[last*16+w[0]]:
                    continue
                y = play(x,w)
                total += sum(sum(y[i]==f[i] for i in range(24,36))*
                             sum(y[i]==f[i] for i in range(36,60)) for f in frames)
            require(score(x,last,d)==total/ways(last,d),'marginal recurrence')


def replay(path):
    groups = defaultdict(dict)
    bases = catalogue_bases()
    with tarfile.open(path) as f:
        for entry in f:
            m = re.search(r'axis(\d+)\.(22|23)/(\d+)\.json$',entry.name)
            if not m: continue
            i,d,j = map(int,m.groups())
            groups[i,d][j] = json.load(f.extractfile(entry))['body']['hits'].keys()
    for (i,d),records in sorted(groups.items()):
        if len(records)<50: continue
        base = bases[i]
        by_key = {}
        for key in set().union(*records.values()):
            if key not in by_key:
                for v in close_corners(base,[key]):
                    by_key[v] = key
        data = {j:{by_key[v] for v in vs} for j,vs in records.items()}
        ids = sorted(records)
        normal = [ids[k] for k in schedule(len(ids))]
        priority = ranked(base,d,normal)
        require(sorted(priority)==ids,'lost opening')
        num_orbits = len(set(by_key.values()))
        def cost(order):
            covered = set()
            work = 0
            result = []
            goals = [0.90,0.99,1.0]
            for k,j in enumerate(order,1):
                covered.update(data[j])
                work += ways(TAILS[j%len(TAILS)][-1],7)
                while goals and len(covered)>=goals[0]*num_orbits:
                    result.append((k,work))
                    goals.pop(0)
                if not goals: break
            return result
        a,b = cost(normal),cost(priority)
        rng = Random(987+i)
        random_work = [cost(rng.sample(ids,len(ids))) for _ in range(32)]
        baseline = [sum(r[k][1] for r in random_work)/len(random_work) for k in range(3)]
        print(i,d,len(ids),len(by_key),[(x,y,round(n/m,3),round(n/r,3)) for (x,m),(y,n),r in zip(a,b,baseline)],flush=True)
        yield d,b,baseline


if __name__=='__main__':
    brute()
    for name in ('target-prefix-1176-1157','batch1-search'):
        rows=list(replay(Path(__file__).parent/"results/runpod-a40"/(name+".tar.gz")))
        for depth in (22,23):
            pairs=[(b,t) for d,b,t in rows if d==depth]
            if pairs: print(name,depth,[round(sum(b[k][1] for b,t in pairs)/sum(t[k] for b,t in pairs),3) for k in range(3)])
