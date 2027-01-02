"""Bound full-state coverage of a selected side by projected word counts."""
from collections import Counter
import argparse
import json
from pathlib import Path
import sys

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent))
from model import allow, moves, frames, solved
from guard_cover_smt import S, parts, image
from guard_cover_routes import tables


def counts(side,depth):
    P=list(parts(S[side]))
    ix={p:i for i,p in enumerate(P)}
    def partition(x):
        return tuple(sorted(tuple(sorted(i for i in S[side] if x[i]==c))
                            for c in {x[i] for i in S[side]}))
    start=ix[partition(solved)]
    assert all(partition(f)==P[start] for f in frames)
    inverse=[bytes(p.index(i) for i in range(60)) for p in moves]
    nxt=[[ix[image(p,part)] for part in P] for p in inverse]
    dp=[[0]*len(P) for _ in range(16)]
    for m in range(16):dp[m][nxt[m][start]]+=1
    total=[0]*len(P)
    total[start]=1
    for d in range(1,depth+1):
        for m in range(16):
            for i,n in enumerate(dp[m]):total[i]+=n
        if d==depth:break
        out=[[0]*len(P) for _ in range(16)]
        for m in range(16):
            allowed=[j for j in range(16) if allow[16*j+m]]
            dest=nxt[m]
            target=out[m]
            for i in range(len(P)):
                n=sum(dp[j][i] for j in allowed)
                target[dest[i]]=n
        dp=out
    return total


def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('cover',type=Path)
    ap.add_argument('--depth',type=int,default=21)
    args=ap.parse_args()
    cover=json.loads(args.cover.read_text())
    _,_,selected,_=tables(cover)
    values=[counts(s,args.depth) for s in range(2)]
    # One fixed unlabeled side partition permits 24 label assignments,
    # an arbitrary other palette, and all legal corner and edge actions.
    population=24*369600*11520*239500800
    rows=[]
    for s in range(2):
        for i in sorted(selected[s]):
            upper=len(frames)*values[s][i]
            rows.append((upper,s,i))
    rows.sort()
    all_values=[len(frames)*v for side in values for v in side]
    print(json.dumps(dict(depth=args.depth,selected_partitions=len(rows),
        full_states_per_side_partition=population,
        smallest_word_upper=rows[0][0],largest_word_upper=rows[-1][0],
        smallest_upper_over_population=rows[0][0]/population,
        all_side_partitions=len(all_values),
        all_partitions_with_insufficient_volume=sum(n<population for n in all_values),
        largest_all_partition_upper=max(all_values),
        largest_all_partition_upper_over_population=max(all_values)/population,
        partitions_with_insufficient_word_volume=sum(n<population for n,_,_ in rows),
        smallest_partition=dict(side=rows[0][1],index=rows[0][2]),
        caveat='Counts trace-normal words from all solved frames, including collisions. '
               'An upper bound below the slice population disproves the proposed '
               'full-slice bound. A larger count gives no solving guarantee.'
    ),indent=2))


if __name__=='__main__':main()
