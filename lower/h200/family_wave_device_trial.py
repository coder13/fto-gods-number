"""One disposable Secure A40 trial. Only run under a fresh approval."""
from datetime import datetime, timedelta, timezone
from hashlib import sha256
from pathlib import Path
import argparse
import json
import secrets
import signal
import time

from runpod_guard import Runpod, cleanup, timeout, validate
from runpod_target_create import reservation
from runpod_target_upload import upload

IMAGE='runpod/pytorch:1.0.2-cu1281-torch280-ubuntu2404'


def trial(directory,digest,pipeline=False):
    signal.signal(signal.SIGALRM,timeout)
    p=directory/'payload.tar.xz'
    if sha256(p.read_bytes()).hexdigest()!=digest:
        raise ValueError('payload changed')
    receipt=directory/'trial.json'
    name='fto-trial-'+secrets.token_hex(8)
    call=Runpod()
    def pods():
        page=call('list-pods',{'includeClusterPods':True})
        if page['pagination']['hasNextPage']:
            raise ValueError('cannot see whole inventory')
        return page['pods']
    try:
        if any(x['status']!='EXITED' for x in pods()):
            raise RuntimeError('another active rental')
        gpu=call('get-gpu-type',{'id':'NVIDIA A40','include':['AVAILABILITY'],
                                 'product':['POD'],'cloud':'SECURE'})
        g=gpu.get('gpu',gpu)
        sites=[z['id'] for z in g['dataCenters'] if z['availability']!='NONE']
        if not sites or g['availability']=='NONE' or g['price']['secure']>0.59 or g['memory']<48:
            raise RuntimeError('no A40 at the approved rate')
        start=time.monotonic()
        now=datetime.now(timezone.utc)
        limit=900 if pipeline else 1800
        runner='family_wave_pipe_bench.py' if pipeline else 'family_wave_device_bench.py'
        stop=(now+timedelta(seconds=limit-20)).isoformat(timespec='seconds').replace('+00:00','Z')
        info=dict(name=name,stop=stop,price=g['price']['secure'],created=now.isoformat(),payload=digest)
        with receipt.open('x') as f:
            info['reserved']=reservation(name,limit/3600)
            json.dump(info,f)
        body=dict(name=name,cloud='SECURE',gpu=dict(id=g['id'],count=1,minCudaVersion='12.8'),
                  dataCenterIds=sites,image=IMAGE,disk=20,ports=[],startSsh=False,startJupyter=False,
                  stopAt=stop,restarts=dict(policy='NEVER',terminateOnExit=True),
                  args=json.dumps(dict(entrypoint=['/bin/bash','-c'],cmd=[f'sleep {limit-120}'])))
        pod=None
        def log(*args):
            print(round(time.monotonic()-start,2),*args,flush=True)
        def timed(tool,args):
            if time.monotonic()-start>=limit-300:
                raise TimeoutError('cleanup reserve')
            return call(tool,args)
        def remote(cmd):
            r=timed('exec-pod',dict(id=pod,body=dict(command=['bash','-c',cmd])))
            if r['exitCode'] or r['timedOut'] or r['truncated']:
                raise RuntimeError(str(r.get('stderr',''))[:400])
            return r['stdout']
        try:
            result=timed('create-pod',{'Idempotency-Key':name,'body':body})
            obj=result.get('pod',result)
            if obj['name']!=name:raise ValueError('identity')
            pod=obj['id']
            validate(pod,name)
            info['id']=pod
            receipt.write_text(json.dumps(info,indent=2)+'\n')
            log('created',info)
            for _ in range(50):
                try:
                    q=timed('get-pod',{'id':pod})
                    state=q.get('pod',q)
                    if state['name']!=name or state['id']!=pod or state['image']!=IMAGE:
                        raise ValueError('pod readback')
                    if state['status']=='RUNNING':
                        log('ready',state.get('stopAt'),remote('nvidia-smi --query-gpu=name,memory.total --format=csv,noheader && nvcc --version |tail -2'))
                        break
                except (RuntimeError,EOFError,TimeoutError):
                    pass
                time.sleep(4)
            else:raise TimeoutError('boot')
            for attempt in range(3):
                try:
                    if upload(timed,pod,p,65536)!=digest:raise ValueError('hash')
                    break
                except Exception:
                    if attempt==2:raise
            log('transfer verified')
            seconds=int(limit-340-(time.monotonic()-start))
            if seconds<300:raise TimeoutError('insufficient remaining time')
            log(remote(f"""set -e
mkdir /tmp/fto-wave
cd /tmp/fto-wave
tar -xJf /tmp/fto-upload-{digest}
nohup setsid bash -c 'timeout {seconds} python3 -Bu {runner} >out 2>err; echo $? >rc' </dev/null >boot 2>&1 &
echo launched"""))
            while time.monotonic()-start<limit-310:
                time.sleep(6)
                try:
                    result=remote('cd /tmp/fto-wave; if test -f rc; then cat rc; else echo running; fi; tail -2 out; tail -c 240 err')
                except (RuntimeError,EOFError,TimeoutError):
                    continue
                status=result.splitlines()[0]
                log(result.strip())
                if status=='running':continue
                data=remote('cd /tmp/fto-wave; cat out; echo STDERR; tail -c 2800 err')
                (directory/'trial.log').write_text(data)
                print(data,flush=True)
                if status!='0' or 'success_s ' not in data:raise RuntimeError('benchmark failed')
                break
            else:raise TimeoutError('trial expired')
        finally:
            if pod is None:
                # Reconcile only the unique name from this create, never retry the write.
                match=[x for x in pods() if x['name']==name]
                if len(match)==1:pod=match[0]['id']
            if pod:
                ok=cleanup(call,pod,name)
                info.update(deleted=ok,elapsed_s=time.monotonic()-start)
                receipt.write_text(json.dumps(info,indent=2)+'\n')
                log('verified absent',ok,pod)
                if not ok:raise RuntimeError('check cleanup immediately')
            else:
                log('no matching pod in inventory')
    finally:
        call.close()


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('directory',type=Path)
    ap.add_argument('sha256')
    ap.add_argument('--pipeline',action='store_true',help='use the 15 minute pipeline benchmark cap')
    args=ap.parse_args()
    trial(args.directory,args.sha256,args.pipeline)
