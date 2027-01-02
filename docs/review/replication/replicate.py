"""Frozen test on Pi's slice 4/sample 1 and the weakest six-run panel body."""
from pathlib import Path
import sys, subprocess, gzip, time, json, hashlib
root=Path(__file__).resolve().parent.parent
sys.path.insert(0,str(root/'tail'))
from setup import *
from model import frames
from extend23 import check,rename
from collections import Counter
from audit_rows import native_end,corners
def cases():
    for r in json.loads((root/'panel/manifest.json').read_text())['bodies']:
        if r['slice'] not in (4,20) or r['sample']!=1:continue
        name=str(r['slice']);target=bytes(24)+bytes.fromhex(r['body'])
        yield name,target,23,(),2
        for a in range(16):yield name,target,23,(a,),int(a%8 in B)
        for a,b in product(range(16),repeat=2):
            if allow[16*a+b]:yield name,target,23,(a,b),int(a%8 in B)
def decode(s):return [int(c,16) for c in s]
def encode(w):return ''.join(format(m,'x') for m in w)
if __name__=='__main__':
    t0=time.monotonic();L=list(cases());assert len(L)==450
    if '--build' in sys.argv:
        emit(L)
        subprocess.run(['../tail/edges'],check=True)
        subprocess.run(['../tail/join',*map(str,range(len(L)))],check=True)
        print('Build seconds',time.monotonic()-t0,flush=True)
    ends=End(A),End(B);cs=sorted(corners());ids={c:i for i,c in enumerate(cs)}
    rows=[];todo=[]
    for name in ('4','20'):
        best={}; stages=[]
        for k,(s,x,cap,w,side) in enumerate(L):
            if name!=s:continue
            body=x[24:]
            for l in open(str(k)+'.tsv'):
                u,f,d,*tr=map(int,l.split())
                assert (u==side or side==2) and d+len(w)<=23 and len(tr)==12
                seq=sum((ends[(u+j)%2].path(81*c+a) for j,(a,c) in enumerate(zip(tr[:6],tr[6:]))),[])
                y=play(step(native_end(solved,seq),rotations[f]),w)
                assert y[24:]==body and len(seq)==d
                i=ids[y[:24]]
                if i not in best or len(best[i])>d+len(w):
                    best[i]=list(undo(w))+rename(rotations[f],undo(seq))
                    assert play(y,best[i]) in frames
            if k%225 in (0,16,224):
                stages.append([sum(len(v)<=j for v in best.values()) for j in (21,22,23)])
                if k%225==0:
                    ref={int(i):len(v) for a,i,v in (l.split() for l in gzip.open('../panel/witnesses.tsv.gz','rt')) if a==name+'/1'}
                    assert ref=={i:len(v) for i,v in best.items()}
        holes=sorted(set(range(11520))-set(best))
        for p in sorted(Path('.').glob('repair-*.jsonl')):
            for r in map(json.loads,p.read_text().splitlines()):
                if r['name']==name and r.get('word'):
                    i=r['index'];assert i in holes and bytes.fromhex(r['state'])==cs[i]+body
                    best[i]=decode(r['word'])
        raw=[]
        for i,c in enumerate(cs):
            y=c+body
            if i not in best:
                todo.append([name,i,y.hex()]);continue
            v=best[i];check(y,v,23)
            raw.append(f'{i}\t{y.hex()}\t{encode(v)}\n')
        raw=''.join(raw).encode()
        Path('final-'+name+'.tsv.gz').write_bytes(gzip.compress(raw,mtime=0))
        row=dict(slice=name,body=body.hex(),stages=stages,holes=holes,positive=len(best),hist=dict(sorted(Counter(map(len,best.values())).items())),sha256=hashlib.sha256(raw).hexdigest())
        rows.append(row)
        print(row,time.monotonic()-t0,flush=True)
    Path('summary.json').write_text(json.dumps(rows,indent=2)+'\n')
    Path('todo.json').write_text(json.dumps(todo)+'\n')
