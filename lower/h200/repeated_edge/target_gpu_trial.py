"""One explicitly authorized bounded RTX 4090 target trial. No substitutions."""
import argparse,base64,hashlib,json,os,signal,subprocess,sys,tarfile,time,fcntl
from datetime import datetime,timedelta,timezone
from decimal import Decimal
from pathlib import Path
HERE=Path(__file__).resolve().parent;sys.path.insert(0,str(HERE.parent))
from runpod_guard import Runpod,cleanup,timeout,validate
from runpod_target_upload import upload

PRICES={'NVIDIA GeForce RTX 4090':'0.89'}
DIGEST='a694bb5e3289c05497b8a609c58e2e8b9898f5fdb0d626aff6f2851c65bdefef'
IMAGE='runpod/pytorch:1.0.2-cu1281-torch280-ubuntu2404'
ALLOWED={'search.cu','run.py','tasks.bin','manifest.json'}

def save(p,obj):
    tmp=p.with_suffix('.tmp');tmp.write_text(json.dumps(obj,indent=2)+'\n');tmp.replace(p)
def reserve(root,name,gpu,rate):
    root.mkdir(parents=True,exist_ok=True)
    with (root/'budget.lock').open('a') as f:
        fcntl.flock(f,fcntl.LOCK_EX);p=root/'budget.json'
        d=json.loads(p.read_text()) if p.exists() else {'limit_usd':'0.30','reservations':[]}
        assert not any(x['gpu']==gpu for x in d['reservations']),'duplicate class'
        amount=(Decimal(rate)+Decimal('0.05'))*Decimal('0.25')
        total=sum((Decimal(x['reserved_usd']) for x in d['reservations']),Decimal(0))
        assert total+amount<=Decimal('0.30')
        d['reservations'].append(dict(name=name,gpu=gpu,reserved_usd=str(amount)))
        save(p,d)
        return str(total+amount)

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('gpu',choices=PRICES)
    p.add_argument('archive',type=Path);p.add_argument('root',type=Path);a=p.parse_args()
    assert hashlib.sha256(a.archive.read_bytes()).hexdigest()==DIGEST
    with tarfile.open(a.archive,'r:xz') as tar:
        members=tar.getmembers()
        assert {m.name for m in members}==ALLOWED and all(m.isfile() for m in members)
    import secrets
    name='fto-trial-'+secrets.token_hex(8);rate=PRICES[a.gpu]
    dest=a.root/name;dest.mkdir(parents=True,exist_ok=False);receipt=dest/'receipt.json'
    start=time.monotonic();now=datetime.now(timezone.utc)
    stop=now+timedelta(seconds=90);cut=now+timedelta(seconds=75)
    info=dict(name=name,gpu=a.gpu,rate=rate,created=now.isoformat(),stopAt=stop.isoformat(),
              watchdog=cut.isoformat(),payload_sha256=DIGEST)
    save(receipt,info);signal.signal(signal.SIGALRM,timeout)
    call=Runpod();pod=None;watch=None;attempted=False
    def log(*args):print(round(time.monotonic()-start,2),*args,flush=True)
    def pods():
        q=call('list-pods',{'includeClusterPods':True})
        assert not q['pagination']['hasNextPage'] and q['pagination']['nextCursor'] is None
        return q['pods']
    def remote(script,*args):
        z=call('exec-pod',{'id':pod,'body':{'command':['python3','-B','-c',script,*map(str,args)]}})
        if z['exitCode'] or z['timedOut'] or z['truncated']:raise RuntimeError('remote execution')
        return z['stdout'].strip()
    def shell(script):
        z=call('exec-pod',{'id':pod,'body':{'command':['bash','-c',script]}})
        if z['exitCode'] or z['timedOut'] or z['truncated']:raise RuntimeError('remote shell')
        return z['stdout'].strip()
    try:
        if any(x['status']!='EXITED' for x in pods()):raise RuntimeError('active pod exists')
        r=call('get-gpu-type',{'id':a.gpu,'include':['AVAILABILITY'],'product':['POD'],
                               'cloud':'SECURE','minCudaVersion':'12.8'})
        g=r.get('gpu',r);sites=[v['id'] for v in g.get('dataCenters',[]) if v['availability']!='NONE']
        if g['id']!=a.gpu or not g['secure'] or g['availability']=='NONE' or Decimal(str(g['price']['secure']))!=Decimal(rate):
            raise RuntimeError('stock or price changed')
        info['reserved_total_usd']=reserve(a.root,name,a.gpu,rate);save(receipt,info)
        body=dict(name=name,cloud='SECURE',gpu=dict(id=a.gpu,count=1,minCudaVersion='12.8'),
            image=IMAGE,disk=20,ports=[],startSsh=False,startJupyter=False,
            stopAt=stop.isoformat().replace('+00:00','Z'),restarts=dict(policy='NEVER',terminateOnExit=True),
            args=json.dumps(dict(entrypoint=['/bin/bash','-c'],cmd=['sleep 90'])))
        if sites:body['dataCenterIds']=sites
        attempted=True
        obj=call('create-pod',{'Idempotency-Key':name,'body':body});obj=obj.get('pod',obj)
        validate(obj['id'],name)
        if obj['name']!=name:raise RuntimeError('identity mismatch')
        pod=obj['id'];info['id']=pod;save(receipt,info)
        log('created',pod,a.gpu,'rate',rate,'stopAt',stop.isoformat())
        with (dest/'watchdog.log').open('w') as w:
            watch=subprocess.Popen([sys.executable,str(HERE.parent/'runpod_guard.py'),pod,name,
                        str(cut.timestamp()),'--delete-at-cutoff'],start_new_session=True,
                        stdin=subprocess.DEVNULL,stdout=w,stderr=subprocess.STDOUT)
        while time.monotonic()-start<35:
            try:
                q=call('get-pod',{'id':pod});q=q.get('pod',q)
                if (q['id'],q['name'])!=(pod,name):raise ValueError('identity')
                if q['status']=='RUNNING':
                    actual=shell('nvidia-smi --query-gpu=name --format=csv,noheader && nvcc --version | tail -1')
                    if a.gpu.removeprefix('NVIDIA ').replace('GeForce ','') not in actual.replace('GeForce ',''):
                        raise RuntimeError('unexpected GPU')
                    info['device']=actual;save(receipt,info);break
            except (RuntimeError,TimeoutError,EOFError):pass
            time.sleep(2)
        else:raise TimeoutError('boot')
        log('ready',info['device'])
        assert upload(call,pod,a.archive,524288)==DIGEST
        info['upload_s']=time.monotonic()-start;save(receipt,info);log('uploaded')
        work='/tmp/fto-target-'+DIGEST[:16]
        cmd=f"set -e; mkdir {work}; tar -xJf /tmp/fto-upload-{DIGEST} -C {work}; cd {work}; nohup bash -c 'timeout 45 python3 -B run.py; echo $? > /tmp/fto-target-rc' </dev/null >/tmp/fto-target-log 2>&1 & echo launched"
        log(shell(cmd))
        while time.monotonic()-start<65:
            time.sleep(3)
            state=remote("import pathlib; p=pathlib.Path('/tmp/fto-target-rc'); print(p.read_text().strip() if p.exists() else 'running')")
            if state!='running':break
        else:raise TimeoutError('search')
        if state!='0':
            log('remote error',shell('tail -c 1800 /tmp/fto-target-log'));raise RuntimeError('remote failed')
        report=json.loads(remote("import pathlib; print(pathlib.Path('/tmp/fto-target-report.json').read_text())"))
        info['report']=report;info['benchmark_rc']=0
        save(receipt,info);log('oracle matched',report)

    finally:
        if pod is None and attempted:
            matches=[x for x in pods() if x.get('name')==name]
            if len(matches)>1:raise RuntimeError('ambiguous creation')
            if matches:pod=matches[0]['id'];info['id']=pod
        if pod:
            ok=cleanup(call,pod,name);info['deleted_verified']=ok
            info['elapsed_s']=time.monotonic()-start;save(receipt,info);log('verified absent',ok,pod)
            if ok and watch:watch.terminate();watch.wait(timeout=5)
            if not ok:raise RuntimeError('cleanup unconfirmed; watchdog retained')
        elif attempted:
            info['creation_absent_verified']=True;save(receipt,info)
        call.close()
if __name__=='__main__':main()
