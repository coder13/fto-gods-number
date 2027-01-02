"""Count positive-length checkerboard decompositions for an edge target."""
import sys, json, os, functools
from collections import Counter
from pathlib import Path
base=Path(os.environ.get("FTO_DIR", str(Path(__file__).resolve().parents[3])))/"lower/h200"
sys.path.insert(0,str(base))
from global_checker_route import A,B,End
from global_checker_interleaved_fiber import inv,mul,proj
from model import rotations,step,solved
ED=tuple(range(24,36))
I=bytes(range(12))
def build(s):
    e=End(s)
    h=[Counter(e.depth[i::81]) for i in range(81)]
    for c in h:c.pop(0,None)
    return list(zip([proj(p,ED) for p in e.trit], [tuple(sorted(c.items())) for c in h]))
@functools.lru_cache(None)
def polys(x):
    if not x: return ((0,1),)
    v=Counter()
    for i,u in polys(x[:-1]):
        for j,w in x[-1]:
            if i+j<=23:v[i+j]+=u*w
    return tuple(sorted(v.items()))
def halves(A,B):
    d={I:[()]}
    yield d
    for r in (A,B,A):
        f={}
        for g,t in d.items():
            for h,x in r:
                m=mul(g,h)
                if m not in f:f[m]=[]
                f[m].extend([y+(x,) for y in t])
        d=f
        yield d
def main():
    a,b=build(A),build(B)
    print('poly classes',len({x for _,x in a}),len({x for _,x in b}),flush=True)
    h=[list(halves(a,b)),list(halves(b,a))]
    es=json.loads((base/'results/family-wave/edge-distance-projection.json').read_text())
    targets=[es['farthest_edge']]
    for sid in (6,23):
        x=next(v for v in json.loads((base/'center-fibers-audit/four-run-body-panel-manifest.json').read_text())['bodies'] if v['sample']==1 and v['slice']==sid)
        targets.append(''.join('%x'%(v-24) for v in bytes.fromhex(x['body'])[:12]))
    for t in targets:
        trg=bytes(int(c,16) for c in t)
        assert sorted(trg)==list(I)
        ref=[mul(trg,inv(proj(p,ED))) for p in rotations]
        n=11520*369600**2
        hist=Counter({0:int(I in ref)})
        for k in range(1,7):
            rows=Counter()
            for s in (0,1):
                l=k//2
                u,v=h[s][l],h[(s+l)%2][k-l]
                for g,ls in u.items():
                    gi=inv(g)
                    for e in ref:
                        rs=v.get(mul(gi,e))
                        if rs:
                            for p in ls:
                                for q in rs:rows[tuple(sorted(p+q))]+=1
            for p,a0 in rows.items():
                for d,w in polys(p):hist[d]+=w*a0
            print(t,k,sum(rows.values()),sum(hist.values()),sum(hist.values())/n,sum(w for d,w in hist.items() if d<=21)/n,flush=True)
if __name__=='__main__':main()
