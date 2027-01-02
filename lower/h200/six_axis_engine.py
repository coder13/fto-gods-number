"""Benchmark reproducible axis joins. Sampling never certifies a negative."""
import argparse
from pathlib import Path
from tempfile import TemporaryDirectory
import subprocess
from six_axis_targets import OPTIONS,batch,write_specs
from six_half import parameters
from six_lifts import translate,G,K,inverted
from inverse_six_test import conjugate
from model import play,step,frames,moves,undo,require,solved
from order_six import audit,fmt
from twist_packed import model,decode
from body_census import fixed_edges
from six_group_scan import kmap,identity,half,perm

HERE=Path(__file__).parent
AXES=[(0,7),(1,6),(2,3),(4,5)]
def axis(m):
    return next(i for i,a in enumerate(AXES) if m%8 in a)

def expected(t):
    L,k,H,_,_=half(perm(t))
    sizes=[]
    for rows in (H,L):
        fixed=0
        for p,c in K:
            if kmap(p,c) not in k:continue
            colors=[identity[:24]+bytes(h[c[j]] for j in range(24,36))+identity[36:] for h in rows]
            for a,b in AXES:
                if conjugate(p)[a]%8 not in (a,b):continue
                for u in [identity,moves[a],moves[a+8]]:
                    for v in [identity,moves[b],moves[b+8]]:
                        s=step(step(u,v),p)
                        fixed+=sum(fixed_edges(s,d) for d in colors)
        n,rem=divmod(fixed,9*len(H)*len(k))
        require(not rem,'Burnside denominator')
        sizes.append(n)
    return sizes

def control_tasks(tmp,targets,witness):
    with (tmp/'tasks').open('w') as f:
        print(*expected(next(iter(targets.values()))),file=f)
        if witness is None:return
        rows=[r for p in witness for r in p.read_text().splitlines()]
        q=[None]*(max(targets)+1)
        for i,x in targets.items():q[i]=x
        words=audit(q,rows)
        require(set(words)==set(targets),'wrong controls')
        for i,w in words.items():
            require(len(w)==23,'expected a 23-turn control')
            j=11
            while j and axis(w[j-1])==axis(w[11]):j-=1
            require(j in (10,11),'non-normal central run')
            x=play(targets[i],w[:j])
            print(w[11],*x[24:36],file=f)

def recover_all(targets,raw,cs):
    lines=raw.splitlines()
    require(len(lines)%3==0,'candidate record')
    result=[]
    for j in range(0,len(lines),3):
        tag,labels=lines[j].split(' ',1)
        t=int(tag)
        require(0<=t<len(targets),'candidate target')
        pair=dict(list(targets.items())[t//2*2:t//2*2+2])
        result.append(recover(pair,'\n'.join([f'{t%2} {labels}',*lines[j+1:j+3]]),cs))
    return ''.join(result)

def recover(targets,raw,cs):
    lines=raw.splitlines()
    require(len(lines)%3==0,'truncated hits')
    if not lines:return ''
    q=[None]*(max(targets)+1)
    for i,x in targets.items():q[i]=x
    lifts,active,_=parameters(next(iter(targets.values())))
    actions=[a for j,a in enumerate(G) if active[j]]
    def project(x):
        best=None
        for h in lifts[:4]:
            v=translate(h,x)
            for p,c in actions:
                if c[v[p[24]]]!=24:continue
                y=step(c,step(v,p))
                key=y[24:36],y
                if best is None or key<best:best=key
        return best[1]
    def route(a):
        require(len(a)%13==0 and a,'path shape')
        return [decode(0,a[j+12],[(bytes(a[j:j+12]),None)],cs) for j in range(0,len(a),13)]
    def trace(x,rows):
        require(project(x)==rows[0],'wrong endpoint')
        w=[]
        for v in rows[1:]:
            m=next(j for j,p in enumerate(moves) if project(step(x,p))==v)
            w.append(m);x=step(x,moves[m])
        require(project(x)==project(solved),'path not at origin')
        return x,w
    result=[]
    for j in range(0,len(lines),3):
        tag,a,l,r,*root=map(int,lines[j].split())
        require(tag in (0,1) and 0<=a<4 and 0<=l<9 and 0<=r<9,'labels')
        i=list(targets)[tag]
        x,=route(root)
        def shift(u,v):
            return [face if d==1 else face+8 for face,k in zip(AXES[a],(3,1))
                    if (d:=(v//k-u//k)%3)]
        h,b=trace(play(x,shift(0,l)),route(list(map(int,lines[j+1].split()))))
        k,c=trace(play(translate(q[i],x),shift(0,r)),route(list(map(int,lines[j+2].split()))))
        y=translate(inverted(k),translate(q[i],h))
        p,_=next((p,col) for p,col in G if step(col,step(y,p))==q[i])
        w=[conjugate(p)[m] for m in [*undo(b),*shift(l,r),*c]]
        require(play(q[i],w) in frames,'wrong frame')
        result.append(f'{i}\t{q[i].hex()}\t{fmt(w)}\n')
    audit(q,result)
    return ''.join(result)

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--base',type=int,choices=OPTIONS,default=1089)
    parser.add_argument('--count',type=int,default=16)
    parser.add_argument('--threads',type=int,choices=[1,2],default=2)
    parser.add_argument('--seed',type=int,default=73,help='nonzero for stratified sampling, zero for interval')
    parser.add_argument('--offset',type=int,default=0)
    parser.add_argument('--inward',action='store_true')
    parser.add_argument('--compare',action='store_true')
    parser.add_argument('--sparse',action='store_true')
    parser.add_argument('--ranked',action='store_true')
    parser.add_argument('--wanted',type=int,default=0,help='stop when all selected bits are found')
    parser.add_argument('--low',type=int,choices=[0,1,2],default=2)
    parser.add_argument('--witness',type=Path,nargs='+')
    parser.add_argument('--output',type=Path)
    args=parser.parse_args()
    require(0<=args.count<=50000 and 0<=args.offset<=50000 and 0<=args.seed<2**32,'range')
    if args.ranked:args.seed=0
    require(not(args.offset and args.seed),'offset only applies to intervals')
    require(not args.witness or args.low==2,'23-turn witness needs low=2')
    require(0<=args.wanted<1<<len(OPTIONS[args.base][0]) and not(args.wanted and args.compare),'wanted bits')
    if args.output:args.output.mkdir()
    targets=batch(args.base)
    with TemporaryDirectory() as name:
        tmp=Path(name)
        exe=tmp/'axis'
        subprocess.run(['c++','-std=c++17','-O3','-march=native','-pthread',HERE/'six_axis_engine.cpp','-o',exe],check=True)
        _,cs=model(tmp)
        write_specs(tmp,cs,targets)
        control_tasks(tmp,targets,args.witness)
        cmd=[exe,*map(str,(args.threads,args.low,args.count,args.seed,args.offset,int(args.inward),int(args.ranked),args.wanted,int(args.sparse),int(args.compare)))]
        proc=subprocess.Popen(cmd,cwd=tmp,stdout=subprocess.PIPE,text=True)
        log=[]
        for line in proc.stdout:
            print(line,end='',flush=True);log.append(line)
        require(proc.wait()==0,'worker failed')
        raw=(tmp/'matches').read_text()
        if args.output:
            for f in ['times.tsv','matches','tasks']:
                (args.output/f).write_bytes((tmp/f).read_bytes())
            (args.output/'run.log').write_text(''.join(log))
        words=recover_all(targets,raw,cs)
        if args.witness:require(len(words.splitlines())==len(targets),'missing control')
        if args.output:(args.output/'words.tsv').write_text(words)
        print(words)

if __name__=='__main__':main()
