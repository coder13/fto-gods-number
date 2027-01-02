"""Improve a partial guard cover with exhaustive two-orbit swaps."""
import argparse
from itertools import combinations
import json
from pathlib import Path

from guard_cover_smt import model


def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('start',type=Path)
    ap.add_argument('--passes',type=int,default=4)
    args=ap.parse_args()
    initial=json.loads(args.start.read_text())
    reps,sets=model()
    ids={(s,i):n for n,(s,i,_) in enumerate(reps)}
    selected=[ids[r['side'],r['index']] for r in initial['representatives']]
    masks=[sum(1<<j for j in s) for s in sets]
    full=(1<<len(masks))-1
    def gap(sel):
        union=0
        for i in sel:union|=masks[i]
        return (full^union).bit_count()
    for _ in range(args.passes):
        current=gap(selected)
        if current==0:break
        best=current
        change=None
        unused=[i for i in range(len(masks)) if i not in selected]
        for j,k in combinations(range(len(selected)),2):
            covered=0
            for l,i in enumerate(selected):
                if l not in (j,k):covered|=masks[i]
            missing=full^covered
            for a in unused:
                rest=missing & ~masks[a]
                if rest.bit_count()<=0:continue
                for b in unused:
                    if b<=a:continue
                    score=(rest & ~masks[b]).bit_count()
                    if score<best:
                        best=score;change=(j,k,a,b)
                        if best==0:break
                if best==0:break
            if best==0:break
        if change is None:break
        j,k,a,b=change
        selected[j],selected[k]=a,b
    missing=gap(selected)
    print(json.dumps(dict(status='covered' if not missing else 'partial',
        limit=len(selected),uncovered_orbits=missing,partition_orbits=len(masks),
        representatives=[dict(side=reps[i][0],index=reps[i][1],size=reps[i][2]) for i in selected],
        scope='Two-swap improvement of side-orbit access only. No full-state proof.'
    ),indent=2))


if __name__=='__main__':main()
