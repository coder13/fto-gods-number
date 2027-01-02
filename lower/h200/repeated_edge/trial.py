"""One explicitly authorized, capped A40 benchmark. No retries of create."""
import base64, hashlib, io, json, os, secrets, signal, subprocess, sys, tarfile, time
from datetime import datetime, timedelta, timezone
from pathlib import Path
HERE=Path(__file__).resolve().parent
H=HERE.parent
sys.path.insert(0,str(H))
from runpod_guard import Runpod, cleanup, timeout, validate
from runpod_target_upload import upload
from runpod_target_create import reservation
from runpod_pull import verify_identity

IMAGE='runpod/pytorch:1.0.2-cu1281-torch280-ubuntu2404'
ARCH=Path(sys.argv[1]).resolve()
DEST=Path(sys.argv[2]).resolve()
DIG=hashlib.sha256(ARCH.read_bytes()).hexdigest()
NAME='fto-trial-'+secrets.token_hex(8)
DEST.mkdir(parents=True,exist_ok=False)
receipt=DEST/'receipt.json'
start=time.monotonic();now=datetime.now(timezone.utc)
stop=now+timedelta(minutes=30);cut=now+timedelta(minutes=25)
info=dict(name=NAME,created=now.isoformat(),stopAt=stop.isoformat(),watchdog=cut.isoformat(),
          payload_sha256=DIG,rate='0.59',authorized_max_usd=10)
def save():
    temp=receipt.with_suffix('.tmp');temp.write_text(json.dumps(info,indent=2)+'\n');temp.replace(receipt)
def log(*v):print(round(time.monotonic()-start,2),*v,flush=True)
signal.signal(signal.SIGALRM,timeout)
call=Runpod();pod=None;watch=None
def pods():
    p=call('list-pods',{'includeClusterPods':True})
    if p['pagination']['hasNextPage']:raise ValueError('incomplete inventory')
    return p['pods']
def remote(code,*args):
    r=call('exec-pod',{'id':pod,'body':{'command':['python3','-B','-c',code,*map(str,args)]}})
    if r['exitCode'] or r['timedOut'] or r['truncated']:raise RuntimeError('remote operation failed')
    return r['stdout'].strip()
def shell(cmd):
    r=call('exec-pod',{'id':pod,'body':{'command':['bash','-c',cmd]}})
    if r['exitCode'] or r['timedOut'] or r['truncated']:raise RuntimeError('remote shell failed')
    return r['stdout'].strip()
try:
    if any(p['status']!='EXITED' for p in pods()):raise RuntimeError('active pod exists')
    g=call('get-gpu-type',{'id':'NVIDIA A40','include':['AVAILABILITY'],'product':['POD'],'cloud':'SECURE'})
    g=g.get('gpu',g)
    sites=[z['id'] for z in g['dataCenters'] if z['availability']!='NONE']
    if not sites or g['availability']=='NONE' or g['price']['secure']>0.59 or g['memory']<48:
        raise RuntimeError('approved GPU unavailable')
    info['reserved_project_total']=reservation(NAME,0.5);save()
    body=dict(name=NAME,cloud='SECURE',gpu=dict(id=g['id'],count=1,minCudaVersion='12.8'),
              dataCenterIds=sites,image=IMAGE,disk=20,ports=[],startSsh=False,startJupyter=False,
              stopAt=stop.isoformat().replace('+00:00','Z'),
              restarts=dict(policy='NEVER',terminateOnExit=True),
              args=json.dumps(dict(entrypoint=['/bin/bash','-c'],cmd=['sleep 1800'])))
    obj=call('create-pod',{'Idempotency-Key':NAME,'body':body})
    obj=obj.get('pod',obj)
    validate(obj['id'],NAME)
    if obj['name']!=NAME:raise ValueError('identity')
    pod=obj['id'];info['id']=pod;save()
    wlog=(DEST/'watchdog.log').open('w')
    watch=subprocess.Popen([sys.executable,str(H/'runpod_guard.py'),pod,NAME,
                            str(cut.timestamp()),'--delete-at-cutoff'],
                           start_new_session=True,stdin=subprocess.DEVNULL,stdout=wlog,stderr=subprocess.STDOUT)
    log('created',pod,'price',g['price']['secure'],'stop',stop.isoformat(),'watchdog',cut.isoformat())
    while time.monotonic()-start<180:
        try:
            verify_identity(call,pod,NAME)
            q=call('get-pod',{'id':pod});q=q.get('pod',q)
            if q['status']=='RUNNING':
                ready_info=shell('nvidia-smi --query-gpu=name,memory.total --format=csv,noheader && nvcc --version | tail -2')
                if 'A40' not in ready_info:raise RuntimeError('unexpected GPU')
                break
        except (RuntimeError,EOFError,TimeoutError):pass
        time.sleep(3)
    else:raise TimeoutError('boot')
    log('ready',ready_info)
    for attempt in range(3):
        try:
            if upload(call,pod,ARCH,65536)!=DIG:raise ValueError('upload digest')
            break
        except Exception:
            if attempt==2:raise
    log('upload verified',DIG)
    work='/tmp/fto-repeat-'+DIG[:16]
    seconds=int(25*60-(time.monotonic()-start)-120)
    if seconds<180:raise TimeoutError('insufficient time')
    launch=f"""set -e
mkdir {work}
tar -xJf /tmp/fto-upload-{DIG} -C {work}
cd {work}/lower/h200
nohup setsid bash -c 'timeout {seconds} python3 -Bu repeated_edge/benchmark.py /tmp/fto-repeat-results --cuda --pairs 0 1 38 --limit 0 --timeout {seconds}; echo $? > /tmp/fto-repeat-rc' </dev/null >/tmp/fto-repeat-log 2>&1 &
echo launched"""
    log(shell(launch))
    while time.monotonic()-start<25*60-90:
        time.sleep(10)
        try:
            state=shell('if test -f /tmp/fto-repeat-rc; then cat /tmp/fto-repeat-rc; else echo running; fi; tail -c 400 /tmp/fto-repeat-log')
            log('progress',state.replace('\n',' ')[:430])
            if state.splitlines()[0]!='running':break
        except (RuntimeError,EOFError,TimeoutError):continue
    else:raise TimeoutError('local cutoff')
    # Archive only benchmark evidence. Source files and raw generated banks stay remote.
    pack=r"""import pathlib,tarfile,hashlib
r=pathlib.Path('/tmp/fto-repeat-results')
o=pathlib.Path('/tmp/fto-repeat-evidence.tar.gz')
with tarfile.open(o,'w:gz') as t:
 for p in sorted(r.rglob('*')):
  if p.name=='verified.tsv.gz' and 'serial' not in p.parts:continue
  if p.is_file() and not p.is_symlink() and (p.name in ('report.json','stage.json','verified.tsv.gz','bank0.mask.gz','bank1.mask.gz','gpu-usage.csv','reference.txt') or p.name.endswith(('.device.log','.hits')) or p.name=='generate.log'):
   t.add(p,arcname=str(p.relative_to(r)),recursive=False)
 for p in [pathlib.Path('/tmp/fto-repeat-log'),pathlib.Path('/tmp/fto-repeat-rc')]:
  if p.is_file():t.add(p,arcname=p.name,recursive=False)
print(o.stat().st_size,hashlib.sha256(o.read_bytes()).hexdigest())
"""
    size,sha=remote(pack).split();size=int(size)
    if size>50*1024*1024:raise ValueError('oversize evidence')
    read="""import base64,pathlib,sys
p=pathlib.Path('/tmp/fto-repeat-evidence.tar.gz')
with p.open('rb') as f:
 f.seek(int(sys.argv[1]));print(base64.b64encode(f.read(32768)).decode())
"""
    data=bytearray()
    for offset in range(0,size,32768):data.extend(base64.b64decode(remote(read,offset),validate=True))
    if len(data)!=size or hashlib.sha256(data).hexdigest()!=sha:raise ValueError('evidence digest')
    (DEST/'evidence.tar.gz').write_bytes(data);info['evidence_sha256']=sha
    info['benchmark_rc']=int((remote("import pathlib; print(pathlib.Path('/tmp/fto-repeat-rc').read_text().strip())")))
    save()
    log('evidence saved',size,sha)
    if info['benchmark_rc']!=0:raise RuntimeError('benchmark failed; evidence saved')
finally:
    if pod is None:
        matches=[p for p in pods() if p['name']==NAME]
        if len(matches)==1:pod=matches[0]['id']
    if pod:
        ok=cleanup(call,pod,NAME);info['deleted_verified']=ok;info['elapsed_s']=time.monotonic()-start;save()
        log('verified absent',ok,pod)
        if ok and watch:watch.terminate();watch.wait(timeout=5)
        if not ok:raise RuntimeError('cleanup unconfirmed; watchdog retained')
    call.close()
