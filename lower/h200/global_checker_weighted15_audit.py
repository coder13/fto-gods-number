"""Measure marginal ten-tail coverage from aligned fifteen-turn entries."""
import argparse
from collections import Counter, defaultdict
from functools import reduce
from hashlib import sha256
import json
from operator import and_
from pathlib import Path

from extend23 import check
from family_wave_mixed_incidence_verify import mul, inv
from family_wave_mixed_paired import entries
from global_checker_batch_generate import entry
from global_checker_route import A, End
from model import frames, play, require, undo


def audit(receipts, tokens, joins, prior):
    roots=entries(receipts)
    token_ids=list(map(int,tokens.read_text().split()))
    end=End(A)
    ci={p[:24]:i for i,p in enumerate(end.core)}
    ti={p[24:36]:i for i,p in enumerate(end.trit)}
    def perm(i):return mul(end.core[i//81],end.trit[i%81])
    def rank(p):
        c,t=ci[p[:24]],ti[p[24:36]]
        require(perm(81*c+t)==p,'full action')
        return 81*c+t
    tails=[perm(i) for i,d in enumerate(end.depth) if d>10]
    require(len(tails)==32,'tail count')
    def mask(h,t,k):
        di=inv(perm(81*h+t))
        return sum((end.depth[rank(mul(di,x))]>k)<<j for j,x in enumerate(tails))
    previous=defaultdict(list)
    for path in prior:
        for line in path.read_text().splitlines()[1:]:
            v=list(map(int,line.split()))
            previous[tuple(v[:2])].append(mask(*v[-2:],9))
    extra=defaultdict(list)
    for line in joins.read_text().splitlines()[1:]:
        r,q,pi,a,b,h,t=map(int,line.split())
        require(q==0,'rotated root')
        f,w=entry(token_ids[pi],0);w=tuple(w)+(a,b)
        x=roots[r][0][0]
        require(len(w)==15 and play(x,end.path(81*h+t))==play(frames[f],w),
                '15-turn alignment')
        check(play(frames[f],w),undo(w),limit=15)
        extra[r,q].append(mask(h,t,8))
    allbits=(1<<32)-1
    changes=Counter()
    for key,ms in extra.items():
        before=reduce(and_,previous[key],allbits)
        after=reduce(and_,ms,before)
        if before!=after:changes[before.bit_count(),after.bit_count()]+=1
    return dict(alignments=sum(map(len,extra.values())),root_groups=len(extra),
        individual_tail_misses=dict(sorted(Counter(m.bit_count() for ms in extra.values() for m in ms).items())),
        changed_groups=[dict(before=a,after=b,groups=n) for (a,b),n in sorted(changes.items())],
        newly_closed=sum(n for (a,b),n in changes.items() if a>0 and b==0),
        input_sha256={p.name:sha256(p.read_bytes()).hexdigest() for p in (tokens,joins,*prior)},
        scope='Only the frozen 13+two-turn extension bank and prior 14-turn joins; no global claim.')


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    for name in ('receipts','tokens','joins','output'):p.add_argument(name,type=Path)
    p.add_argument('--prior',type=Path,action='append',required=True)
    a=p.parse_args()
    result=audit(a.receipts,a.tokens,a.joins,a.prior)
    with a.output.open('x') as f:json.dump(result,f,indent=2);f.write('\n')
    print({k:v for k,v in result.items() if k!='input_sha256'})
