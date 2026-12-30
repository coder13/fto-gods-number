"""Run or independently recount consecutive blocks in the depth-ten mask file.

Work in data/upper. With --remote, place the prebuilt sieve in the given
remote directory first. Without --remote the default is a local CUDA run.
"""
from argparse import ArgumentParser
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
from pathlib import Path
from struct import iter_unpack, unpack_from
import os
import time
import re
import subprocess as sp

N = 25085166
WIDTH = 32768
ROOT = Path('uniform-runs')
DB = 'open-orbit9-repeat-away-counts16-96.bin'
BIN = Path(__file__).resolve().parent/'target/release/uniform'


def block(i):
    assert 0 <= WIDTH*i < N
    count = min(WIDTH,N-WIDTH*i)
    with open('mask0.bin','rb') as src:
        assert src.seek(0,2) == 5*N
        src.seek(5*WIDTH*i)
        raw = src.read(count*5)
    slots = [k for k,_ in iter_unpack('<IB',raw)]
    assert len(set(slots)) == count
    return slots


def path(i,suffix):
    return ROOT/f'r{i}.{suffix}'


def prepare(i,threads=1):
    slots=block(i)
    path(i,'slots').write_text(''.join(f'{k}\n' for k in slots))
    with path(i,'prep').open('w') as out:
        sp.run([BIN,'--db',DB,'--plans',path(i,'part'),'--slots',path(i,'slots')],
               stdout=out,env=dict(os.environ, RAYON_NUM_THREADS=str(threads)),check=True)
    path(i,'part').replace(path(i,'plans'))


def compute(i,remote,gpu='sieve'):
    assert gpu in ('sieve','q4','q8')
    f=path(i,'plans')
    with path(i,'fetch').open('wb') as out:
        if remote:
            host,directory=remote.split(':',1)
            if not re.fullmatch(r'[a-zA-Z0-9_.@-]+',host) or host.startswith('-'):
                raise ValueError('invalid remote host')
            if not re.fullmatch(r'/[a-zA-Z0-9_./-]+',directory):
                raise ValueError('invalid remote directory')
            sp.run(['scp','-q',f,remote+'/'],check=True)
            digest=sha256(f.read_bytes()).hexdigest()
            cmd=(f'cd {directory} && echo "{digest}  {f.name}" | sha256sum -c - >/dev/null'
                 f' && ./{gpu} {f.name} fast')
            sp.run(['ssh',host,cmd],stdout=out,check=True)
        else:
            sp.run(['./'+gpu,f,'fast'],stdout=out,check=True)
    path(i,'fetch').replace(path(i,'fast'))


def validate(i):
    slots=block(i)
    data=path(i,'plans').read_bytes()
    fast=path(i,'fast').read_bytes()
    magic,n,m=unpack_from('<III',data)
    assert (magic,n,m)==(0x31534c50,len(slots),78975)
    pos=12+m*4+960*12
    results=fast.splitlines()
    assert len(results)==n
    empty=unavailable=remain=0
    for slot,row in zip(slots,results):
        key,d=unpack_from('<II',data,pos)
        pos+=8+12*d
        j,k,r=map(int,row.split())
        assert slot==key==j and k==d and d<=20
        assert (d==0 and r==-1) or (d>0 and 0<=r<=m*960)
        empty+=int(r==0)
        unavailable+=int(r<0)
        remain+=max(0,r)
    assert pos==len(data)
    print(i,'start',i*WIDTH,'count',n,'passed',empty,'unavailable',unavailable,
          'pending',n-empty-unavailable,'pairs',remain,
          'plans',sha256(data).hexdigest(),'results',sha256(fast).hexdigest(),flush=True)
    return n,empty,unavailable,remain


def main(args):
    assert 0<=args.first<args.until<=(N+WIDTH-1)//WIDTH
    ROOT.mkdir(exist_ok=True)
    assert args.threads>0
    totals=[0]*4
    with ThreadPoolExecutor(max_workers=1) as pool:
        pending=None
        if not args.audit:
            assert sha256(Path(DB).read_bytes()).hexdigest() == '3ab463f800cbb3ccd78c7a721fd9f707150e3995a8e396d782611121dd9168dd'
            if args.prepare_only:
                for i in range(args.first,args.until):
                    prepare(i,args.threads)
                    print(i,sha256(path(i,'plans').read_bytes()).hexdigest(),flush=True)
                return
            if not args.wait_plans:
                pending=pool.submit(prepare,args.first,args.threads)
        for i in range(args.first,args.until):
            if pending is not None:
                pending.result()
                if i+1<args.until:
                    pending=pool.submit(prepare,i+1,args.threads)
            if not args.audit:
                while args.wait_plans and not path(i,'plans').exists():
                    time.sleep(2)
                compute(i,args.remote,args.gpu)
            totals=[x+y for x,y in zip(totals,validate(i))]
    n,empty,unavailable,pairs=totals
    print('count',n,'passed',empty,'unavailable',unavailable,'pending',n-empty-unavailable,'pairs',pairs)


if __name__=='__main__':
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('--first',type=int,default=0)
    parser.add_argument('--until',type=int,required=True,help='exclusive block number')
    parser.add_argument('--remote',help='host:/absolute/working/directory')
    parser.add_argument('--threads',type=int,default=1,help='CPU workers for entrance descent')
    parser.add_argument('--gpu',choices=('sieve','q4','q8'),default='sieve')
    mode=parser.add_mutually_exclusive_group()
    mode.add_argument('--prepare-only',action='store_true',help='write plans without using a GPU')
    mode.add_argument('--wait-plans',action='store_true',help='consume separately prepared plans')
    mode.add_argument('--audit',action='store_true',help='only validate existing results')
    main(parser.parse_args())
