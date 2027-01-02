"""Copy the disposable search's immutable receipts and logs through Runpod.

Run with the pod identity printed at deployment. The independent guard remains
armed if copying fails. No pod other than the named trial can be deleted.
"""
import argparse
import base64
import json
import os
from pathlib import Path
import re
import time

from runpod_guard import Runpod, validate

REMOTE = r"""
import base64, io, json, pathlib, re, sys, tarfile
root=pathlib.Path('/tmp/fto-trial')
pattern=r'data/search/axis1245\.(22|23)/(plan|ahead|assist|[0-9]{7})\.json'
logs=['output.log','search.log','search.rc','audit.log','exitcode','distances.jsonl']
if sys.argv[1]=='list':
    files=[str(p.relative_to(root)) for p in (root/'data/search').glob('axis1245.*/*.json')
           if re.fullmatch(pattern,str(p.relative_to(root))) and p.is_file()]
    print(json.dumps({'files':sorted(files),'done':(root/'exitcode').is_file()}))
else:
    names=json.loads(sys.argv[2])
    buf=io.BytesIO()
    with tarfile.open(fileobj=buf,mode='w:gz') as out:
        for name in names:
            if name not in logs and not re.fullmatch(pattern,name):
                raise ValueError(name)
            p=root/name
            if p.is_file() and not p.is_symlink():
                out.add(p,arcname=name,recursive=False)
    print(base64.b64encode(buf.getvalue()).decode())
"""
LOGS = ['output.log', 'search.log', 'search.rc', 'audit.log', 'exitcode', 'distances.jsonl']
PATTERN = re.compile(r'data/search/axis1245\.(22|23)/(plan|ahead|assist|[0-9]{7})\.json')


def execute(call, pod, *args):
    v = call('exec-pod', {'id':pod, 'body':{'command':['python3','-B','-c',REMOTE,*args]}})
    if v['exitCode'] or v['timedOut'] or v['truncated']:
        raise RuntimeError('remote read failed')
    return v['stdout'].strip()


def verify_identity(call, pod_id, name):
    result=call('get-pod', {'id':pod_id})
    pod=result.get('pod',result)
    if (pod['id'],pod['name']) != (pod_id,name):
        raise ValueError('pod identity mismatch')


def copy(call, pod_id, name, dest):
    import io
    import tarfile
    verify_identity(call,pod_id,name)
    listing=json.loads(execute(call,pod_id,'list'))
    files=listing['files']
    if len(files)!=len(set(files)) or any(not PATTERN.fullmatch(f) for f in files):
        raise ValueError('invalid remote listing')
    pending=[f for f in files if not (dest/f).exists()]
    # Keep each response below the tool's output limit.
    for batch in [pending[i:i+32] for i in range(0,len(pending),32)]+[LOGS]:
        raw=base64.b64decode(execute(call,pod_id,'archive',json.dumps(batch)),validate=True)
        with tarfile.open(fileobj=io.BytesIO(raw)) as archive:
            for m in archive:
                if not m.isfile() or m.name not in batch:
                    raise ValueError('invalid archive member')
                path=dest/m.name
                path.parent.mkdir(parents=True,exist_ok=True)
                temp=path.with_name(path.name+'.tmp')
                temp.write_bytes(archive.extractfile(m).read())
                os.replace(temp,path)
    return len(files),listing['done']


def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('pod_id')
    ap.add_argument('name')
    ap.add_argument('dest',type=Path)
    ap.add_argument('--interval',type=int,default=120)
    args=ap.parse_args()
    validate(args.pod_id,args.name)
    if args.interval<30:
        ap.error('interval must be at least 30 seconds')
    args.dest.mkdir(parents=True,exist_ok=True)
    call=Runpod()
    try:
        while True:
            try:
                count,done=copy(call,args.pod_id,args.name,args.dest)
                print(time.strftime('%Y-%m-%d %H:%M:%S UTC',time.gmtime()),
                      'receipts',count,'finished',done,flush=True)
                if done:
                    print('snapshot copied; pod retained',flush=True)
                    return 0
            except ValueError:
                print('identity or data validation failed; guard remains armed',flush=True)
                return 2
            except Exception as exc:
                print('copy retry',type(exc).__name__,flush=True)
            time.sleep(args.interval)
    finally:
        call.close()


if __name__=='__main__':
    raise SystemExit(main())
