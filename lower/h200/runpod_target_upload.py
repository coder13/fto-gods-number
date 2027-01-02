"""Upload and start a prepared search on an already authorized A40 pod."""
import argparse
import base64
import hashlib
import json
from pathlib import Path

from runpod_guard import Runpod, validate
from runpod_pull import verify_identity

BOOTSTRAP=Path(__file__).resolve().with_name('target_bootstrap.py')
HEADER="""import base64,hashlib,json,os,pathlib,re,sys,tempfile
def check(ok):
    if not ok: raise ValueError('upload validation failed')
def digest(p):
    check(p.is_file() and not p.is_symlink())
    return hashlib.sha256(p.read_bytes()).hexdigest()
root=pathlib.Path('/tmp')
sha=sys.argv[1]
check(re.fullmatch('[0-9a-f]{64}',sha))
out=root/f'fto-upload-{sha}'
"""
PARTS=HEADER+"""
size,count=map(int,sys.argv[2:4])
check(0<size<=524288 and 0<count<100000)
def part(i): return root/f'fto-part-{sha}-{size}-{i}'
"""
STATUS=PARTS+"""
if out.exists():
    check(digest(out)==sha)
    print('complete')
else:
    print(json.dumps({i:digest(part(i)) for i in range(count) if part(i).exists()}))
"""
PUT=PARTS+"""
i=int(sys.argv[4])
check(0<=i<count)
data=base64.b64decode(''.join(sys.argv[6:]),validate=True)
check(0<len(data)<=size and hashlib.sha256(data).hexdigest()==sys.argv[5])
p=part(i)
if p.exists(): check(digest(p)==sys.argv[5])
else:
    with tempfile.NamedTemporaryFile(dir=root) as f:
        f.write(data)
        f.flush()
        os.link(f.name,p)
print('ok')
"""
ASSEMBLE=PARTS+"""
if out.exists():
    check(digest(out)==sha)
else:
    with tempfile.NamedTemporaryFile(dir=root) as f:
        for i in range(count):
            check(not part(i).is_symlink())
            b=part(i).read_bytes()
            check(0<len(b)<=size)
            f.write(b)
        f.flush()
        check(digest(pathlib.Path(f.name))==sha)
        os.link(f.name,out)
for i in range(count): part(i).unlink(missing_ok=True)
print('ok')
"""
LAUNCH=HEADER+"""import subprocess
boot,seconds=sys.argv[2:]
check(re.fullmatch('[0-9a-f]{64}',boot) and 0<int(seconds)<=604800)
check(not (root/'fto-trial').exists())
script=root/f'fto-upload-{boot}'
check(digest(script)==boot and digest(out)==sha)
with (root/f'fto-launch-{sha}.log').open('xb') as log:
    p=subprocess.Popen(['python3','-B',str(script),str(out),sha,'--seconds',seconds],
        start_new_session=True,stdin=subprocess.DEVNULL,stdout=log,stderr=subprocess.STDOUT)
print(p.pid)
"""


def upload(call,pod,path,chunk_size):
    data=path.read_bytes()
    sha=hashlib.sha256(data).hexdigest()
    if not 0<chunk_size<=524288:
        raise ValueError('chunk size')
    count=(len(data)+chunk_size-1)//chunk_size
    if not 0<count<100000:
        raise ValueError('chunk count')
    def execute(script,*args):
        r=call('exec-pod',{'id':pod,'body':{'command':[
            'python3','-B','-c',script,sha,str(chunk_size),str(count),*map(str,args)]}})
        if r['exitCode'] or r['timedOut'] or r['truncated']:
            raise RuntimeError('remote upload failed')
        return r['stdout'].strip()
    # A retry can skip verified parts or a complete archive. For small
    # uploads avoid the extra round trip, and bound status response size.
    known={}
    if 4<=count<=1024:
        status=execute(STATUS)
        if status=='complete': return sha
        known=json.loads(status)
        if not isinstance(known,dict): raise ValueError('bad upload status')
    for i in range(count):
        chunk=data[i*chunk_size:(i+1)*chunk_size]
        digest=hashlib.sha256(chunk).hexdigest()
        if str(i) in known:
            if known[str(i)]!=digest: raise ValueError('changed remote part')
            continue
        encoded=base64.b64encode(chunk).decode()
        pieces=[encoded[j:j+3000] for j in range(0,len(encoded),3000)]
        if len(pieces)+9>256:
            raise ValueError('too many arguments')
        if execute(PUT,i,digest,*pieces)!='ok':
            raise RuntimeError('missing part acknowledgement')
    if execute(ASSEMBLE)!='ok':
        raise RuntimeError('missing assembly acknowledgement')
    return sha


def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('pod')
    ap.add_argument('name')
    ap.add_argument('archive',type=Path)
    ap.add_argument('--seconds',type=int,required=True)
    ap.add_argument('--chunk-kib',type=int,default=512)
    a=ap.parse_args()
    if not 0<a.seconds<=604800 or not 0<a.chunk_kib<=512:
        ap.error('invalid limits')
    validate(a.pod,a.name)
    call=Runpod()
    try:
        verify_identity(call,a.pod,a.name)
        sha=upload(call,a.pod,a.archive,a.chunk_kib*1024)
        boot=upload(call,a.pod,BOOTSTRAP,a.chunk_kib*1024)
        r=call('exec-pod',{'id':a.pod,'body':{'command':[
            'python3','-B','-c',LAUNCH,sha,boot,str(a.seconds)]}})
        if r['exitCode'] or r['timedOut'] or r['truncated']:
            raise RuntimeError('remote launch failed')
        pid=r['stdout'].strip()
        if not pid.isdigit() or int(pid)<=0:
            raise RuntimeError('missing launch acknowledgement')
        print('started',pid,'archive',sha,flush=True)
        try:
            from next_cpu import launched
            if launched(sha):
                print('CPU-assisted batch launched',flush=True)
        except Exception as exc:
            # A bookkeeping error after success must never trigger another launch.
            print('CPU acknowledgement needs review',type(exc).__name__,flush=True)
    finally:
        call.close()


if __name__=='__main__':
    main()
