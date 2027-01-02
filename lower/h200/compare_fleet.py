"""Check overlapping receipts and timing differences for a single body."""
import json,sys
from pathlib import Path
from run import read
from model import require

def times(path,key):
    t={}
    prev=None
    for line in path.read_text().splitlines():
        if line.startswith('start '):
            row=line.split()
            prev=float(row[-1]) if tuple(row[1:3])==key else None
        elif prev is not None and line.startswith('{"shard"'):
            rec=json.loads(line)
            t[rec['shard']]=rec['elapsed']-prev
            prev=rec['elapsed']
    return t

def compare(a,b,x,y):
    p,q=read(a/'plan.json'),read(b/'plan.json')
    require(a.name==b.name,'family')
    for k in ('base','depth','radius','split','shards','pair','orbit','batch'):
        require(p[k]==q[k],k)
    key=tuple(a.name[4:].split('.'))
    t,u=times(x,key),times(y,key)
    both=sorted(t.keys()&u.keys())
    require(both,'no overlap')
    n=h=0
    for i in both:
        r,s=[read(path/f'{i:07d}.json') for path in (a,b)]
        r.pop('plan')
        s.pop('plan')
        require(r==s,f'mismatch in {i}')
        n+=r['count']
        h+=len(r['hits'])
    print(a.name,len(both),'matched shards',n,'hits',h,'corner-shard pairs')
    print('including all measured intervals',*[round(sum(v[i] for i in both),3) for v in (t,u)])

if __name__=='__main__': compare(*map(Path,sys.argv[1:]))
