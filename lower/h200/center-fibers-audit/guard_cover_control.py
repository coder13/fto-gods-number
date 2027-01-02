"""Check a proposed ≤21 side cover against the known distance-23 control."""
import argparse
from itertools import combinations
import json
from pathlib import Path
import sys

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent))
from model import group_actions, play, solved
from guard_cover_smt import S, parts, image


def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('cover',type=Path)
    args=ap.parse_args()
    cover=json.loads(args.cover.read_text())
    assert cover['status']=='covered'
    P=[list(parts(s)) for s in S]
    ix=[{p:i for i,p in enumerate(ps)} for ps in P]
    group=group_actions()
    side=lambda p,s:next(t for t in range(2) if {p[i] for i in S[s]}==S[t])
    selected=set()
    for r in cover['representatives']:
        s,i=r['side'],r['index']
        orbit={(side(p,s),ix[side(p,s)][image(p,P[s][i])]) for p,c in group}
        assert len(orbit)==r['size']
        selected|=orbit
    def partition(x,s):
        colors={x[i] for i in S[s]}
        assert len(colors)==4
        return tuple(sorted(tuple(sorted(i for i in S[s] if x[i]==c)) for c in colors))
    def hit(x):
        return any((s,ix[s][partition(x,s)]) in selected for s in range(2))
    a=bytes.fromhex((HERE.parent/'results/single-target/A.tsv').read_text().split()[1])
    word=[int(c,16) for c in json.loads((HERE.parent/'results/single-target/A23.json').read_text())['result']['scramble']]
    assert len(word)==23 and play(solved,word)==a
    conflicts=[]
    for n,(p,c) in enumerate(group):
        t=bytes(c[a[p[i]]] for i in range(60))
        for m in [None,*range(16)]:
            u=t if m is None else play(t,(m,))
            if hit(u):conflicts.append((n,m))
    print(json.dumps(dict(selected_side_partitions=[sum(s==j for s,i in selected) for j in range(2)],
        distance23_control_conflicts=len(conflicts),examples=conflicts[:8],
        scope='Assumes the recorded exhaustive 22-turn exclusion for A. A conflict '
              'contradicts a universal <=21 solution claim for the selected slices.'
    ),indent=2))


if __name__=='__main__':main()
