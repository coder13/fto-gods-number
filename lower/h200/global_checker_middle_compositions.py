"""Cost-profile bound choosing disjoint one-turn-middle reductions per profile."""
import argparse
import json
from pathlib import Path
from global_checker_cells import HIST, TOTAL
from global_checker_middle_cosets import native
from global_checker_cross import swap_check
from model import require


def matrices(lines):
    out=[[0]*12 for _ in range(12)]
    rows=[s.split() for s in lines if s.startswith('matrix ')]
    require(len(rows)==8 and {int(r[1]) for r in rows}=={3,4,6,7,11,12,14,15},
            'middle matrices')
    for row in rows:
        require(len(row)==123,'matrix size')
        for i in range(1,12):
            for j in range(1,12):
                out[i][j]+=int(row[2+(i-1)*11+j-1])
    for i in range(1,12):
        for j in range(1,12):
            require(0<=out[i][j]<=8*HIST[i]*HIST[j],'matrix bound')
    return out


def count(matrix, budget=23, maxruns=6):
    def compositions(prefix,remaining,slots):
        if not slots:
            yield prefix
            return
        for d in range(1,min(11,remaining-slots+1)+1):
            yield from compositions(prefix+(d,),remaining-d,slots-1)
    totals=[]
    for runs in range(1,maxruns+1):
        total=0
        for ds in compositions((),budget,runs):
            # Pick the cheapest tiling by singleton runs and disjoint triples.
            best=[1]+[0]*runs
            for n in range(1,runs+1):
                best[n]=best[n-1]*HIST[ds[n-1]]
                if n>=3 and ds[n-2]==1:
                    best[n]=min(best[n],best[n-3]*matrix[ds[n-3]][ds[n-1]])
            total+=best[runs]
        totals.append(total)
    cumulative=1
    rows=[]
    for n,t in enumerate(totals,1):
        cumulative+=2*t
        rows.append(dict(runs=n,bound=str(cumulative),fraction=cumulative/TOTAL))
    return rows


def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--native-output',type=Path)
    ap.add_argument('--output',type=Path)
    a=ap.parse_args()
    swap_check()
    lines=a.native_output.read_text().splitlines() if a.native_output else native()
    result=dict(rows=count(matrices(lines)),scope='Upper bound for at most six runs. '
        'Each fixed cost profile chooses disjoint one-turn-middle triples. '
        'This counts products with multiplicity across profiles.')
    text=json.dumps(result,indent=2)+'\n'
    if a.output:a.output.write_text(text)
    print(text,end='')

if __name__=='__main__':main()
