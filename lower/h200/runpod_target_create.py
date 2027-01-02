"""Reserve the budget and create one time-limited A40 target-search pod."""
import argparse
from datetime import datetime, timedelta, timezone
import fcntl
import json
from pathlib import Path
import secrets
import signal

from runpod_budget import LEDGER, reserve, total
from runpod_guard import Runpod, timeout, validate


def reservation(name,hours):
    lock=LEDGER.with_suffix('.lock')
    with lock.open('a') as f:
        fcntl.flock(f,fcntl.LOCK_EX)
        data=json.loads(LEDGER.read_text())
        reserve(data,name,str(hours),'0.60')
        tmp=LEDGER.with_suffix('.tmp')
        tmp.write_text(json.dumps(data,indent=2)+'\n')
        tmp.replace(LEDGER)
        return str(total(data))


def create(hours,receipt):
    if not 1<=hours<=24 or receipt.exists():
        raise ValueError('invalid duration or existing receipt')
    name='fto-trial-'+secrets.token_hex(8)
    call=Runpod()
    try:
        gpu=call('get-gpu-type',{'id':'NVIDIA A40','include':['AVAILABILITY'],
                               'product':['POD'],'cloud':'SECURE'})
        a=gpu.get('gpu',gpu)
        if (a['availability']=='NONE' or a['memory']<48 or
                a['price']['secure']>0.59):
            raise ValueError('A40 unavailable at the approved rate')
        centers=[x['id'] for x in a['dataCenters'] if x['availability']!='NONE']
        if not centers:
            raise ValueError('no available data centre')
        now=datetime.now(timezone.utc)
        stop=(now+timedelta(hours=hours)).isoformat(timespec='seconds').replace('+00:00','Z')
        reserved=reservation(name,hours)
        # A receipt is written before the request so a lost acknowledgement
        # can be reconciled by name without creating a duplicate rental.
        data=dict(name=name,stop=stop,hours=hours,reserved=reserved)
        with receipt.open('x') as f:
            json.dump(data,f,indent=2)
            f.write('\n')
            f.flush()
        body={'name':name,'cloud':'SECURE','gpu':{'id':a['id'],'count':1,
              'minCudaVersion':'12.8'},'dataCenterIds':centers,
              'image':'runpod/pytorch:1.0.2-cu1281-torch280-ubuntu2404',
              'disk':20,'ports':[],'startSsh':False,'startJupyter':False,
              'stopAt':stop,'restarts':{'policy':'NEVER','terminateOnExit':True},
              'args':json.dumps({'entrypoint':['/bin/bash','-c'],
                                 'cmd':[f'sleep {hours*3600}']})}
        result=call('create-pod',{'Idempotency-Key':name,'body':body})
        pod=result.get('pod',result)
        validate(pod['id'],name)
        if pod['name']!=name:
            raise ValueError('unexpected pod identity')
        data['id']=pod['id']
        tmp=receipt.with_suffix('.tmp')
        tmp.write_text(json.dumps(data,indent=2)+'\n')
        tmp.replace(receipt)
        print(json.dumps(data),flush=True)
    finally:
        call.close()


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--hours',type=int,default=24)
    ap.add_argument('--receipt',type=Path,required=True)
    a=ap.parse_args()
    signal.signal(signal.SIGALRM,timeout)
    create(a.hours,a.receipt)
