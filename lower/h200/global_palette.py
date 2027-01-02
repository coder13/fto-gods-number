"""Build and test a separate unmerged, multi-assignment search from engine.cu."""
import argparse
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory
from time import perf_counter

from extend23 import check
from model import frames, play, require, solved, tables, undo
from palette_ledger import PaletteLedger,N
from run import parse

HERE=Path(__file__).resolve().parent
SOURCE='80a3aa3027369dc3c70fc8b7dfd2e17c1719273e68247d1d30ee2c88ff58e0a8'
HASH=r"""
// A valid centre row has labels 12..19, three each. Assign 1..8 by
// first appearance. Collisions can only admit extra filter probes.
struct EqualityHash {
    U names=0, next=1;
    L h=0;
    HD void add(U color) {
        U shift=4*(color-12);
        U digit=(names>>shift)&15u;
        if(!digit){digit=next++;names|=digit<<shift;}
        h=31*h+digit;
    }
};
"""
GOAL=r"""for (U i=1; i<12; ++i) if (t.frame[f].a[i]!=x.a[i]) return -1;
    for (U j=12; j<36; j+=3)
        if(x.a[j]!=x.a[j+1] || x.a[j]!=x.a[j+2]) return -1;"""


def change(text,old,new,num=1):
    require(text.count(old)==num,'unexpected engine fragment '+old[:50])
    return text.replace(old,new)


def source(shared,bench=False):
    data=(HERE/'engine.cu').read_bytes()
    require(sha256(data).hexdigest()==SOURCE,'review engine revision')
    s=data.decode()
    if shared:
        s=change(s,'for (U i=1; i<36; ++i) if (t.frame[f].a[i]!=x.a[i]) return -1;',GOAL)
        s=change(s,'HD L key(',HASH+'\nHD L key(')
        s=change(s,'L h=0;\n            for (U','EqualityHash hash;\n            for (U',2)
        s=change(s,'h=31*h + b.col.a[image(a,x.a,b.pos.a[z])];','hash.add(b.col.a[image(a,x.a,b.pos.a[z])]);')
        s=change(s,'h=31*h+image(a,x.a,j);','hash.add(image(a,x.a,j));')
        s=change(s,'L v=mix(h);','L v=mix(hash.h);',2)
        # A corner-only merge would lose colour assignments. No unreviewed
        # first-turn pruning or unchecked body switches in this variant.
        s=change(s,'check(argc>=9 && argc<=12,','check(argc==9,')
        s=change(s,'    s.partition(root,0);','''    for(U j=0;j<12;j++)check(root.s.a[j]<12,"edge");
    for(U j=12;j<36;j++)check(root.s.a[j]>=12 && root.s.a[j]<20,"centre");
    std::cout<<"palette-v1"<<std::endl;
    s.partition(root,0);''')
    if bench:
        s,sep,_=s.partition('int main(int argc,char** argv) try')
        require(sep,'missing driver')
        s+='\n#include "global_palette.hpp"\n'
    return s


def slot_for_hit(ledger,f,solution,depth):
    require(0<=f<12 and len(solution)<=depth,'bad hit')
    x=play(frames[f],undo(solution))
    slot=ledger.slot(x)
    require(check(x,solution,depth)==frames[f],'dual replay')
    ledger.offer(x,solution)
    return slot


def audit(lines,ledger,shared,depth,n,repeat):
    stream=iter(lines)
    stages=[]
    for _ in range(repeat):
        hits=Counter()
        levels=[0]*(depth-2)
        for k in range(n):
            require(next(stream)==f'body {k}' and next(stream)=='begin 0 0 208 208','bad start')
            size=0
            for line in stream:
                tag,*info=line.split()
                if tag=='done':
                    shard,total,*counts=map(int,info)
                    require(shard==0 and total==size and len(counts)==len(levels),'incomplete group')
                    levels=[x+y for x,y in zip(levels,counts)]
                    break
                require(tag=='hit' and len(info)==2,'unmerged successes required')
                f,w=info
                slot=slot_for_hit(ledger,int(f),parse(w),depth)
                require(shared or slot//N==k,'wrong assignment')
                hits[slot,int(f),w]+=1
                size+=1
            else:raise ValueError('truncated')
        stages.append((hits,levels))
    require(not list(stream) and all(x==stages[0] for x in stages),'unstable repeated scan')
    return stages[0]


def benchmark(depth,radius,fast,repeat,scramble):
    require(0<=radius<=6 and radius+2<depth<=23 and 1<=repeat<=500,'test settings')
    x=play(solved,parse(scramble))
    require(len(parse(scramble))<=depth,'control depth')
    ledger=PaletteLedger(x[24:])
    require(all(all(len(set(f[j:j+3]))==1 for j in range(36,60,3)) for f in frames),'frame triples')
    result=dict(depth=depth,radius=radius,fast=fast,scramble=scramble,repeat=repeat)
    with TemporaryDirectory() as tmp:
        root=Path(tmp)
        (root/'model').write_bytes(tables())
        (root/'roots').write_bytes(b''.join(bytes(c-24 for c in ledger.body(k)) for k in range(576)))
        for shared in (True,False):
            file=root/'bench.cpp'
            file.write_text(source(shared,True))
            exe=root/'bench'
            subprocess.run(['c++','-std=c++17','-march=native','-O3','-I',HERE,file,'-o',exe],check=True)
            n=1 if shared else 576
            p=subprocess.run([exe,str(depth),str(radius),str(int(fast)),str(n),str(repeat)],
                             cwd=root,text=True,capture_output=True)
            require(p.returncode==0,p.stderr[-500:])
            times=[float(l.split()[1]) for l in p.stderr.splitlines() if l.startswith('search ')]
            setup,=[float(l.split()[1]) for l in p.stderr.splitlines() if l.startswith('prepare ')]
            require(len(times)==repeat,'timing count')
            current=PaletteLedger(x[24:])
            start=perf_counter()
            hits,levels=audit(p.stdout.splitlines(),current,shared,depth,n,repeat)
            elapsed=perf_counter()-start
            require(current.covered(current.slot(x)),'missing control')
            if shared:
                expected=hits,current.mask
            else:
                require((hits,current.mask)==expected,'shared and individual scans disagree')
            result['shared' if shared else 'separate']=dict(setup=setup,search=times,
                audit=round(elapsed,6),expanded=levels,hits=sum(hits.values()),
                positions=current.total,assignments=sum(c>0 for c in current.counts),
                digest=sha256(repr(sorted(hits.items())).encode()).hexdigest())
    return result


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--emit',type=Path)
    p.add_argument('--depth',type=int,default=7)
    p.add_argument('--radius',type=int,default=4)
    p.add_argument('--repeat',type=int,default=2)
    p.add_argument('--fast',action='store_true')
    p.add_argument('--scramble',default='57a4ad9')
    a=p.parse_args()
    if a.emit:
        with a.emit.open('x') as f:f.write(source(True))
    else:print(json.dumps(benchmark(a.depth,a.radius,a.fast,a.repeat,a.scramble),indent=2))
