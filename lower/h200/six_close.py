"""Complete one common body from sampled representatives and CPU witnesses.

A missing word fails certification. The final file uses the same independently
replayable format as every other complete family.
"""
import argparse
import gzip
from pathlib import Path
from collections import Counter
from cpu_assist import checked, helper, position
from inverse_six_test import conjugate, transfer
from ledger import verify
from model import corner_tree, require
from order_six import audit, fmt, realize
from six_collect import example, orbits, reversals

def main():
    a=argparse.ArgumentParser(description=__doc__)
    a.add_argument('files',type=Path,nargs='+')
    a.add_argument('--state',type=bytes.fromhex,default=example())
    a.add_argument('--cpu',type=Path,help='write new CPU words to a fresh TSV')
    a.add_argument('--ms',type=int,default=3000)
    a.add_argument('--threads',type=int,default=2)
    a.add_argument('--ledger',type=Path)
    args=a.parse_args()
    t=args.state
    cs=sorted(corner_tree())
    q=[c+t[24:] for c in cs]
    reps=orbits(t,cs)
    sizes=Counter(r for r,p in reps)
    links=reversals(t,q,reps)
    print('orbits',len(sizes),'inverse pairs',sum(i<j for i,(j,_) in links.items()))
    got={}
    def add(i,w):
        require(i in sizes,'not a representative')
        if i not in got or len(got[i])>len(w):got[i]=w
        if i in links:
            j,v=transfer(q,i,w,links[i])
            if j not in got or len(got[j])>len(v):got[j]=v
    for path in args.files:
        words=audit(q,path.read_text().splitlines())
        for i,w in words.items():add(i,w)
        print(path,'rows',len(words),'union',len(got),'missing',len(sizes)-len(got),flush=True)
    if args.cpu and len(got)<len(sizes):
        root=Path(__file__).resolve().parents[2]
        base=realize(t)
        with args.cpu.open('x') as out,helper(root/'upper/target/release/target-cpu',
                root/'data/upper/local-tables',args.threads,args.ms) as proc:
            require(proc is not None and proc.stdout.readline()==b'ready\n','CPU init')
            for i in sorted(sizes.keys()-got.keys(),key=lambda i:(sizes[i],i)):
                if i in got:continue
                key=cs[i].hex()
                raw=position(base,key)
                proc.stdin.write((raw+'\n').encode())
                proc.stdin.flush()
                echo,word=proc.stdout.readline().rstrip(b'\n').decode().split('\t')
                require(echo==raw,'CPU response')
                if not word:continue
                w=checked(base,key,raw,word)[key]
                add(i,w)
                print(f'{i}\t{q[i].hex()}\t{fmt(w)}',file=out,flush=True)
    missing=sizes.keys()-got.keys()
    print('missing',len(missing),Counter(sizes[i] for i in missing),'rows covered',sum(sizes[i] for i in got))
    if args.ledger:
        require(not missing,'incomplete family')
        lines=['FTO1 '+t[24:].hex()]
        for r,p in reps:
            rename=conjugate(bytes(p.index(j) for j in range(60)))
            lines.append(fmt([rename[m] for m in got[r]]))
        data=gzip.compress(('\n'.join(lines)+'\n').encode(),mtime=0)
        print(verify(-1,data))
        with args.ledger.open('xb') as f:f.write(data)

if __name__=='__main__':main()
