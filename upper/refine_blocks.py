"""Extract and retest bounded residual lists in completed depth-ten blocks."""
from argparse import ArgumentParser
from ast import literal_eval
from hashlib import sha256
import os
from pathlib import Path
import re
from struct import unpack_from
import subprocess as sp
import time

from uniform_blocks import BIN, DB, path, block

RECORD = re.compile(r'slot (\d+) refine words (\d+) oriented pairs (\d+) lift tests (\d+) '
                    r'unresolved pairs (\d+) unresolved triples (\d+) per orientation (\[.*\])')


def call(i,limit,remote):
    src,fast=path(i,'plans'),path(i,'fast')
    capture=path(i,'pairs')
    if remote:
        host,directory=remote.split(':',1)
        if not re.fullmatch(r'[a-zA-Z0-9_.@-]+',host) or host.startswith('-'):
            raise ValueError('invalid remote host')
        if not re.fullmatch(r'/[a-zA-Z0-9_./-]+',directory):
            raise ValueError('invalid remote directory')
        sp.run(['scp','-q',fast,remote+'/'],check=True)
        digest=sha256(src.read_bytes()).hexdigest()
        cmd=(f'cd {directory} && echo "{digest}  {src.name}" | sha256sum -c - >/dev/null'
             f' && ./stream {src.name} capture {fast.name} {limit} {capture.name} >/dev/null'
             f' && sha256sum {capture.name}')
        result=sp.check_output(['ssh',host,cmd],text=True).split()
        sp.run(['scp','-q',remote+'/'+capture.name,path(i,'temp')],check=True)
        assert result==[sha256(path(i,'temp').read_bytes()).hexdigest(),capture.name]
    else:
        sp.run(['./sieve',src,'capture',fast,str(limit),path(i,'temp')],check=True,
               stdout=sp.DEVNULL)
    path(i,'temp').replace(capture)
    with path(i,'refining').open('w') as out, path(i,'progress').open('w') as err:
        sp.run([BIN,'--db',DB,'--pairs',capture],stdout=out,stderr=err,check=True,
               env=dict(os.environ,RAYON_NUM_THREADS='1'))
    path(i,'refining').replace(path(i,'refined'))


def ledger(dest, data, compare):
    # A concurrent reader may take the presence of the final path as a
    # completion marker. In replay mode never rewrite the original evidence.
    encoded = data.encode()
    if compare:
        assert dest.read_bytes() == encoded, dest
        return
    tmp = dest.with_suffix(dest.suffix+'.writing')
    tmp.write_bytes(encoded)
    tmp.replace(dest)


def validate(i,limit,*,path=path,slots=None,family='short',failures=78975,cap=20,compare=False):
    if slots is None:
        slots=block(i)
    fast=path(i,'fast').read_bytes()
    plans=path(i,'plans').read_bytes()
    data=path(i,'pairs').read_bytes()
    report=path(i,'refined').read_bytes()
    output=report.decode().splitlines()
    assert output.pop(0)==f'{family} union {failures} inverse corners 11520 setup omitted'
    counts=[tuple(map(int,s.split())) for s in fast.splitlines()]
    assert [x[0] for x in counts]==slots
    magic,size,m=unpack_from('<III',plans)
    assert (magic,size,m)==(0x31534c50,len(counts),failures)
    pos=12+m*4+960*12
    magic,size,m=unpack_from('<III',data)
    assert (magic,size,m)==(0x31525053,len(output)//2,failures)
    ptr=12
    passed,missing=[],[]
    k=total=checks=tried=good=0
    for slot,n,left in counts:
        assert unpack_from('<II',plans,pos)==(slot,n)
        assert n<=cap and ((n==0 and left==-1) or (n>0 and 0<=left<=960*m))
        pos+=8+12*n
        if left==0:
            passed.append(slot)
            continue
        if not 0<left<=limit:
            missing.append((slot,n,left,-1))
            continue
        assert unpack_from('<III',data,ptr)==(slot,n,left)
        ptr+=12
        assert data[ptr:ptr+12*n]==plans[pos-12*n:pos]
        ptr+=12*n+4*left
        prefix=f'slot {slot} distinct {family} D '
        assert output[k].startswith(prefix) and min(cap,int(output[k][len(prefix):]))==n
        r=RECORD.fullmatch(output[k+1])
        assert r,output[k+1]
        key,words,orient,lifts,remain,triples=map(int,r.groups()[:-1])
        hist=literal_eval(r[7])
        assert key==slot and words>=n and orient==12*left
        assert 0<=remain<=orient and remain<=triples<=81*remain
        assert len(hist)==12 and sum(hist)==triples and all(0<=h<=81*left for h in hist)
        k+=2
        total+=left
        checks+=lifts
        tried+=1
        if triples==0:
            good+=1
            passed.append(slot)
        else:
            missing.append((slot,n,left,triples))
    assert ptr==len(data) and pos==len(plans) and k==len(output)
    assert len(passed)+len(missing)==len(counts)
    ledger(path(i,'passed'),''.join(f'{s}\n' for s in passed),compare)
    ledger(path(i,'open'),''.join(' '.join(map(str,row))+'\n' for row in missing),compare)
    print(i,'tried',tried,'fixed pairs',total,'lift tests',checks,'additional',good,
          'passed',len(passed),'open',len(missing),'pairs sha256',sha256(data).hexdigest(),
          'refinement sha256',sha256(report).hexdigest(),flush=True)
    return len(counts),len(passed),tried,good


if __name__=='__main__':
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('--first',type=int,default=0)
    parser.add_argument('--until',type=int,required=True)
    parser.add_argument('--limit',type=int,default=10000)
    parser.add_argument('--remote')
    parser.add_argument('--wait', action='store_true',help='wait for the matching .fast file')
    parser.add_argument('--audit',action='store_true')
    args=parser.parse_args()
    assert 0<=args.first<args.until and args.limit>0
    sums=[0]*4
    for i in range(args.first,args.until):
        if not args.audit:
            while args.wait and not path(i,'fast').exists():
                time.sleep(10)
            for attempt in range(4):
                try:
                    call(i,args.limit,args.remote)
                    break
                except sp.CalledProcessError as err:
                    if not args.remote or err.cmd[0] not in ('ssh','scp') or err.returncode != 255 or attempt == 3:
                        raise
                    time.sleep(15)
        sums=[x+y for x,y in zip(sums,validate(i,args.limit))]
    n,done,count,extra=sums
    print('slots',n,'passed',done,'open',n-done,'exact checks',count,'additional',extra)
