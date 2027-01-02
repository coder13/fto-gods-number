"""Copy the exact worker binary for resumable searches on another A40."""
import argparse
import base64
import gzip
import hashlib
from pathlib import Path

from runpod_guard import Runpod, validate
from runpod_pull import verify_identity

REMOTE = """import base64,hashlib,pathlib,sys
p=pathlib.Path('/tmp/fto-trial/data/bin/engine')
if sys.argv[1]=='info':
    b=p.read_bytes()
    print(len(b),hashlib.sha256(b).hexdigest())
else:
    with p.open('rb') as f:
        f.seek(int(sys.argv[1]))
        print(base64.b64encode(f.read(int(sys.argv[2]))).decode())
"""


def pull(pod,name,dest):
    validate(pod,name)
    call=Runpod()
    try:
        verify_identity(call,pod,name)
        def fetch(*args):
            v=call('exec-pod',{'id':pod,'body':{
                'command':['python3','-B','-c',REMOTE,*map(str,args)]}})
            if v['exitCode'] or v['timedOut'] or v['truncated']:
                raise RuntimeError('remote read failed')
            return v['stdout'].strip()
        size,sha=fetch('info').split()
        size=int(size)
        if not 0<size<100_000_000:
            raise ValueError('unexpected binary size')
        data=bytearray()
        for offset in range(0,size,32768):
            chunk=base64.b64decode(fetch(offset,32768),validate=True)
            if len(chunk)!=min(32768,size-offset):
                raise ValueError('short binary chunk')
            data.extend(chunk)
        if hashlib.sha256(data).hexdigest()!=sha or not data.startswith(b'\x7fELF'):
            raise ValueError('binary checksum mismatch')
        with dest.open('xb') as f:
            f.write(gzip.compress(data,mtime=0))
        print('saved',dest,'bytes',size,'sha256',sha,flush=True)
    finally:
        call.close()


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('pod')
    ap.add_argument('name')
    ap.add_argument('destination',type=Path)
    a=ap.parse_args()
    pull(a.pod,a.name,a.destination)
