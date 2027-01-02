"""Direct projected-action control for the segment DP at short prices."""
from pathlib import Path
from itertools import product
import json,subprocess,tempfile
from global_checker_segment_supply import prepare
from global_checker_interleaved_projection import quotient,norm
from global_checker_interleaved_fiber import act,proj
from global_checker_guard_slice_seeds import ROOT,S
from global_checker_route import A,B,End
from model import moves,solved

def main():
    ends=[End(A),End(B)];results=[]
    with tempfile.TemporaryDirectory(prefix='fto-segment-audit-') as td:
        exe=str(Path(td)/'count')
        subprocess.run(['c++','-O2','-std=c++17',str(ROOT/'global_checker_segment_supply.cpp'),
                        '-o',exe],check=True)
        for side in (0,1):
            data,_=prepare(side,ends,1)
            raw=subprocess.run([exe],input=data,text=True,capture_output=True,
                               check=True,timeout=30).stdout
            actual={(int(a),int(p),int(u),int(b)):int(n)
                    for a,p,u,b,n in (line.split() for line in raw.splitlines())}
            _,index,_,chosen,_=quotient(side)
            parts=sorted(index);rank={x:i for i,x in enumerate(parts)}
            goal=norm(bytes(solved[i] for i in S[side]))
            root=rank[goal];hit=[index[x] in chosen for x in parts]
            pm=[proj(m,S[side]) for m in moves]
            nxt=[[rank[norm(act(x,p))] for p in pm] for x in parts]
            def walk(x,word):
                for m in word:x=nxt[x][m]
                return x
            checked=0
            for first in (0,1):
                one=lambda s:[m for m in range(16) if (0 if m%8 in A else 1)==s]
                h1=[()]+[(m,) for m in one(first)]
                h2=[()]+[(m,) for m in one(1-first)]
                for u in (0,2,3):
                    seams=[()] if u==0 else [
                        w for w in product(range(16),repeat=u)
                        if w[0] in one(1-first) and w[-1] in one(first)
                        and all(x%8!=y%8 for x,y in zip(w,w[1:]))]
                    for p in (0,1):
                        prefixes=[()] if p==0 else [(m,) for m in range(16)]
                        n=0
                        for pre in prefixes:
                            for a in h1:
                                y=walk(root,pre+a)
                                for w in seams:
                                    z=walk(y,w)
                                    for b in h2:n+=hit[walk(z,b)]
                        assert n==actual[first,p,u,21]==actual[first,p,u,23],(
                            side,first,p,u,n,actual[first,p,u,21])
                        checked+=1
            results.append(dict(side=side,comparisons=checked))
    out=dict(max_factor_price=1,prefix_max=1,seam_max=3,results=results,
             scope='Independent direct enumeration on unquotiented projected partitions; '
                   'checks restricted prices and lengths only.')
    (ROOT/'results/global-checker-segment-supply-audit.json').write_text(json.dumps(out,indent=2)+'\n')
    print(out)
if __name__=='__main__':main()
