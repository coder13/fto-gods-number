"""Count the exact added coverage of paired A certificates over packed B blocks."""
import argparse
from collections import defaultdict
from pathlib import Path
from time import perf_counter
import json

from extend23 import check, rename
from family_wave_mixed_paired import Group, entries, nonexceptional
from family_wave_mixed_incidence_verify import AS, BS, inv, mul
from global_checker_route import A,B,End
from model import frames, identity, moves, play, require, rotations, undo

N=933120


def key(g,x,choices):
    p=min(choices,key=lambda p:mul(x,p)[24:36])
    y=mul(x,p);c=g.visible[y[:24]]
    return mul(y,g.back[c])[24:]


def run(receipts,certificates):
    t=perf_counter();rows=entries(receipts)
    ga,gb=Group(A),Group(B)
    choices=lambda g:[mul(t,r) for t in g.trit for r in rotations]
    ca,cb=choices(ga),choices(gb)
    require(len({p[24:36] for p in ca})==len({p[24:36] for p in cb})==972,'free frames')
    bkeys={}
    for i,pair in enumerate(rows):
        x=pair[0][0];k=key(gb,x,cb)
        bkeys.setdefault(k,(i,x))
    akeys={}
    with certificates.open() as f:
        for line in f:
            row,qi,other,side,ci,ti=map(int,line.split())
            x,r,w=rows[row][0];q=rotations[qi];xq=mul(x,q)
            y,s,v=rows[other][side]
            a=mul(ga.core[ci],ga.trit[ti])
            require(nonexceptional(a) and mul(xq,a)==y,'A certificate')
            k=key(ga,xq,ca)
            require(k==key(ga,x,ca),'rotated block')
            akeys.setdefault(k,(row,qi,other,side,ci,ti))
    setup=perf_counter()-t
    require(akeys,'no A certificates')
    # Recover concrete shortest A-only scrambles for each distinct certificate.
    end=End(A)
    require(end.core==ga.core and end.trit==ga.trit,'A path coordinates')
    certs=[]
    for k,(row,qi,other,side,ci,ti) in akeys.items():
        x,r,w=rows[row][0];q=rotations[qi];xq=mul(x,q)
        y,s,v=rows[other][side];path=end.path(81*ci+ti)
        require(play(identity,path)==mul(ga.core[ci],ga.trit[ti]) and
                play(xq,path)==y and all(m%8 in A for m in path),'A path')
        require(check(xq,rename(q,undo(w))) in frames and check(y,undo(v)) in frames,
                'entry replay')
        check(xq,path+undo(v),limit=24)
        certs.append(dict(root=row,rotation=qi,entry=other,side=side,
                          scramble=''.join('0123456789abcdef'[m] for m in path),
                          key=k.hex()))
    prepared=perf_counter()-t
    # B block keys partition the quotient. Index all rotated B roots by
    # their A-center palette, which B moves fix pointwise.
    by_fixed=defaultdict(list)
    for k,(i,x) in bkeys.items():
        for qi,q in enumerate(rotations):
            z=mul(x,q)
            by_fixed[bytes(z[j] for j in AS)].append((k,z,i,qi))
    result=[];witnesses=[];endb=End(B);t2=perf_counter()
    require(endb.core==gb.core and endb.trit==gb.trit,"B path coordinates")
    for k,(row,qi,other,side,ci,ti) in akeys.items():
        x=mul(rows[row][0][0],rotations[qi]);overlap=0;tested=0
        for ai,c in enumerate(ga.core):
            z=mul(x,c)
            for ati,tr in enumerate(ga.trit):
                y=mul(z,tr)
                candidates=by_fixed.get(bytes(y[j] for j in AS),())
                hit=set()
                for bk,base,bi,bqi in candidates:
                    tested+=1
                    action=gb.action(base,y)
                    if action is not None:
                        hit.add(bk)
                        ci_b,ti_b,_=action
                        pa=end.path(81*ai+ati)
                        pb=endb.path(81*ci_b+ti_b)
                        require(play(x,pa)==play(base,pb)==y,'intersection paths')
                        _,_,wb=rows[bi][0]
                        sol=pa+undo(pb)+rename(rotations[bqi],undo(wb))
                        check(x,sol,limit=60)
                        witnesses.append(dict(a_key=k.hex(),a_core=ai,a_trit=ati,
                            b_row=bi,b_rotation=bqi,b_core=ci_b,b_trit=ti_b))
                require(len(hit)<=1,'B partition')
                overlap+=bool(hit)
        result.append(dict(key=k.hex(),overlap=overlap,new=N-overlap,
                           candidate_tests=tested))
    return dict(packed_rows=len(rows),distinct_B_blocks=len(bkeys),
                distinct_A_blocks=len(akeys),block_size=N,
                B_coverage=len(bkeys)*N,A_coverage=len(akeys)*N,
                overlap=sum(r['overlap'] for r in result),
                new=sum(r['new'] for r in result),blocks=result,certificates=certs,
                overlap_witnesses=witnesses,
                setup_seconds=setup,certificate_seconds=prepared-setup,
                overlap_seconds=perf_counter()-t2,total_seconds=perf_counter()-t)


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('receipts',type=Path);p.add_argument('certificates',type=Path)
    p.add_argument('output',type=Path)
    a=p.parse_args()
    result=run(a.receipts,a.certificates)
    a.output.write_text(json.dumps(result,indent=2)+'\n')
    print({k:v for k,v in result.items() if k not in ('blocks','certificates','overlap_witnesses')})
