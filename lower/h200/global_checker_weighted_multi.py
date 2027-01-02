"""Combine aligned fourteen-turn entries by intersecting their ten-tail misses."""
import argparse
from collections import defaultdict
from functools import reduce
from hashlib import sha256
from operator import and_
import json
from pathlib import Path

from extend23 import check
from family_wave_mixed_incidence_verify import mul, inv
from family_wave_mixed_paired import Group, entries
from family_wave_mixed_paired_overlap import key
from global_checker_batch_generate import entry
from global_checker_fixed13_ceiling import SIDE_A, SIDE_B, conjugate
from global_checker_route import A, B, End
from model import frames, group_actions, play, require, rotations, step, undo


def run(receipts, joins, tokens, weighted, paired, extra=()):
    rows = entries(receipts)
    tokens = list(map(int,tokens.read_text().split()))
    end = End(A)
    ci = {p[:24]:i for i,p in enumerate(end.core)}
    ti = {p[24:36]:i for i,p in enumerate(end.trit)}
    def perm(i):
        return mul(end.core[i//81],end.trit[i%81])
    def rank(p):
        c,t=ci[p[:24]],ti[p[24:36]]
        require(perm(81*c+t)==p,'full action')
        return 81*c+t
    tails=[perm(i) for i,d in enumerate(end.depth) if d>10]
    require(len(tails)==32,'tails')
    groups=defaultdict(list)
    for line in joins.read_text().splitlines()[1:]:
        r,q,pi,*tail=map(int,line.split())
        suffix=tuple(tail[:-2]); h,t=tail[-2:]
        require(len(suffix) in (3,4) and q==0,'suffix or rotated root')
        x=rows[r][0][0]
        frame,w=entry(tokens[pi],0)
        w=tuple(w[:14-len(suffix)])+suffix
        d=perm(81*h+t)
        require(len(w)==14 and play(x,end.path(81*h+t))==play(frames[frame],w),
                'physical alignment')
        di=inv(d)
        mask=sum((end.depth[rank(mul(di,z))]>9)<<j for j,z in enumerate(tails))
        groups[r,q].append((mask,frame,w,81*h+t))
    candidates={}
    for k,items in groups.items():
        if any(z[0]==0 for z in items):
            continue
        if reduce(and_,(z[0] for z in items),(1<<32)-1)==0:
            candidates[k]=items
    ga,gb=Group(A),Group(B)
    choices=lambda g:[mul(t,r) for t in g.trit for r in rotations]
    ca,cb=choices(ga),choices(gb)
    olda={key(ga,rows[c['root']][0][0],ca)
          for c in json.loads(weighted.read_text())['records']}
    olda.update(key(ga,mul(rows[c['root']][0][0],rotations[c['rotation']]),ca)
                for c in json.loads(paired.read_text())['certificates'])
    for path in extra:
        for c in json.loads(path.read_text())['records']:
            olda.add(key(ga,mul(rows[c['root']][0][0],rotations[c['rotation']]),ca))
    oldb={key(gb,r[0][0],cb) for r in rows}
    sy=[(p,c,{conjugate(p)[m]%8 for m in A}==SIDE_B) for p,c in group_actions()]
    require(len(sy)==576 and sum(s for _,_,s in sy)==288,'symmetries')
    result=[]
    for (r,q),items in candidates.items():
        x=rows[r][0][0]
        images=[]
        duplicate=False
        for p,c,swap in sy:
            y=step(c,step(x,p))
            k=key(gb,y,cb) if swap else key(ga,y,ca)
            if k in (oldb if swap else olda):
                duplicate=True
                break
            if not swap:images.append(k)
        if duplicate:
            continue
        # A new class is added only after all symmetry comparisons.
        olda.update(images)
        witnesses=[]
        for mask,frame,w,h in items:
            check(play(frames[frame],w),undo(w),limit=14)
            witnesses.append(dict(frame=frame,scramble=''.join(format(m,'x') for m in w),
                                  alignment=''.join(format(m,'x') for m in end.path(h)),
                                  missing_mask=mask))
        result.append(dict(root=r,rotation=q,entries=witnesses))
    return dict(aligned=sum(map(len,groups.values())),root_groups=len(groups),
                multi_only_groups=len(candidates),new_symmetry_classes=len(result),
                records=result,joins_sha256=sha256(joins.read_bytes()).hexdigest(),
                scope='Whole-block symmetry deduplication only; position overlap is not measured.')


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    for name in ('receipts','joins','tokens','weighted','paired','output'):
        p.add_argument(name,type=Path)
    p.add_argument('--extra',type=Path,action='append',default=[])
    a=p.parse_args()
    report=run(a.receipts,a.joins,a.tokens,a.weighted,a.paired,a.extra)
    with a.output.open('x') as f:json.dump(report,f,indent=2);f.write('\n')
    print({k:v for k,v in report.items() if k!='records'})
