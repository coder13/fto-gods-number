"""Optimize a symmetry-closed two-move selective guard cover with local Z3.

Each selected orbit still requires a full-state <=21 proof. This script
only checks accessibility of side partitions, not solution lengths.
"""
import argparse
from collections import Counter
from itertools import combinations
import json
from pathlib import Path
import subprocess
import sys
import tempfile

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent))
from model import group_actions, moves

B={3,4,6,7}
S=[frozenset(i for f in fs for i in range(36+3*f,39+3*f))
   for fs in (B,set(range(8))-B)]


def parts(s):
    if not s:
        yield ()
        return
    a=min(s)
    for b,c in combinations(sorted(s-{a}),2):
        t=(a,b,c)
        for rest in parts(s-set(t)):yield (t,)+rest


def image(p,part):
    return tuple(sorted(tuple(sorted(p[i] for i in t)) for t in part))


def model():
    P=[list(parts(s)) for s in S]
    I=[{p:i for i,p in enumerate(ps)} for ps in P]
    assert list(map(len,P))==[15400,15400]
    group=[p for p,c in group_actions()]
    side=lambda p,s:next(t for t in range(2) if {p[i] for i in S[s]}==S[t])
    gs=[[side(p,s) for s in range(2)] for p in group]
    oid=[[-1]*15400 for _ in S]
    reps=[]
    for s in range(2):
        for i in range(15400):
            if oid[s][i]>=0:continue
            members={(gs[k][s],I[gs[k][s]][image(p,P[s][i])])
                     for k,p in enumerate(group)}
            assert all(oid[t][j]<0 for t,j in members)
            n=len(reps)
            for t,j in members:oid[t][j]=n
            reps.append((s,i,len(members)))
    assert len(reps)==698
    mi=[bytes(p.index(i) for i in range(60)) for p in moves]
    nxt=[[[I[s][image(p,part)] for part in P[s]] for p in mi] for s in range(2)]
    def reach(s,i):
        a={i}
        for _ in range(2):a|={m[j] for j in tuple(a) for m in nxt[s]}
        return {oid[s][j] for j in a}
    cover=[reach(s,i) for s,i,_ in reps]
    assert all(a in cover[b] for a,bs in enumerate(cover) for b in bs)
    # Confirm the quotient relation for every physical partition.
    for s in range(2):
        for i in range(15400):assert reach(s,i)==cover[oid[s][i]]
    return reps,cover


def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--limit',type=int,default=15)
    ap.add_argument('--seconds',type=int,default=45)
    args=ap.parse_args()
    reps,cover=model()
    n=len(reps)
    candidates=[[] for _ in reps]
    for i,targets in enumerate(cover):
        for j in targets:candidates[j].append(i)
    assert all(candidates)
    smt=['(set-logic QF_FD)',f'(set-option :timeout {1000*args.seconds})']
    smt += [f'(declare-fun x{i} () Bool)' for i in range(n)]
    smt += ['(assert (or '+' '.join(f'x{i}' for i in row)+'))' for row in candidates]
    smt += [f'(assert ((_ at-most {args.limit}) '+' '.join(f'x{i}' for i in range(n))+'))',
            '(check-sat)','(get-value ('+' '.join(f'x{i}' for i in range(n))+'))']
    with tempfile.TemporaryDirectory(prefix='fto-guard-smt-') as tmp:
        f=Path(tmp)/'cover.smt2'
        f.write_text('\n'.join(smt)+'\n')
        result=subprocess.run(['z3','-smt2',str(f)],capture_output=True,text=True)
    lines=result.stdout.splitlines()
    status=lines[0] if lines else 'error'
    selected=[]
    if status=='sat':
        import re
        selected=[int(i) for i in re.findall(r'\(x(\d+) true\)',result.stdout)]
        assert len(selected)<=args.limit
        assert set().union(*(cover[i] for i in selected))==set(range(n))
    elif status not in ('unsat','unknown'):
        raise RuntimeError(result.stdout+result.stderr)
    out=dict(status=status,limit=args.limit,timeout_seconds=args.seconds,
             partition_orbits=n,selected_orbits=len(selected),
             representatives=[dict(side=reps[i][0],index=reps[i][1],size=reps[i][2]) for i in selected],
             scope='Two-move access to selected side-partition orbits only. '
                   'Every selected orbit still needs a full-state <=21 proof.')
    print(json.dumps(out,indent=2))


if __name__=='__main__':main()
