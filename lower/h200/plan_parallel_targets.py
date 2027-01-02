"""Partition pending families while preserving prefixes of two live queues."""
import argparse
import json
from pathlib import Path
import math

from priority_groups import pending


def plan(live, workers):
    if len(live)!=2 or workers<3:
        raise ValueError('expected two live queues and at least three workers')
    done, rows=pending()
    todo={r[0] for r in rows}
    size=math.ceil(len(todo)/workers)
    prefixes=[]
    boundaries=[]
    reserved=set()
    for jobs in live:
        if len(jobs)!=len(set(jobs)) or reserved.intersection(jobs):
            raise ValueError('overlapping live queues')
        active=[i for i in jobs if i in todo]
        if len(active)<size:
            raise ValueError('live queue too short')
        last=active[size-1]
        prefix=jobs[:jobs.index(last)+1]
        prefixes.append(prefix)
        boundaries.append(last)
        reserved.update(prefix)
    rest=[r[0] for r in rows if r[0] not in reserved]
    queues=[rest[j::workers-2] for j in range(workers-2)]
    flat=[i for q in queues for i in q]
    if len(flat)!=len(set(flat)) or set(flat)!=(todo-reserved):
        raise ValueError('invalid partition')
    return dict(boundaries=boundaries, live_prefixes=prefixes, new_queues=queues,
                pending=len(todo), target_per_worker=size)


def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('live',nargs=2,type=Path)
    ap.add_argument('--workers',type=int,default=6)
    ap.add_argument('--out',type=Path,required=True)
    a=ap.parse_args()
    result=plan([json.loads(p.read_text()) for p in a.live],a.workers)
    a.out.mkdir(parents=True,exist_ok=False)
    (a.out/'plan.json').write_text(json.dumps(result,indent=2)+'\n')
    for j,queue in enumerate(result['new_queues'],3):
        (a.out/f'worker{j}.json').write_text(json.dumps(queue)+'\n')
    print('boundaries',result['boundaries'],'new sizes',
          list(map(len,result['new_queues'])),'pending',result['pending'])


if __name__=='__main__':
    main()
