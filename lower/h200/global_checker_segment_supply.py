"""Costed center-projection bound for p H_first u H_second.

The prefix is trace normalized. A nonempty seam is normalized by absorbing
its first/last moves into the neighboring factors when possible. We keep
all remaining words with no consecutive same face, starting on the second
board and ending on the first. Counts are tuples, not distinct positions.
"""
from collections import Counter
from pathlib import Path
from time import monotonic
import io,json,subprocess,tempfile
from global_checker_interleaved_projection import quotient,norm
from global_checker_interleaved_fiber import act,hist,proj
from global_checker_guard_slice_seeds import ROOT,S
from global_checker_route import A,B,End
from model import allow,moves,solved

def pack(x):
    return sum(v<<(2*i) for i,v in enumerate(x))

def prepare(side,ends,max_price=11):
    reps,index,initial,chosen,nparts=quotient(side)
    parts=sorted(index);ix={x:i for i,x in enumerate(parts)}
    pm=[proj(m,S[side]) for m in moves]
    rows=[[ix[norm(act(x,p))] for p in pm] for x in parts]
    initial_x=norm(bytes(solved[i] for i in S[side]))
    assert index[initial_x]==initial
    out=io.StringIO()
    def line(xs):out.write(' '.join(map(str,xs))+'\n')
    line((len(parts),len(reps),ix[initial_x]))
    for x,m in zip(parts,rows):line((pack(x),index[x],*m))
    line(int(i in chosen) for i in range(len(reps)))
    line(allow)
    board=[0 if m%8 in A else 1 for m in range(16)]
    line(board)
    for end in ends:
        h={p:[n if d<=max_price else 0 for d,n in enumerate(v)]
           for p,v in hist(end,S[side]).items()}
        h={p:v for p,v in h.items() if any(v)}
        line((len(h),))
        for p,counts in h.items():line((*p,*counts))
    return out.getvalue(),24*nparts

def main():
    t=monotonic();ends=[End(A),End(B)];rows=[]
    with tempfile.TemporaryDirectory(prefix='fto-segment-supply-') as td:
        exe=str(Path(td)/'count')
        subprocess.run(['c++','-O3','-std=c++17',str(ROOT/'global_checker_segment_supply.cpp'),
                        '-o',exe],check=True,timeout=30)
        for side in (0,1):
            data,nchosen=prepare(side,ends)
            raw=subprocess.run([exe],input=data,text=True,capture_output=True,
                               check=True,timeout=60).stdout
            counts={}
            for line in raw.splitlines():
                first,p,u,b,n=map(int,line.split())
                counts[first,p,u,b]=12*n  # all goal frames
            for p in range(9):
                for u in (0,2,3,4,5,6):
                    for b in (21,23):
                        rows.append(dict(side=side,prefix=p,seam=u,budget=b,
                            first0=counts[0,p,u,b],first1=counts[1,p,u,b],
                            upper=counts[0,p,u,b]+counts[1,p,u,b]))
            if side==0:n0=nchosen
            else:n1=nchosen
    # Compare the earlier raw-prefix, seam 0-or-2 calculation. The new
    # trace-normal prefix may reduce multiplicity at p >= 2.
    old=json.loads((ROOT/'results/global-checker-interleaved-projection.json').read_text())
    for b in (21,23):
        exact=sum(r['upper'] for r in rows if r['prefix']==0 and r['seam'] in (0,2)
                  and r['budget']==b)
        assert exact==int(old['results_by_exact_prefix_length']['0'][str(b)][1]
                          ['selected_union_upper']),(b,exact)
    selected=(n0+n1)*369600-n0*n1
    pop=selected*11520*239500800
    assert pop==int(old['selected_population'])
    results=[]
    for b in (21,23):
        for P in range(9):
            for U in (0,2,3,4,5,6):
                upper=sum(r['upper'] for r in rows if r['budget']==b
                          and r['prefix']<=P and r['seam']<=U)
                missing=max(0,pop-upper)
                results.append(dict(budget=b,prefix_cap=P,seam_cap=U,
                    selected_tuple_upper=upper,selected_fraction_upper=min(1,upper/pop),
                    original_missing_lower=(missing+575)//576))
    result=dict(selected_named_palettes=[n0,n1],selected_population=pop,
        original_population=24*369600*11520*239500800,exact=rows,results=results,
        seconds=round(monotonic()-t,3),
        scope='Prefix trace-normal length <=P, H_first, seam <=U, H_second; '
              'all frames and both boards. Counts projected selected-side hits '
              'with multiplicity. Native legal-product and subgroup prices are premises.')
    (ROOT/'results/global-checker-segment-supply.json').write_text(json.dumps(result,indent=2)+'\n')
    print('seconds',result['seconds'],'selected',pop)
    for r in results:
        if r['prefix_cap'] in (4,6,8) and r['seam_cap'] in (2,4,6):
            print(r['budget'],r['prefix_cap'],r['seam_cap'],
                  round(100*r['selected_fraction_upper'],6))
if __name__=='__main__':main()
