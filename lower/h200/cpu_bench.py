"""Offline two-thread race against recorded opening results. No GPU or network.

By default use the first eight completed families with a one-position progress line.
Run both arms in fresh temporary trees. The clock is approximate. We compare
opening counts only, never claim rental savings or an exclusion.
"""
import argparse
import json
import os
from pathlib import Path
import shlex
import subprocess
import sys
from tempfile import TemporaryDirectory
from collections import Counter

from model import require
from run import read,receipt,sha
from target_stage import build
from target_bootstrap import prepare
from target_ledger import catalogue_bases,collect


def sample(log,skip=0,count=8):
    require(skip>=0 and count>0,'sample range')
    starts={}
    rates={}
    counts={}
    for line in log.splitlines():
        a=line.split()
        if not a or a[0]!='progress': continue
        i,n,left,t=int(a[1]),int(a[3]),11520-int(a[5]),float(a[6])
        if left==1:
            starts.setdefault(i,(n,t))
        if not left and i in starts:
            first,clock=starts[i]
            require(first<n and clock<t and i not in counts,'invalid progress')
            rates[i]=first,(t-clock)/(n-first)
            counts[i]=n
            if len(counts)==skip+count: break
    require(len(counts)==skip+count,'insufficient completed one-position tails')
    selected=list(counts)[skip:]
    return {i:counts[i] for i in selected},{i:rates[i] for i in selected}


def requested(log):
    orders={}
    for line in log.splitlines():
        if line.startswith('start '):
            i=int(line.split()[1])
            require(i not in orders,'duplicate start')
            orders[i]=[]
        elif line.startswith('{'):
            orders[i].append(json.loads(line)['shard'])
    return orders


def feed():
    # The worker controls the order. Return only the requested GPU record.
    # Receipts retain total multiplicity, not its distribution across hits.
    from time import sleep
    snapshot=Path(os.environ['FTO_REPLAY_SNAPSHOT'])
    seconds=float(os.environ['FTO_REPLAY_PAUSE'])
    jobs=iter(map(int,Path('families.txt').read_text().split()))
    rates=json.loads(Path('rates.json').read_text())
    for cmd in sys.stdin:
        if cmd.startswith('orbit '):
            i=next(jobs)
            first,rate=rates[str(i)]
            folder=snapshot/f'data/search/axis{i}.23'
            n=0
            print('ready',cmd[6:].strip(),flush=True)
            continue
        idx=int(cmd)
        n+=1
        if n>first and (n-first-1)*rate<seconds:
            sleep(rate)
        obj=read(receipt(folder,idx))
        require(idx==obj['shard'],'wrong shard')
        print('begin',idx,*obj['begin'])
        extra=obj['count']-len(obj['hits'])
        for key,(frame,word) in obj['hits'].items():
            print('merged',frame,word,extra+1,key)
            extra=0
        print('done',idx,obj['count'],*obj['expanded'],flush=True)


def run(args,root,archive,digest,counts,rates,enabled):
    stage=root/('race' if enabled else 'control')
    prepare(archive,digest,stage)
    # Remove any imported scheduling history from this disposable copy only.
    # The two arms must request the same order up to the earlier stop.
    history=stage/'data/pilot/ordering.json'
    if history.exists(): history.rename(stage/'unused-history.json')
    (stage/'rates.json').write_text(json.dumps(rates))
    command=shlex.join([sys.executable,'-B',str(Path(__file__).resolve()),'--feed'])
    (stage/'data/bin/engine').write_text('#!/bin/sh\nexec '+command+'\n')
    env={k:v for k,v in os.environ.items() if not k.startswith('FTO_CPU_')}
    env.update(FTO_REPLAY_SNAPSHOT=str(args.snapshot.resolve()),
               FTO_REPLAY_PAUSE=str(args.ms/1000+2 if enabled else 0))
    if enabled:
        env.update(FTO_CPU_HELPER=str(args.binary.resolve()),FTO_CPU_TABLES=str(args.tables.resolve()),
                   FTO_CPU_THREADS='2',FTO_CPU_MS=str(args.ms))
    try:
        subprocess.run(['bash','lower/h200/runpod_resume_target.sh'],check=True,cwd=stage,env=env)
    except subprocess.CalledProcessError:
        for name in ['search.log','audit.log']:
            if (stage/name).is_file(): print((stage/name).read_text()[-1200:],file=sys.stderr)
        raise
    audit=(stage/'audit.log').read_text().splitlines()
    verified=Counter(int(s.split()[1]) for s in audit if s.startswith('audited '))
    require(verified==Counter(counts.keys()),'missing or duplicate audit')
    stops={}
    log=(stage/'search.log').read_text()
    require('CPU assistance disabled' not in log,'helper failed')
    for s in log.splitlines():
        if s.startswith('supplied '):
            i,k=map(int,s.split()[1:4:2])
            require(i not in stops,'duplicate family')
            stops[i]=k
    require(stops.keys()==counts.keys(),'incomplete replay')
    order=requested(log)
    require(order.keys()==counts.keys(),'incomplete request log')
    if enabled:
        control=requested((root/'control/search.log').read_text())
    for i,n in stops.items():
        require(len(order[i])==len(set(order[i]))==n,'repeated or missing opening')
        if enabled:
            require(order[i]==control[i][:n],'different opening order')
        folder=stage/f'data/search/axis{i}.23'
        require(len(list(folder.glob('[0-9]*.json')))==n,'opening count mismatch')
        if not enabled:
            require(n==counts[i],'control differs from recorded stopping point')
            continue
        baseline=root/f'control/data/search/axis{i}.23'
        require(n<=counts[i] and (n==counts[i] or (folder/'assist.json').is_file()),
                'early stop without CPU evidence')
        for f in folder.glob('[0-9]*.json'):
            require(f.read_bytes()==(baseline/f.name).read_bytes(),'changed GPU receipt')
        pilot=stage/'data/pilot'
        extra=pilot/f'axis{i}.tsv'
        _,row=collect(i,catalogue_bases()[i],stage/'data/search',pilot,
                      extra if extra.exists() else None)
        print('verified',i,'rows',row[3],'control',counts[i],'race',n,flush=True)
    return sum(stops.values())


def main():
    ap=argparse.ArgumentParser(description=__doc__)
    for name in ('snapshot','seeds','binary','tables'):
        ap.add_argument('--'+name,type=Path,required=True)
    ap.add_argument('--ms',type=int,default=30000)
    ap.add_argument('--skip',type=int,default=0)
    ap.add_argument('--count',type=int,default=8)
    args=ap.parse_args()
    require(__debug__ and args.ms>0,'configuration')
    counts,rates=sample((args.snapshot/'search.log').read_text(),args.skip,args.count)
    with TemporaryDirectory() as tmp:
        root=Path(tmp)
        archive=root/'bench.tgz'
        build(list(counts),[args.seeds],None,archive,use_queue=False)
        digest=sha(archive.read_bytes())
        before,after=(run(args,root,archive,digest,counts,rates,x) for x in (False,True))
        print('openings',before,after,'difference',before-after)


if __name__=='__main__':
    if sys.argv[1:2]==['--feed']: feed()
    else: main()
