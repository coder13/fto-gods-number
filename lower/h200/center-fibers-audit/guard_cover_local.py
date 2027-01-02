"""Search for a smaller symmetry-closed selective guard cover."""
import argparse
import json
import random
import time

from guard_cover_smt import model


def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--limit',type=int,default=15)
    ap.add_argument('--seconds',type=int,default=30)
    ap.add_argument('--seed',type=int,default=221)
    args=ap.parse_args()
    reps,sets=model()
    masks=[sum(1<<j for j in s) for s in sets]
    full=(1<<len(masks))-1
    rng=random.Random(args.seed)
    end=time.monotonic()+args.seconds
    best_gap=len(masks)+1
    best=[]
    iterations=restarts=0
    def greedy():
        picked=[]
        missing=full
        for _ in range(args.limit):
            scores=[(m&missing).bit_count() if i not in picked else -1
                    for i,m in enumerate(masks)]
            top=max(scores)
            choices=[i for i,s in enumerate(scores) if s>=top-max(0,top//20)]
            i=rng.choice(choices)
            picked.append(i)
            missing &= ~masks[i]
            if not missing:break
        while len(picked)<args.limit:
            i=rng.randrange(len(masks))
            if i not in picked:picked.append(i)
        return picked
    while time.monotonic()<end and best_gap:
        selected=greedy()
        tabu={}
        restarts+=1
        local_best=len(masks)
        stale=0
        while time.monotonic()<end:
            union=0
            for i in selected:union |= masks[i]
            gap=(full^union).bit_count()
            if gap<best_gap:best_gap,best=gap,selected.copy()
            if gap==0:break
            if gap<local_best:local_best,stale=gap,0
            else:stale+=1
            if stale>80:break
            iterations+=1
            best_score=len(masks)+1
            choices=[]
            for j,old in enumerate(selected):
                other=0
                for k,i in enumerate(selected):
                    if k!=j:other|=masks[i]
                missing=full^other
                for new,m in enumerate(masks):
                    if new in selected:continue
                    score=(missing & ~m).bit_count()
                    if tabu.get(new,0)>iterations and score>=best_gap:continue
                    if score<best_score:best_score=score;choices=[(j,old,new)]
                    elif score==best_score:choices.append((j,old,new))
            if not choices:break
            j,old,new=rng.choice(choices)
            selected[j]=new
            tabu[old]=iterations+rng.randrange(5,16)
        if not best_gap:break
    assert len(best)==len(set(best))<=args.limit
    union=0
    for i in best:union|=masks[i]
    assert (full^union).bit_count()==best_gap
    print(json.dumps(dict(status='covered' if best_gap==0 else 'partial',
        limit=args.limit,seed=args.seed,iterations=iterations,restarts=restarts,
        uncovered_orbits=best_gap,partition_orbits=len(masks),
        representatives=[dict(side=reps[i][0],index=reps[i][1],size=reps[i][2]) for i in best],
        scope='Heuristic selective side-orbit cover only. No full-state solution proof.'
    ),indent=2))


if __name__=='__main__':main()
