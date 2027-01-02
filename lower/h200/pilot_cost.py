"""Compare replayed pilot receipts per dollar across different GPU sizes.

Use an unresumed 24-shard sample with the same first four families on both
machines. Exclude index setup and the first body switch from the steady rate.
"""
import argparse
import json
from math import isfinite
from pathlib import Path
from model import play, require, solved
from run import check_receipt, encode, parse, read, receipt, sha


def measure(root,log):
    rows=[]
    first=None
    current=None
    for line in log.open():
        if line.startswith('start '):
            _,family,depth,_,_,stamp=line.split()
            require(current is None and depth=='22','wrong run')
            if first is None: first=float(stamp)
            current=root/f'axis{family}.22'
            plan=read(current/'plan.json')
            require(plan['depth']==22,'depth')
            start=play(solved,parse(plan['base']))
            parts={}
        elif line.startswith('{"shard"'):
            idx=json.loads(line)['shard']
            require(current and idx not in parts,'missing start or repeated shard')
            rec=read(receipt(current,idx))
            hits=check_receipt(plan,idx,rec,start)
            # Expansion counts differ across suffix filters. The exact
            # canonical witness and raw multiplicity must still agree.
            parts[idx]=[rec['begin'],rec['count'],hits]
        elif line.startswith('sampled '):
            _,i,d,k,_,covered,end=line.split()
            require(current and (i,d,k)==(family,'22','24') and len(parts)==24,
                    'incomplete pilot')
            digest=sha(encode([plan['base'],sorted(parts.items())]))
            rows.append([int(i),int(covered),digest])
            current=None
            if len(rows)==4:
                require(float(end)>first,'clock')
                return dict(jobs=rows,setup=first,seconds=float(end)-first)
    raise ValueError('need four fresh completed pilots')


def compare(baseline,actual,price):
    require(baseline['jobs']==actual['jobs'],'mismatched pilot outputs')
    require(isfinite(price) and price>0 and baseline['price']>0,'hourly rate')
    reference=baseline['price']*baseline['seconds']
    print('matched 96 shards, including exact supplied words')
    print('setup seconds',round(actual['setup'],3),'steady seconds',round(actual['seconds'],3))
    print('maximum seconds at cost parity',round(reference/price,3))
    print('steady cost relative to baseline',round(price*actual['seconds']/reference,3))
    print('Before storage, startup, billing minima and independent verification.')


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('root',type=Path)
    ap.add_argument('log',type=Path)
    ap.add_argument('price',type=float)
    ap.add_argument('reference',type=Path)
    ap.add_argument('--save',action='store_true')
    a=ap.parse_args()
    result=measure(a.root,a.log)
    if a.save:
        with a.reference.open('x') as f:
            json.dump(dict(result,price=a.price),f,indent=2)
            f.write('\n')
    compare(json.loads(a.reference.read_text()),result,a.price)
