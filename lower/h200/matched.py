"""Compare identical forward shards under two memory configurations."""
import json,sys,statistics
from pathlib import Path
from run import read
from model import require

def timings(log):
    times={}
    for line in log.open():
        if line.startswith('{"shard"'):
            v=json.loads(line)
            times.setdefault(v['shard'],v['elapsed'])
    return times

def compare(a,b,log1,log2,start,stop):
    p,q=[read(d/'plan.json') for d in (a,b)]
    for k in ('base','depth','split','shards','pair','orbit'):
        require(p[k]==q[k],k)
    total=unique=0
    for j in range(start,stop):
        x,y=[read(d/f'{j:07d}.json') for d in (a,b)]
        require(x['begin']==y['begin'] and x['count']==y['count'] and x['hits'].keys()==y['hits'].keys(),'different outcomes')
        total+=x['count']
        unique+=len(x['hits'])
    print(stop-start,'matched shards',total,'hits',unique,'corner-shard pairs')
    elapsed=[]
    for p,log in zip((p,q),(log1,log2)):
        t=timings(log)
        vals=[t[j]-t[j-1] for j in range(start+1,stop)]
        require(min(vals)>0,'non-sequential timings')
        elapsed.append(sum(vals))
        print('radius',p['radius'],'batch',p['batch'],'seconds',sum(vals),'median',statistics.median(vals))
    print('speed ratio excluding first shard',elapsed[0]/elapsed[1])

if __name__=='__main__':
    compare(*map(Path,sys.argv[1:5]),*map(int,sys.argv[5:]))
