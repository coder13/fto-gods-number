"""Bound centre-solved endpoints via checkpoints near the solved centre colours.

Counts distinct corner/edge site actions for each selected centre colouring.
All routes are oriented from the fixed solved frame. This is a restricted
route-capacity bound, not an unrestricted distance calculation.
"""
import argparse, json, subprocess, tempfile
from pathlib import Path
from time import perf_counter
from global_checker_checkpoint import setup, HERE
from model import group_actions, identity, moves, solved, step, require

def levels(radius):
    # The group must fix the entire solved coloured state, not just centres.
    group=[(p,c) for p,c in group_actions() if step(c,step(solved,p))==solved]
    require(len(group)==48,'solved stabilizer')
    for p,c in group:
        require(sorted(p[:36])==list(range(36)),'action projection')
        inv=bytes(p.index(i) for i in identity)
        require(all(step(inv,step(m,p)) in moves for m in moves),
                'move conjugation')
    require(all(sorted(p[36:])==list(range(36,60)) for p,c in group),'centre projection')
    def image(s,p,c):return bytes(c[s[p[i]-36]] for i in range(36,60))
    seen={solved[36:]};front=seen.copy();out=[[(solved[36:],1)]]
    for _ in range(radius):
        nxt={bytes(s[m[i]-36] for i in range(36,60)) for s in front for m in moves}
        front=nxt-seen;seen.update(front)
        remaining=front.copy();reps=[]
        while remaining:
            s=min(remaining)
            orbit={image(s,p,c) for p,c in group}
            require(orbit<=front,'orbit closure')
            reps.append((s,len(orbit)));remaining-=orbit
        out.append(reps)
    return out

def setup_centres(centres,left=6,right=6):
    # Reuse the exact native move and grammar input of the checkpoint census.
    raw=setup(left,right).split()
    prefix=4+16*36+16*24+16*16
    require(len(raw)==prefix+12*37+1,'setup layout')
    raw[2]=str(len(centres))
    from family_wave_mixed_incidence_verify import AS,BS
    sites=tuple(AS)+tuple(BS)
    palettes=[{c:i for i,c in enumerate(sorted({solved[j] for j in side}))} for side in (AS,BS)]
    def code(s):
        return sum(palettes[k//12][s[j-36]]<<(2*k) for k,j in enumerate(sites))
    require(code(solved[36:])==int(raw[-1]),'centre encoding')
    return ' '.join(raw[:prefix]+[str(v) for c in centres for v in (code(c),*identity[:36])]+[raw[-1]])+'\n'

def run(radius):
    require(0<=radius<=3,'bounded radius 0–3')
    start=perf_counter();lv=levels(radius)
    reps=[(d,s,n) for d,rows in enumerate(lv) for s,n in rows]
    with tempfile.TemporaryDirectory() as tmp:
        exe=Path(tmp)/'count'
        subprocess.run(['c++','-O3','-std=c++17',str(HERE/'global_checker_checkpoint_near.cpp'),
                        '-o',str(exe)],check=True)
        counts=json.loads(subprocess.check_output([exe],input=setup_centres([s for _,s,_ in reps]),text=True))
    require(len(counts)==len(reps),'query count')
    rows=[];capacity=0
    for (depth,c,n),(a,b) in zip(reps,counts,strict=True):
        require(0<=a<=b,'monotonicity')
        capacity+=n*a*b
        rows.append(dict(depth=depth,centre=c.hex(),orbit=n,q11=a,q12=b))
    return dict(radius=radius,centre_count=sum(n for _,_,n in reps),representatives=rows,
                oriented_product_upper=capacity,split_both_orders_upper=2*capacity,
                seconds=perf_counter()-start,
                scope='Fixed solved orientation, centre-solved endpoints, 11+12 or 12+11 '
                      'segments via a centre colouring in the radius ball. Products overcount '
                      'overlap. No unrestricted distance or global coverage claim.')

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('output',type=Path)
    p.add_argument('--radius',type=int,default=1);a=p.parse_args()
    result=run(a.radius)
    with a.output.open('x') as f:json.dump(result,f,indent=2);f.write('\n')
    print(json.dumps({k:v for k,v in result.items() if k!='representatives'},indent=2))
