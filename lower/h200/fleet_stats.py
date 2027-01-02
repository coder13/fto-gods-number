"""Time normalized by forward depth-six rows per split-four prefix."""
import json,sys,statistics
from pathlib import Path

def samples(path):
    prev=None
    for line in path.open():
        if line.startswith(('start ','audited ','suffix filters')):
            prev=None
        if not line.startswith('{"shard"'): continue
        row=json.loads(line)
        t=row['elapsed']
        if prev is not None and t>prev and len(row['expanded'])>=7:
            yield row['shard'],row['expanded'][6],t-prev,row['hits']
        prev=t

def summary(rows):
    a=list(rows)
    if not a: return
    print(len(a),'intervals, median seconds per million',round(statistics.median(t*1e6/n for _,n,t,_ in a),6),
          'aggregate',round(sum(t for _,_,t,_ in a)*1e6/sum(n for _,n,_,_ in a),6))

if __name__=='__main__':
    for p in sys.argv[1:]:
        print(p)
        summary(samples(Path(p)))
