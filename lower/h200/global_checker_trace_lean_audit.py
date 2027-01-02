"""Check the native trace receipts against a mirror of CommutingReduction.

The Lean theorem proves the reducer sound. This Python mirror checks that
these particular receipts also admit the Lean-style reduction. It does not
prove equivalence of the implementations.
"""
import gzip
from functools import lru_cache
import json

from global_checker_index_residual import reconcile, GAPS, ROOT
from inverse_six_test import conjugate
from neighbor_seeds import COMMUTES
from extend23 import check
from model import corner_tree, frames, group_actions, play, require


def absorb(m,w):
    for j,a in enumerate(w):
        if a==m:return w[:j]+(m^8,)+w[j+1:]
        if a==m^8:return w[:j]+w[j+1:]
        if not COMMUTES[m][a]:return w[:j]+(m,)+w[j:]
    return w+(m,)


@lru_cache(maxsize=20000)
def reduce(w):
    result=()
    for m in reversed(w):
        result=absorb(m,result)
    return result


def main():
    _,_,hits=reconcile(193)
    known={k:tuple(int(c,16) for c in w) for k,w in hits.items()}
    bodies=[bytes.fromhex(l.split()[0]) for l in GAPS.open()]
    corners=sorted(corner_tree())
    actions=list(group_actions())
    root=ROOT/'lower/h200/results'
    counts={}
    for name in ('transfer193','trace193','trace-next193'):
        folder=root/('global-checker-index-'+name)
        lines=gzip.open(folder/'transfers.tsv.gz','rt').read().splitlines()
        fresh={}
        for line in lines:
            r,i,w,*extra=line.split()
            key=int(r),int(i)
            require(key not in known and key not in fresh,'duplicate')
            fresh[key]=tuple(int(c,16) for c in w)
            if name=='transfer193':continue
            sr,si,a,b,g=map(int,extra)
            source=known[sr,si]
            v=reduce((a,b)+source)
            require(len(v)<=23,'reduction length')
            rename=conjugate(actions[g][0])
            transported=tuple(rename[m] for m in v)
            s=corners[key[1]]+bodies[key[0]]
            require(play(s,transported) in frames,'reduced transport')
            check(s,transported)
        known.update(fresh)
        counts[name]=len(fresh)
    print(json.dumps(dict(checked=counts,scope='Python mirror and dual replay of '
        'reduced trace solutions; Lean reducer soundness is proved separately.'),
        indent=2))


if __name__=='__main__':
    main()
