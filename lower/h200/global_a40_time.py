"""Summarize six primary A40 logs. Count only audited, timed family completions."""
from pathlib import Path
import argparse
from collections import Counter
import json
import statistics

from model import require


def read(folder):
    audit={}
    for line in (folder/'audit.log').read_text().splitlines():
        s=line.split()
        require(s[0]=='audited' and s[2:6]==['verified','11520','distinct','positions,'],'audit')
        audit[int(s[1])]=True
    records=[]
    active=None
    setup=None
    for line in (folder/'search.log').read_text().splitlines():
        s=line.split()
        if s[0]=='start':
            require(active is None and s[2]=='23' and s[4]=='elapsed','start')
            active,n,t=int(s[1]),int(s[3]),float(s[5])
            if setup is None:setup=t
            last=None
        elif s[0]=='progress':
            require(int(s[1])==active and s[2]=='23' and int(s[4])==n,'progress')
            last=int(s[3]),int(s[5]),float(s[6])
        elif s[0]=='supplied':
            require(active==int(s[1]) and s[2]=='23' and int(s[4])==n,'supplied')
            require(last and last[:2]==(int(s[3]),11520) and last[2]>=t,'final timestamp')
            if active in audit:
                records.append((active,round(last[2]-t,6),last[0],n))
            active=None
    return setup,records


def summary(rows):
    elapsed=sorted(t for i,t,a,n in rows)
    n=len(rows)
    return dict(families=n,mean_s=round(statistics.mean(elapsed),3),
                median_s=round(statistics.median(elapsed),3),
                p90_s=round(elapsed[(9*n-1)//10],3),max_s=elapsed[-1],
                families_per_search_hour=round(3600*n/sum(elapsed),3),
                median_openings=statistics.median(a for _,_,a,b in rows),
                median_available=statistics.median(b for _,_,a,b in rows))


def report(root):
    rows=[]
    workers={}
    for worker in ['runpod-next','runpod-parallel1',*[f'runpod-six/worker{i}' for i in range(3,7)]]:
        setup,data=read(root/worker/'snapshot')
        workers[worker]=dict(first_start_s=round(setup,3),**summary(data))
        rows.extend(data)
    ids=Counter(r[0] for r in rows)
    return dict(workers=workers,total=summary(rows),distinct=len(ids),
                repeated=[i for i,n in ids.items() if n>1])


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('outputs',type=Path)
    print(json.dumps(report(p.parse_args().outputs),indent=2))
