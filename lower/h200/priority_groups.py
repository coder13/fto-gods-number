"""Group the selected families for target-23 searches.

Prior capped misses are priority signals only. They establish no lower bound.
"""
import argparse
from collections import Counter
import csv
import gzip
import json
from pathlib import Path

HERE=Path(__file__).resolve().parent
RESULTS=HERE/'results'
GROUPS=('A','symmetry12','B','C','D','E')


def group(row,order):
    misses=int(row['miss25_left'])
    fixed=int(row['fixed_left'])
    if misses>=5:
        return 'A'
    if order>=12:
        return 'symmetry12'
    if misses>=2:
        return 'B'
    if misses==1:
        return 'C'
    return 'D' if fixed else 'E'


def pending(extra=()):
    with gzip.open(RESULTS/'pilot24/catalogue.gz','rt') as f:
        orders={i:int(s.split()[1]) for i,s in enumerate(f,31)}
    done={int(s.split()[0]) for s in
          (RESULTS/'pilot24/index-at-handoff.tsv').read_text().splitlines()[1:]}
    done.update(int(s.split()[0]) for s in
                (RESULTS/'runpod-a40/completed.tsv').read_text().splitlines()[1:])
    done.update(extra)
    with (RESULTS/'pilot24/queue.tsv').open() as f:
        rows=list(csv.DictReader(f,delimiter='\t'))
    ranked=[]
    for row in rows:
        i=int(row['family'])
        if i not in done:
            ranked.append((i,group(row,orders[i]),int(row['miss25_left']),
                           int(row['fixed_left']),orders[i]))
    ranked.sort(key=lambda x:(GROUPS.index(x[1]),-x[2],-x[3],-x[4],x[0]))
    return done,ranked


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--verified',type=int,nargs='*',default=[],
                    help='additional independently audited families')
    ap.add_argument('--exclude',type=Path,help='JSON list already staged elsewhere')
    ap.add_argument('--output',type=Path,help='write pending family IDs as JSON')
    ap.add_argument('--limit',type=int)
    a=ap.parse_args()
    done,rows=pending(a.verified)
    print('verified',len(done),'pending',len(rows),
          'groups',dict(Counter(r[1] for r in rows)))
    if a.exclude:
        excluded=set(json.loads(a.exclude.read_text()))
        rows=[r for r in rows if r[0] not in excluded]
    if a.limit is not None:
        rows=rows[:a.limit]
    if a.output:
        a.output.write_text(json.dumps([r[0] for r in rows])+'\n')
