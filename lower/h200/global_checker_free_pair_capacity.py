"""Upper bound for a capped surround with two free adjacent trits."""
from collections import Counter
from hashlib import sha256
from pathlib import Path
import json

from global_checker_route import A,B,End
from global_checker_guard_slice_seeds import S
from model import group_actions

ROOT=Path(__file__).resolve().parent

def main():
    fixed=[];free=[]
    for e in (End(A),End(B)):
        h=Counter((d,r%81) for r,d in enumerate(e.depth))
        fixed.append([max(sum(h[q,t] for q in range(d+1)) for t in range(81))
                      for d in range(max(e.depth)+1)])
        free.append([sum(h[q,t] for q in range(d+1) for t in range(81))
                     for d in range(max(e.depth)+1)])
    assert fixed[0]==fixed[1] and free[0]==free[1]
    a,b=fixed[0],free[0]
    manifest_path=ROOT/'results/global-checker-guard-selected-slices.json'
    manifest=json.loads(manifest_path.read_text())
    group=group_actions(); orbit_sizes=[]
    for row in manifest['rows']:
        side=row['side']
        for item in row['color_orbits']:
            x=bytes.fromhex(item['representative']); d=dict(zip(S[side],x))
            images=[]
            for p,c in group:
                t=next(t for t in (0,1) if p[S[t][0]] in d)
                images.append((t,bytes(c[d[p[i]]] for i in S[t])))
            orbit_sizes.append(len(set(images)))
    assert orbit_sizes==[576]*24
    # Stage 0 precedes the free pair, stage 1 requires its second member
    # next, and stage 2 follows the pair. Price caps are positive and
    # may overcount empty actions. No center or edge filters are imposed.
    dp={(0,0):1}; rows=[]
    for k in range(1,22):
        nxt={}
        for (cost,stage),v in dp.items():
            for d in range(1,min(len(a)-1,21-cost)+1):
                choices=([(stage,a[d])] if stage!=1 else [])
                if stage<2:choices.append((stage+1,b[d]))
                for new,factor in choices:
                    key=cost+d,new
                    nxt[key]=max(nxt.get(key,0),v*factor)
        dp=nxt
        if k>=8:
            n=max((v for (cost,stage),v in dp.items() if stage==2),default=0)
            rows.append(dict(runs=k,raw_tuple_upper=n))
    maximum=max(r['raw_tuple_upper'] for r in rows)
    assert maximum==216991212240
    gate_path=ROOT/'center-fibers-audit/boundary-b/revised-gate-bound.json'
    gate=json.loads(gate_path.read_text())
    n=gate['slice_population']; hard=gate['minimum_after']
    out=dict(budget=21,fixed_trit_cumulative=a,free_trit_cumulative=b,
             oriented_palette_orbit_sizes=orbit_sizes,
             manifest_sha256=sha256(manifest_path.read_bytes()).hexdigest(),
             gate_sha256=sha256(gate_path.read_bytes()).hexdigest(),
             slice_population=n,minimum_hard_region=hard,maximum_raw_tuples=maximum,
             necessary_templates_full_slice=(n-1+maximum-1)//maximum,
             necessary_templates_hard_region=(hard+maximum-1)//maximum,rows=rows,
             scope='One frame, initial board, fixed trits except one adjacent free pair, '
                   'and per-run caps totaling at most 21. Only transports mapping the '
                   'designated selected side and palette to the target are counted. '
                   'Upper bounds ignore center and edge filtering.')
    (ROOT/'results/global-checker-free-pair-capacity.json').write_text(json.dumps(out,indent=2)+'\n')
    print({k:v for k,v in out.items() if k in ('maximum_raw_tuples',
          'necessary_templates_full_slice','necessary_templates_hard_region')})

if __name__=='__main__':main()
