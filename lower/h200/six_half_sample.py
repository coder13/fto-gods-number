"""K0 sampler and direct full-row recovery. Candidate paths need both audits."""
from pathlib import Path
from tempfile import TemporaryDirectory
import argparse,subprocess
from six_half import write,CASES,PAIRS,parameters
from six_lifts import G,translate,inverted
from model import step,identity,moves,frames,require,undo,play
from inverse_six_test import conjugate
from twist_packed import model,decode
from order_six import audit,fmt

def register(base,q=None):
    """Bind a new reversible base and its flip to the queue when requested."""
    if base in PAIRS:return
    from order_six import targets
    from six_supergroup import D
    if q is None:q=targets()
    require(0<=base<len(q),'base out of range')
    t=q[base]
    u=step(t,D)
    i=q.index(u)
    first,active,counts=parameters(t)
    other,active2,counts2=parameters(u)
    require(first[:4]==other[:4] and [step(x,D) for x in first[4:]]==other[4:]
            and active==active2 and counts==counts2,'incompatible pair')
    PAIRS[base]=i
    CASES[base]=t
    CASES[i]=u

def recover(base,path,cs):
    register(base)
    q=[None]*(max(CASES)+1)
    for i,v in CASES.items():q[i]=v
    lifts,active,_=parameters(q[base])
    # Canonicalize edge before payload. Only visit minimum first edges.
    actions=[(p,c) for j,(p,c) in enumerate(G) if active[j]]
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
    def route(line):
        a=list(map(int,line.split()))
        require(len(a)%13==0,'truncated path')
        require(all(sorted(a[j:j+12])==list(range(24,36)) and 0<=a[j+12]<(len(cs)<<48)
                    for j in range(0,len(a),13)),'invalid half-graph coordinate')
        return [decode(0,a[j+12],[(bytes(a[j:j+12]),None)],cs) for j in range(0,len(a),13)]
    def trace(x,rows):
        require(project(x)==rows[0],'wrong translation')
        w=[]
        for y in rows[1:]:
            m=next(i for i,t in enumerate(moves) if project(step(x,t))==y)
            x=step(x,moves[m])
            w.append(m)
        return x,w
    lines=path.read_text().splitlines()
    require(len(lines)%3==0,'truncated hit')
    result=[]
    for j in range(0,len(lines),3):
        require(lines[j] in ('0','1'),'invalid flip label')
        i=(base,PAIRS[base])[int(lines[j])]
        x,y=map(route,lines[j+1:j+3])
        require(len(x)==12 and len(y)==13,'route lengths')
        h,a=trace(x[0],x)
        k,b=trace(translate(q[i],x[0]),y)
        source=translate(inverted(k),translate(q[i],h))
        p,c=next((p,c) for p,c in G if step(c,step(source,p))==q[i])
        w=[conjugate(p)[m] for m in [*undo(a),*b]]
        require(play(q[i],w) in frames,'bad ordinary recovery')
        result.append(f'{i}\t{q[i].hex()}\t{fmt(w)}\n')
    audit(q,result)
    return ''.join(result)

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('dest',type=Path)
    parser.add_argument('base',type=int)
    parser.add_argument('--take',type=int,default=128)
    parser.add_argument('--skip',type=int,default=0)
    parser.add_argument('--threads',type=int,choices=(1,2),default=2)
    parser.add_argument('--prune',action='store_true',help='canonicalize internal commuting turns in streamed paths')
    parser.add_argument('--base-only',action='store_true',help='omit companion and stop after the base has a word')
    args=parser.parse_args()
    require(args.take>0 and args.skip>=0,'bad sample range')
    register(args.base)
    args.dest.mkdir()
    with TemporaryDirectory() as name:
        tmp=Path(name)
        exe=tmp/'search'
        subprocess.run(['c++','-std=c++17','-O3','-march=native','-pthread',Path(__file__).with_suffix('.cpp'),'-o',exe],check=True)
        _,cs=model(tmp)
        write(tmp,cs,CASES[args.base])
        with (args.dest/'run.log').open('x') as f:
            proc=subprocess.Popen([exe,str(args.threads),str(args.skip),str(args.take),*(['--prune'] if args.prune else []),*(['--base-only'] if args.base_only else [])],cwd=tmp,stdout=subprocess.PIPE,text=True)
            for line in proc.stdout:
                print(line,end='',flush=True);print(line,file=f,end='',flush=True)
            require(proc.wait()==0,'worker failed')
        raw=args.dest/'matches'
        raw.write_bytes((tmp/'matches').read_bytes())
        words=recover(args.base,raw,cs)
        (args.dest/'words.tsv').write_text(words)
        print(words)

if __name__=='__main__':main()
