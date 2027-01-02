"""Estimate time to unique coverage with an overlapping relief queue.

The original worker is left running. This estimates coverage time, not
pod shutdown or billing time. No estimate certifies an unresolved case.
"""
import argparse
from collections import defaultdict
import json
from pathlib import Path
import re

from priority_groups import GROUPS, pending
from target_eta import classify, durations


def audited(snap):
    return {int(m[1]) for line in (snap/'audit.log').read_text().splitlines()
            if (m:=re.match(r'audited (\d+) verified 11520',line))}


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--plan',type=Path,required=True)
    p.add_argument('--relief-jobs',type=Path,required=True)
    p.add_argument('--extra',nargs=2,action='append',default=[],metavar=('MANIFEST','SNAPSHOT'))
    p.add_argument('relief',type=Path)
    p.add_argument('snapshots',type=Path,nargs=6)
    a=p.parse_args()
    plan=json.loads(a.plan.read_text())
    queues=plan['live_prefixes']+plan['new_queues']
    relief=json.loads(a.relief_jobs.read_text())
    if len(set(relief))!=len(relief) or not set(relief)<=set(queues[0]):
        p.error('relief must be a unique subset of worker 1')
    extras=[(json.loads(Path(j).read_text()),Path(s)) for j,s in a.extra]
    if any(len(set(q))!=len(q) or not set(q)<=set(queues[0]) for q,_ in extras):
        p.error('extra relief must be a unique subset of worker 1')
    snaps=[*a.snapshots,a.relief,*(s for _,s in extras)]
    seen=[audited(s) for s in snaps]
    done,_=pending()
    done.update(set().union(*seen))
    groups=classify()
    samples={}
    for snap in snaps:
        for i,seconds in durations(snap/'search.log').items():
            if i in groups and seconds>0:
                samples.setdefault(i,seconds)
    by=defaultdict(list)
    for i,seconds in samples.items():
        by[groups[i]].append(seconds)
    rates={g:(sum(by[g])+2650)/(len(by[g])+10) for g in GROUPS}
    def finish(queue,already):
        elapsed=0
        out={}
        for i in queue:
            if i not in already:
                elapsed+=rates[groups[i]]
                out[i]=elapsed
        return out
    times=[finish(q,seen[j]) for j,q in enumerate(queues)]
    times.append(finish(relief,seen[6]))
    for j,(q,_) in enumerate(extras,7):
        times.append(finish(q,seen[j]))
    remaining=set(sum(queues,[]))-done
    completion={i:min(t.get(i,float('inf')) for t in times) for i in remaining}
    print('unique selected families remaining',len(remaining))
    print('relief audited',len(seen[6]&set(relief)),'/',len(relief))
    print('conditional time to unique coverage',round(max(completion.values(),default=0)/3600,2),'hours')
    for j,(q,_) in enumerate(extras,7):
        print('extra relief audited',len(seen[j]&set(q)),'/',len(q))
    print('Original worker continues duplicates; billing continues until pods stop.')
    print('Excludes transfer, downtime and unresolved hard cases.')


if __name__=='__main__':
    main()
