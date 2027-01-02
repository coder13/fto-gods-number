"""Bounded single-worker repairs for a hash-indexed panel complement."""
from pathlib import Path
from hashlib import sha256
from time import perf_counter
import sys,subprocess
from extend23 import check
from model import require
root=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(root/'upper/construct23'))
from singletons import stickers,normalize
from convert import move
def run(inp,out,ms):
    targets=[]
    for l in inp.read_text().splitlines():
        h,r=l.split()
        x=bytes.fromhex(r)
        require(sha256(x).hexdigest()==h,'id')
        targets.append(x)
    require(len(set(targets))==len(targets),'duplicate')
    start=perf_counter()
    with (out.with_suffix('.tsv')).open('x') as hits, out.with_suffix('.left').open('x') as left:
        with subprocess.Popen([root/'upper/target/release/target-cpu',root/'data/upper/local-tables','1',str(ms)],stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True) as p:
            require(p.stdout.readline().strip()=='ready','solver')
            print('setup',perf_counter()-start,flush=True)
            for x in targets:
                t=perf_counter()
                s,back=normalize(stickers(x))
                print(s,file=p.stdin,flush=True)
                echo,w=p.stdout.readline().rstrip('\n').split('\t')
                require(echo==s,'echo')
                h=sha256(x).hexdigest()
                if w:
                    v=[move(back[m]) for m in w.split()]
                    check(x,v)
                    print(x.hex(),''.join(format(m,'x') for m in v),sep='\t',file=hits,flush=True)
                else:print(h,x.hex(),sep='\t',file=left,flush=True)
                print(h,len(v) if w else 0,perf_counter()-t,flush=True)
            p.stdin.close()
            require(p.wait()==0,'exit')
    print('elapsed',perf_counter()-start)
if __name__=='__main__':run(Path(sys.argv[1]),Path(sys.argv[2]),int(sys.argv[3]))
