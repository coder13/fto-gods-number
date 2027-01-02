"""Recompute upper bounds on visible states reachable by checkerboard runs.

With --build, regenerate gradient counts from the 60-site permutations in
the FTO repository and check against a shallow independent brute force.
Without --build, only the saved gradients.txt and Python stdlib are needed.
"""
from collections import Counter, defaultdict
from pathlib import Path
from functools import lru_cache
import json, os, subprocess, sys, tempfile
HERE = Path(__file__).resolve().parent
D = 23
N = 31408133379194880000000
F = ((0,1,2,5),(3,4,6,7))
H = [0,8,48,288,1728,9896,51808,220111,480467,166276,2457,32]
if '--build' in sys.argv:
    root = Path(os.environ.get("FTO_DIR",str(Path(__file__).resolve().parents[3])))
    sys.path.insert(0,str(root/'lower/h200'))
    from model import moves, step, identity
    with tempfile.TemporaryDirectory(dir=HERE) as tmp:
        exe=Path(tmp)/'gradients'
        subprocess.run(['c++','-std=c++17','-O3',str(HERE/'gradients.cpp'),'-o',str(exe)],check=True)
        data=' '.join(map(str,b''.join(moves)))
        result=subprocess.check_output([str(exe)],input=data,text=True)
        (HERE/'gradients.txt').write_text(result)
raw=defaultdict(list)
for line in (HERE/'gradients.txt').read_text().splitlines():
    s,d,t,k,l,r,n=map(int,line.split())
    raw[s,d,t,k].append((l,r,n))
for s in (0,1):
    for t in F[1-s]:
        for k in F[s]:
            for d in range(1,12):
                assert sum(n for l,r,n in raw[s,d,t,k])==H[d]
# The two signs on an axis are a and a^-1. The opposite face is recovered
# from the singleton Y profile: exactly two moves with nonpositive shifts.
opp={}
for s in (0,1):
    for t in F[1-s]:
        for k in F[s]:
            assert sum(n for l,r,n in raw[s,1,t,k] if l!=8)==2
            if all((l==8)==(r==15) for l,r,n in raw[s,1,t,k]):
                assert t not in opp
                opp[t]=k
assert len(opp)==8 and all(opp[opp[x]]==x for x in opp)
if '--build' in sys.argv:
    for x in range(8):
        assert [y for y in F[int(x in F[0])] if step(moves[x],moves[y])==step(moves[y],moves[x])]==[opp[x]]

def allowed(ctx,left,mode):
    if ctx is None or mode=='raw':return True
    for u,v in zip(divmod(ctx,4),divmod(left,3)):
        dy=v-1
        if mode=='first':
            if dy<0:return False
            continue
        dx=(-1,0,0,1)[u]
        if dx+dy<0 or (dx+dy==0 and (dx>0 or u==1)):return False
    return True

@lru_cache(None)
def transition(s,t,ctx,mode):
    # From an unconstrained start or from a singleton s_0 preceded by X.
    # Emit Y of length >=2 followed optionally by a specific singleton,
    # retaining X=Y's right shifts for the next sandwich. For bare Y,
    # count just once using a fixed outgoing probe face k.
    short=Counter()
    long=Counter()
    if t is None:t=F[1-s][0]
    for d in range(2,12):
        for k in F[s]:
            for l,r,n in raw[s,d,t,k]:
                if not allowed(ctx,l,mode):continue
                if k==F[s][0]:short[d]+=n
                long[d+1,opp[k],r]+=2*n
    return short,long

def compute(mode):
    # Level q entries specify cost, side of next run, preceding singleton
    # (None means previous run length >=2 or root), and right-shift profile.
    q=[Counter() for _ in range(D+2)]
    for s in (0,1):q[0][0,s,None,None]=1
    ans=[Counter() for _ in range(D+1)]
    ans[0][0]=1
    for k in range(D+1):
        for (d,s,t,ctx),w in q[k].items():
            if k:ans[k][d]+=w
            if d>=D:continue
            short,long=transition(s,t,ctx,mode)
            for a,n in short.items():
                if d+a<=D:q[k+1][d+a,1-s,None,None]+=w*n
            for (a,u,r),n in long.items():
                if d+a<=D:q[k+2][d+a,s,u,r]+=w*n
            if k==0 or t is not None:
                # All consecutive opposing singletons can be commuted.
                # If k+1>=3 this merges previous runs. With exactly two
                # singletons keep only A,B, and never append further.
                for u in F[s]:
                    if mode!='raw' and t is not None and u==opp[t]:
                        if k==1 and s==1:ans[2][2]+=2*w
                        continue
                    q[k+1][d+1,1-s,u,15 if k else None]+=2*w
    return ans

def upto(ans,k,d):
    return sum(n for c in ans[:k+1] for j,n in c.items() if j<=d)

def validate(ans,raw_ans):
    p=Counter({0:1})
    for k in range(1,D+1):
        p=Counter({d:sum(p[d-j]*H[j] for j in range(1,min(d,11)+1)) for d in range(1,D+1)})
        assert all(2*p[d]==raw_ans[k][d] for d in range(D+1))
    # Independent direct 16-ary enumeration through four turns. Compare
    # all budgets and all run caps, keeping complete labelled permutations.
    if '--build' not in sys.argv:return
    seen=[set() for _ in range(5)]
    def visit(g,d,s,k):
        seen[k].add(g)
        if d==bound:return
        for i,m in enumerate(moves):
            t=int(i%8 in F[1])
            visit(step(g,m),d+1,t,k+(s!=t))
    for bound in range(5):
        visit(identity,0,None,0)
        for k in range(bound+1):
            actual=len(set().union(*seen[:k+1]))
            assert actual<=upto(ans,k,bound),(bound,k,actual,upto(ans,k,bound))

a={m:compute(m) for m in ('raw','first','slide')}
validate(a['slide'],a['raw'])
rows=[]
for v in (21,23):
    for k in range(3,11):
        counts={m:upto(t,k,v) for m,t in a.items()}
        assert counts['slide']<=counts['first']<=counts['raw']
        rows.append(dict(turns=v,runs=k,counts=counts,percent={m:round(100*n/N,9) for m,n in counts.items()}))
print(json.dumps(dict(universe=N,rows=rows,scope="Upper bounds on positions reachable within the stated runs and turns. Counts above the universe are vacuous."),indent=2))
