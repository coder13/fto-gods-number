"""Copy a whole target manifest in one poll, paging only new immutable receipts.

Same arguments as runpod_target_pull.py. Only for target_bootstrap.py jobs.
Keep the independent guard and server cutoff. No other copier should use dest.
"""
import argparse
import base64
import hashlib
import json
import os
from pathlib import Path
import re
import signal
import tempfile
import time
import zlib

from runpod_guard import Runpod, cleanup, timeout, validate
from runpod_pull import verify_identity

LOGS=('output.log','search.log','search.rc','audit.log','exitcode','distances.jsonl')
PATTERN=re.compile(r'data/search/axis([0-9]+)\.(22|23)/(plan|ahead|assist|[0-9]{7})\.json')
REMOTE=r"""
import base64,hashlib,json,pathlib,re,sys,zlib
root=pathlib.Path('/tmp/fto-trial').resolve()
def b64(x): return base64.b64encode(x).decode()
def encode(obj): return b64(zlib.compress(json.dumps(obj,separators=(',',':')).encode(),6))
def load(name):
    p=root/name
    if p.is_symlink() or not p.is_file() or root not in p.resolve().parents:
        raise ValueError('missing or unsafe file')
    return p.read_bytes()
def digest(names):
    h=hashlib.sha256()
    for name in names:
        h.update(name.encode()+b'\0'+hashlib.sha256(load(name)).digest())
    return h.hexdigest()
mode=sys.argv[1]
if mode=='index':
    # Read termination BEFORE enumeration. If it races the scan, require
    # one more scan after the worker and independent auditor both exit.
    done=(root/'exitcode').is_file()
    jobs=list(map(int,load('families.txt').split()))
    allowed=set(jobs if len(sys.argv)<3 else json.loads(''.join(sys.argv[2:])))
    if not allowed <= set(jobs): raise ValueError('unknown family')
    files=[]
    for folder in (root/'data/search').glob('axis*'):
        if not re.fullmatch(r'axis[0-9]+\.(22|23)',folder.name): continue
        family=int(folder.name[4:].split('.')[0])
        if family not in allowed and family in jobs: continue
        if folder.is_symlink(): raise ValueError('symlink')
        for p in folder.iterdir():
            if re.fullmatch(r'(plan|ahead|assist|[0-9]{7})\.json',p.name):
                files.append(str(p.relative_to(root)))
    files.sort()
    final=None
    if done:
        final=digest(files) if len(files)<=2048 else ['paged',hashlib.sha256(
            b'\0'.join(name.encode() for name in files)).hexdigest()]
    logs={}
    for name in ('output.log','search.log','search.rc','audit.log','exitcode','distances.jsonl'):
        if not (root/name).is_file(): continue
        data=load(name)
        if name=='search.log':
            data=b''.join(s for s in data.splitlines(True) if s.split(b' ',1)[0] in
                b'start seeded cpu-seeded cpu-starting cpu-ready cpu-attempt cpu-disabled cpu-added cpu-assisted restored-ordering ordering progress sufficient completed review supplied witnessed candidate'.split())
        logs[name]=b64(data)
    print(encode([jobs,files,done,final,logs]))
elif mode in ('fetch','digest'):
    names=json.loads(sys.argv[2]) if mode=='fetch' else json.loads(
        zlib.decompress(base64.b64decode(''.join(sys.argv[2:]),validate=True)))
    if not all(re.fullmatch(r'data/search/axis[0-9]+\.(22|23)/(plan|ahead|assist|[0-9]{7})\.json',s) for s in names):
        raise ValueError('invalid paths')
    print(encode(digest(names) if mode=='digest' else {s:load(s).decode() for s in names}))
"""

class TooLarge(RuntimeError):
    pass


def execute(call,pod,*args):
    result=call('exec-pod',{'id':pod,'body':{'command':['python3','-B','-c',REMOTE,*args]}})
    if result['truncated']:
        raise TooLarge('response truncated')
    if result['timedOut']:
        raise TimeoutError('remote read timed out')
    if result['exitCode']:
        raise RuntimeError('remote read failed')
    return json.loads(zlib.decompress(base64.b64decode(result['stdout'].strip(),validate=True)))


def install(dest,name,data,immutable=False):
    path=dest/name
    if dest.resolve() not in path.resolve().parents or path.is_symlink():
        raise ValueError('unsafe local path')
    if path.exists():
        if path.read_bytes()==data: return
        if immutable: raise ValueError('changed immutable receipt')
    path.parent.mkdir(exist_ok=True,parents=True)
    with tempfile.NamedTemporaryFile(dir=path.parent,delete=False) as tmp:
        try:
            tmp.write(data)
            tmp.flush()
            os.fsync(tmp.fileno())
            if immutable:
                os.link(tmp.name,path)
            else:
                os.replace(tmp.name,path)
        finally:
            Path(tmp.name).unlink(missing_ok=True)


def fetch(call,pod,dest,batch):
    data=execute(call,pod,'fetch',json.dumps(batch,separators=(',',':')))
    if not isinstance(data,dict) or set(data)!=set(batch):
        raise ValueError('incomplete receipt page')
    for name,raw in data.items():
        install(dest,name,raw.encode(),True)
    return sum(map(len,data.values()))


def receive(call,pod,dest,pending):
    # Dense families can have several times as many bytes per receipt
    # as their neighbors. Estimate the next page from the last success,
    # and lower the byte budget if smaller responses are needed.
    size=32
    budget=1200000
    split=False
    i=0
    while i<len(pending):
        batch=pending[i:i+size]
        try:
            used=fetch(call,pod,dest,batch)
        except (TooLarge,TimeoutError):
            if len(batch)==1: raise
            size=len(batch)//2
            split=True
            continue
        i+=len(batch)
        if used:
            if split: budget=min(budget,max(1,used*3//2))
            size=max(1,min(80,2*size,budget*len(batch)//used))
        split=False


def verify(call,pod,dest,files,digest):
    if isinstance(digest,list):
        expected=hashlib.sha256(b'\0'.join(f.encode() for f in files)).hexdigest()
        if not files or digest!=['paged',expected]: raise ValueError('invalid index digest')
        # Bound each read independently of the number of families or
        # receipts. A single long-running family may span many pages.
        i=0
        size=2048
        while i<len(files):
            part=files[i:i+size]
            raw=base64.b64encode(zlib.compress(json.dumps(part).encode())).decode()
            try:
                check=execute(call,pod,'digest',*(raw[j:j+4000] for j in range(0,len(raw),4000)))
            except (TimeoutError,TooLarge):
                if len(part)==1: raise
                size=len(part)//2
                continue
            if not isinstance(check,str): raise ValueError('invalid digest')
            verify(call,pod,dest,part,check)
            i+=len(part)
        return
    root=dest.resolve()
    h=hashlib.sha256()
    for f in files:
        path=dest/f
        if path.is_symlink() or root not in path.resolve().parents:
            raise ValueError('unsafe receipt')
        h.update(f.encode()+b'\0'+hashlib.sha256(path.read_bytes()).digest())
    if h.hexdigest()!=digest:
        raise ValueError('final snapshot mismatch')


def page(call,pod,dest,jobs,subset,counts=None):
    try:
        request=json.dumps(subset,separators=(',',':'))
        remote,files,done,digest,logs=execute(call,pod,'index',
            *(request[i:i+4000] for i in range(0,len(request),4000)))
    except (TooLarge,TimeoutError):
        if len(subset)<2: raise
        mid=len(subset)//2
        a=page(call,pod,dest,jobs,subset[:mid],counts)
        b=page(call,pod,dest,jobs,subset[mid:],counts)
        return a[0]+b[0],a[1] and b[1],b[2]
    if (remote!=jobs or files!=sorted(set(files)) or type(done)!=bool or
            not set(logs)<=set(LOGS) or (done and 'exitcode' not in logs)):
        raise ValueError('wrong manifest or invalid index')
    allowed=set(subset)
    pending=[]
    for f in files:
        m=PATTERN.fullmatch(f)
        if not m or int(m[1]) not in allowed:
            raise ValueError('unexpected family or path')
        if counts is not None: counts[int(m[1])]+=1
        if not (dest/f).is_file():
            pending.append(f)
    receive(call,pod,dest,pending)
    if done: verify(call,pod,dest,files,digest)
    return len(pending),done,logs


def copy(call,pod,name,dest,jobs):
    verify_identity(call,pod,name)
    counts=dict.fromkeys(jobs,0)
    new,done,logs=page(call,pod,dest,jobs,jobs,counts)
    for f in LOGS:
        # A worker may exit between two pages. Publish the exit marker
        # last, only after every page has been checked in the same poll.
        if f in logs and f!='exitcode':
            install(dest,f,base64.b64decode(logs[f],validate=True))
    if done: install(dest,'exitcode',base64.b64decode(logs['exitcode'],validate=True))
    return counts,new,done


def successful_snapshot(dest,jobs):
    """Gate explicitly requested deletion on complete, successful evidence."""
    try:
        if any((dest/name).read_text().strip()!='0' for name in ('exitcode','search.rc')):
            return False
        lines=(dest/'search.log').read_text().splitlines()
        if any(s.startswith(('review ','candidate ')) for s in lines):
            return False
        supplied={int(s.split()[1]) for s in lines if s.startswith('supplied ')}
        audited={int(s.split()[1]) for s in (dest/'audit.log').read_text().splitlines()
                 if s.startswith('audited ')}
        return supplied==audited==set(jobs)
    except (OSError,ValueError,IndexError):
        return False


def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('manifest',type=Path)
    ap.add_argument('pod')
    ap.add_argument('name')
    ap.add_argument('dest',type=Path)
    mode=ap.add_mutually_exclusive_group()
    mode.add_argument('--keep-pod',action='store_true',
                      help='retain the pod after copying (default)')
    mode.add_argument('--delete-after-verified',action='store_true',
                      help='explicitly permit deletion after successful full coverage')
    args=ap.parse_args()
    validate(args.pod,args.name)
    jobs=json.loads(args.manifest.read_text())
    if (not isinstance(jobs,list) or not jobs or any(type(i)!=int or i<31 for i in jobs)
            or len(set(jobs))!=len(jobs)):
        ap.error('invalid manifest')
    args.dest.mkdir(parents=True,exist_ok=True)
    signal.signal(signal.SIGALRM,timeout)
    call=Runpod()
    try:
        while True:
            try:
                counts,new,done=copy(call,args.pod,args.name,args.dest,jobs)
                # Optional local hints must never prevent final backup or cleanup.
                try:
                    from order_history import remember
                    added=remember(args.dest,jobs)
                    if added: print('stored ordering for',added,'families',flush=True)
                except Exception as e:
                    print('scheduling history unavailable',type(e).__name__,flush=True)
                print(time.strftime('%Y-%m-%d %H:%M:%S UTC',time.gmtime()),
                      'receipts',list(counts.values()),'new',new,'finished',done,flush=True)
                if done:
                    if not args.delete_after_verified:
                        print('final snapshot verified; pod retained',flush=True)
                        return 0
                    if not successful_snapshot(args.dest,jobs):
                        print('search incomplete; pod retained',flush=True)
                        return 1
                    if cleanup(call,args.pod,args.name):
                        print('pod confirmed absent',flush=True)
                        return 0
                    print('cleanup unconfirmed; guard remains armed',flush=True)
                    return 1
            except ValueError as e:
                print('validation failed',str(e),'guard remains armed',flush=True)
                return 2
            except Exception as e:
                print('copy retry',type(e).__name__,flush=True)
            time.sleep(120)
    finally:
        call.close()


if __name__=='__main__':
    raise SystemExit(main())
