"""Estimate depth-23 search time from a single uninterrupted Bespin run."""
from pathlib import Path
import argparse
import json
from statistics import median
from model import require
from prefix23 import checked, words
from run import bounds, preceding, read, ways


def forecast(folder,log):
    p=read(folder/'plan.json')
    require(p['pair'] and p['radius']==10 and p['depth'] in (22,23),'expected compact run')
    rows=[]
    for line in log.read_text().splitlines():
        if line.startswith('{"shard":'):
            rows.append(json.loads(line))
    require(len(rows)>=25 and len({r['shard'] for r in rows})==len(rows),'need 25 unique shards')
    costs=[]
    for prev,r in zip(rows,rows[1:]):
        dt=r['elapsed']-prev['elapsed']
        require(dt>0,'restart detected')
        a,b,_=bounds(p,r['shard'])
        extra=p['depth']-p['radius']-p['split']
        probes=preceding(p,b,extra)-preceding(p,a,extra)
        costs.append((dt,probes))
    rate=sum(n for t,n in costs)/sum(t for t,n in costs)
    overhead=max(0,rows[0]['elapsed']-median(t for t,n in costs))
    keep=checked(p['base'],4)
    tails=list(words(2))
    def work(d):
        return sum(ways(tails[i%len(tails)][-1],d-4) for i in keep)
    local,large=work(13),work(12)
    print('timed shards',len(costs),'startup estimate seconds',round(overhead,2))
    print('steady seconds',round(sum(t for t,n in costs),2),'first probes',sum(n for t,n in costs))
    print('million probes/s including descendants',round(rate/1e6,3))
    print('compact probes',local,'hours',round((overhead+local/rate)/3600,2))
    print('H200 probes',large,'assuming 30 minutes total fixed costs')
    for factor in [0.5,1,2,4,8,12.38]:
        print('relative throughput',factor,'total minutes',round(30+large/rate/factor/60,1))
    print('min M/s for campaign gate after 30 minutes with 25% reserve',
          round(1.25*large/(12600-1800)/1e6,2))


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder',type=Path)
    parser.add_argument('log',type=Path)
    a=parser.parse_args()
    forecast(a.folder,a.log)
